import os
import urllib.request
import ssl
import feedparser
import yfinance as yf
from openai import OpenAI
import smtplib
from email.mime.text import MIMEText
from email.header import Header

# 1. 從 GitHub 安全保險箱讀取密鑰（維持原樣）
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
SENDER_EMAIL = os.environ.get("SENDER_EMAIL")
APP_PASSWORD = os.environ.get("APP_PASSWORD")
RECEIVER_EMAIL = os.environ.get("RECEIVER_EMAIL")

print("開始執行美股與 ETF 簡報任務...", flush=True)

# ==========================================
# 【新增】2. 抓取美股與 ETF 行情及趨勢（可自由修改代號）
# ==========================================
WATCHLIST = {
    "SPY": "標普500 ETF",
    "QQQ": "納指100 ETF",
    "VOO": "Vanguard 標普500",
    "NVDA": "輝達 (NVIDIA)",
    "AAPL": "蘋果 (Apple)",
    "MSFT": "微軟 (Microsoft)",
    "TSLA": "特斯拉 (Tesla)",
}

stock_lines = []
table_rows = ""

for symbol, name in WATCHLIST.items():
    try:
        hist = yf.Ticker(symbol).history(period="1mo")
        if len(hist) < 2:
            continue
        close = hist["Close"].iloc[-1]
        prev = hist["Close"].iloc[-2]
        pct = ((close - prev) / prev) * 100
        ma5 = hist["Close"].tail(5).mean()
        ma20 = hist["Close"].tail(20).mean()

        if close > ma5 > ma20:
            trend = "強勢多頭 (站穩5/20日線)"
        elif close < ma5 < ma20:
            trend = "弱勢空頭 (跌破5/20日線)"
        elif close > ma20:
            trend = "震盪偏多 (20日線之上)"
        else:
            trend = "震盪偏弱 (20日線之下)"

        # 美股習慣：綠漲紅跌
        color = "#188038" if pct > 0 else ("#d93025" if pct < 0 else "#555")
        sign = "+" if pct > 0 else ""

        stock_lines.append(f"- {name} ({symbol}): 現價 \${close:.2f}, 日漲跌 {sign}{pct:.2f}%, 趨勢: {trend}")
        table_rows += f"""
        <tr>
            <td style="padding:8px; border-bottom:1px solid #eee;"><b>{symbol}</b> ({name})</td>
            <td style="padding:8px; border-bottom:1px solid #eee; text-align:right;">\${close:.2f}</td>
            <td style="padding:8px; border-bottom:1px solid #eee; text-align:right; color:{color};"><b>{sign}{pct:.2f}%</b></td>
            <td style="padding:8px; border-bottom:1px solid #eee;">{trend}</td>
        </tr>
        """
    except Exception as e:
        print(f"抓取 {symbol} 失敗: {e}", flush=True)

stock_text = "\n".join(stock_lines)
stock_table_html = f"""
<h3>📊 美股與 ETF 最新行情與均線趨勢</h3>
<table style="width:100%; border-collapse:collapse; margin-bottom:20px; font-size:14px;">
    <tr style="background:#f5f5f5; text-align:left;">
        <th style="padding:8px; border-bottom:2px solid #ddd;">標的</th>
        <th style="padding:8px; border-bottom:2px solid #ddd; text-align:right;">收盤價</th>
        <th style="padding:8px; border-bottom:2px solid #ddd; text-align:right;">日漲跌</th>
        <th style="padding:8px; border-bottom:2px solid #ddd;">趨勢狀態</th>
    </tr>
    {table_rows}
</table>
<hr style="border:none; border-top:1px solid #eee; margin:20px 0;">
"""
print(f"步驟 1 完成：成功抓取 {len(stock_lines)} 檔美股與 ETF 行情！", flush=True)

# 3. 抓取美股財經新聞（換成美股與 ETF 相關新聞源）
context = ssl._create_unverified_context()
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

rss_urls = [
    "https://cnbc.com",
    "https://dowjones.io"
]

news_list = []
for url in rss_urls:
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, context=context, timeout=15) as response:
            xml_data = response.read()
        feed = feedparser.parse(xml_data)
        for entry in feed.entries[:8]:
            summary = getattr(entry, "summary", "")
            news_list.append(f"- {entry.title}: {summary}")
    except Exception as e:
        print(f"抓取 {url} 失敗: {e}", flush=True)

raw_news_text = "\n".join(news_list)
print(f"步驟 2 完成：成功抓取到 {len(news_list)} 條美股新聞！正在呼叫 AI...", flush=True)

# 4. 呼叫 OpenRouter 免費 AI 模型分析美股與 ETF
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
    timeout=40.0,
)

prompt = f"""
你是一位專業的美股財經分析師。請結合以下【自選美股與 ETF 行情趨勢】及【最新美股財經快訊】，撰寫簡報。
請用繁體中文輸出，並直接排成簡潔美觀的 HTML 格式（使用 <h3>、<ul>、<li> 標籤，不要輸出 ```html 標記），包含：
1. 【大盤與自選 ETF 趨勢簡評】（2~3 點總結目前美股與自選標的強弱走勢）
2. 【3 到 5 條核心美股情報】（每條包含：核心事件、相關美股/ETF代號、利好/利空判斷與簡評）

【自選美股與 ETF 行情趨勢】：
{stock_text}

【最新美股財經快訊】：
{raw_news_text}
"""

response = client.chat.completions.create(
    model="openrouter/free",
    messages=[
        {"role": "system", "content": "你是一位專注美國股市與 ETF 的資深財經編輯，只輸出乾淨的 HTML 內容。"},
        {"role": "user", "content": prompt}
    ]
)
ai_report = response.choices.message.content
html_report = stock_table_html + ai_report
print("步驟 3 完成：AI 分析完成！正在連線 Gmail 寄信...", flush=True)

# 5. 透過 Gmail 自動發送 HTML 郵件（100% 維持您剛才成功的寄信寫法）
msg = MIMEText(html_report, "html", "utf-8")
msg["Subject"] = Header("📈 每日美股與 ETF 趨勢 AI 篩選簡報", "utf-8")
msg["From"] = SENDER_EMAIL
msg["To"] = RECEIVER_EMAIL

mail_host = "smtp." + "gmail.com"
with smtplib.SMTP(mail_host, 587, timeout=25) as server:
    server.ehlo()
    server.starttls()
    server.ehlo()
    server.login(SENDER_EMAIL, APP_PASSWORD)
    server.sendmail(SENDER_EMAIL, [RECEIVER_EMAIL], msg.as_string())

print("步驟 4 完成：今日美股簡報雲端發送成功！", flush=True)


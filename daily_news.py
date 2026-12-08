import os
import yfinance as yf
from openai import OpenAI
import smtplib
from email.mime.text import MIMEText
from email.header import Header

# ==========================================
# [Language Switch] Options:
# "EN"        -> English Only (Default)
# "ZH"        -> Traditional Chinese Only
# "BILINGUAL" -> English & Traditional Chinese
# ==========================================
LANGUAGE = "EN"

# 1. Load secrets from GitHub Actions environment variables
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
SENDER_EMAIL = os.environ.get("SENDER_EMAIL")
APP_PASSWORD = os.environ.get("APP_PASSWORD")
RECEIVER_EMAIL = os.environ.get("RECEIVER_EMAIL")

print(f"Starting US Stocks & ETFs briefing task (Language: {LANGUAGE})...", flush=True)

# 2. Fetch US Stocks & ETFs market data and moving average trends
WATCHLIST = {
    "SPY": ("S&P 500 ETF", "標普500 ETF"),
    "QQQ": ("Nasdaq 100 ETF", "納指100 ETF"),
    "VOO": ("Vanguard S&P 500", "Vanguard 標普500"),
    "NVDA": ("NVIDIA", "輝達"),
    "AAPL": ("Apple", "蘋果"),
    "MSFT": ("Microsoft", "微軟"),
    "TSLA": ("Tesla", "特斯拉"),
}

stock_lines = []
table_rows = ""

for symbol, (en_name, zh_name) in WATCHLIST.items():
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
            trend_en = "Strong Bullish (Above MA5 & MA20)"
            trend_zh = "強勢多頭 (站穩5/20日線)"
        elif close < ma5 < ma20:
            trend_en = "Strong Bearish (Below MA5 & MA20)"
            trend_zh = "弱勢空頭 (跌破5/20日線)"
        elif close > ma20:
            trend_en = "Consolidating Bullish (Above MA20)"
            trend_zh = "震盪偏多 (20日線之上)"
        else:
            trend_en = "Consolidating Bearish (Below MA20)"
            trend_zh = "震盪偏弱 (20日線之下)"

        if LANGUAGE == "EN":
            display_name = en_name
            trend = trend_en
        elif LANGUAGE == "ZH":
            display_name = zh_name
            trend = trend_zh
        else:
            display_name = f"{en_name} / {zh_name}"
            trend = f"{trend_en}<br><span style='color:#666;font-size:12px;'>{trend_zh}</span>"

        # US market convention: Green for up, Red for down
        color = "#188038" if pct > 0 else ("#d93025" if pct < 0 else "#555")
        sign = "+" if pct > 0 else ""

        stock_lines.append(f"- {en_name} ({symbol}): Price \${close:.2f}, Daily Change {sign}{pct:.2f}%, Trend: {trend_en}")
        table_rows += f"""
        <tr>
            <td style="padding:8px; border-bottom:1px solid #eee;"><b>{symbol}</b> ({display_name})</td>
            <td style="padding:8px; border-bottom:1px solid #eee; text-align:right;">\${close:.2f}</td>
            <td style="padding:8px; border-bottom:1px solid #eee; text-align:right; color:{color};"><b>{sign}{pct:.2f}%</b></td>
            <td style="padding:8px; border-bottom:1px solid #eee;">{trend}</td>
        </tr>
        """
    except Exception as e:
        print(f"Failed to fetch {symbol}: {e}", flush=True)

stock_text = "\n".join(stock_lines)

if LANGUAGE == "EN":
    tbl_title = "📊 US Stocks & ETFs Market Watch & Moving Average Trends"
    col_ticker, col_price, col_chg, col_trend = "Ticker", "Close", "Change", "Trend Status"
elif LANGUAGE == "ZH":
    tbl_title = "📊 美股與 ETF 最新行情與均線趨勢"
    col_ticker, col_price, col_chg, col_trend = "標的", "收盤價", "日漲跌", "趨勢狀態"
else:
    tbl_title = "📊 US Stocks & ETFs Market Watch / 美股與 ETF 行情趨勢"
    col_ticker, col_price, col_chg, col_trend = "Ticker / 標的", "Close / 收盤價", "Change / 日漲跌", "Trend / 趨勢狀態"

stock_table_html = f"""
<h3>{tbl_title}</h3>
<table style="width:100%; border-collapse:collapse; margin-bottom:20px; font-size:14px;">
    <tr style="background:#f5f5f5; text-align:left;">
        <th style="padding:8px; border-bottom:2px solid #ddd;">{col_ticker}</th>
        <th style="padding:8px; border-bottom:2px solid #ddd; text-align:right;">{col_price}</th>
        <th style="padding:8px; border-bottom:2px solid #ddd; text-align:right;">{col_chg}</th>
        <th style="padding:8px; border-bottom:2px solid #ddd;">{col_trend}</th>
    </tr>
    {table_rows}
</table>
<hr style="border:none; border-top:1px solid #eee; margin:20px 0;">
"""
print(f"Step 1 complete: Fetched {len(stock_lines)} US stocks & ETFs!", flush=True)

# 3. Fetch latest US financial news (keep concise for fast AI response)
news_list = []
for sym in ["SPY", "QQQ", "NVDA", "AAPL", "TSLA"]:
    try:
        items = yf.Ticker(sym).news or []
        for item in items[:2]:
            content = item.get("content", item)
            title = content.get("title", "")
            summary = content.get("summary", "")[:150]
            if title:
                news_list.append(f"- [{sym}] {title}: {summary}")
    except Exception as e:
        print(f"Failed to fetch news for {sym}: {e}", flush=True)

raw_news_text = "\n".join(dict.fromkeys(news_list))
print(f"Step 2 complete: Fetched {len(news_list)} US news articles! Calling AI...", flush=True)

# 4. Call OpenRouter free AI model (with fast timeout & fallback models)
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
    timeout=25.0,
    max_retries=0,
)

if LANGUAGE == "EN":
    lang_instruction = "Write the entire report in clear, professional English."
    sys_role = "You are a senior US equity and ETF financial editor. Output clean HTML only."
    email_subject = "📈 Daily US Stocks & ETFs AI Market Briefing"
elif LANGUAGE == "ZH":
    lang_instruction = "Write the entire report in clear, professional Traditional Chinese."
    sys_role = "You are a senior US equity and ETF financial editor writing in Traditional Chinese. Output clean HTML only."
    email_subject = "📈 每日美股與 ETF 趨勢 AI 篩選簡報"
else:
    lang_instruction = "Write in English & Traditional Chinese BILINGUAL format: for every heading and bullet point, write the English version first, immediately followed by the Traditional Chinese translation."
    sys_role = "You are a bilingual (English & Traditional Chinese) US equity financial editor. Output clean HTML only."
    email_subject = "📈 Daily US Stocks & ETFs AI Briefing | 每日美股與 ETF 雙語簡報"

prompt = f"""
You are a professional US equity and ETF analyst. Based on the [Watchlist Market Data] and [Latest US Financial News] below, create a concise daily briefing.
{lang_instruction}
Format directly as clean HTML using <h3>, <ul>, <li> tags (do NOT wrap in ```html code blocks), containing two sections:
1. [Market & Watchlist Trend Summary] (2-3 concise takeaways on current US market momentum and watchlist performance)
2. [Top 3 to 5 Key US Stock & ETF News] (For each item include: Core Event, Related Tickers, Bullish/Bearish Impact & Brief Commentary)

[Watchlist Market Data]:
{stock_text}

[Latest US Financial News]:
{raw_news_text}
"""

ai_report = ""
for m in ["openrouter/free", "google/gemma-3-27b-it:free", "meta-llama/llama-3.3-70b-instruct:free"]:
    try:
        print(f"Trying model: {m}...", flush=True)
        response = client.chat.completions.create(
            model=m,
            messages=[
                {"role": "system", "content": sys_role},
                {"role": "user", "content": prompt}
            ]
        )
        ai_report = response.choices.message.content
        if ai_report:
            break
    except Exception as e:
        print(f"Model {m} failed or timed out: {e}", flush=True)

if not ai_report:
    ai_report = "<p>AI summary temporarily unavailable due to free tier rate limits. Please review the market data table above.</p>"

html_report = stock_table_html + ai_report
print("Step 3 complete: AI analysis finished! Connecting to Gmail SMTP...", flush=True)

# 5. Send HTML email via Gmail SMTP
msg = MIMEText(html_report, "html", "utf-8")
msg["Subject"] = Header(email_subject, "utf-8")
msg["From"] = SENDER_EMAIL
msg["To"] = RECEIVER_EMAIL

mail_host = "smtp." + "gmail.com"
with smtplib.SMTP(mail_host, 587, timeout=25) as server:
    server.ehlo()
    server.starttls()
    server.ehlo()
    server.login(SENDER_EMAIL, APP_PASSWORD)
    server.sendmail(SENDER_EMAIL, [RECEIVER_EMAIL], msg.as_string())

print("Step 4 complete: Daily US market briefing sent successfully!", flush=True)

import os
import urllib.request
import ssl
import feedparser
from openai import OpenAI
import smtplib
from email.mime.text import MIMEText
from email.header import Header

# 1. 從 GitHub 安全保險箱讀取密鑰
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
SENDER_EMAIL = os.environ.get("SENDER_EMAIL")
APP_PASSWORD = os.environ.get("APP_PASSWORD")
RECEIVER_EMAIL = os.environ.get("RECEIVER_EMAIL")

print("開始執行任務...", flush=True)

# 2. 抓取香港財經新聞
context = ssl._create_unverified_context()
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

rss_urls = [
    "http://www.news.gov.hk/rss/news/topstories_zh.xml",
    "https://www.hkex.com.hk/Services/RSS-Feeds/News-Releases?sc_lang=zh-HK"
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
print(f"步驟 1 完成：成功抓取到 {len(news_list)} 條新聞！正在呼叫 AI...", flush=True)

# 3. 呼叫 OpenRouter 免費 AI 模型（設定 40 秒超時）
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
    timeout=40.0,
)

prompt = f"""
你是一位專業的港股財經分析師。請閱讀以下最新財經快訊，篩選出對「港股市場、恒生指數或主要香港上市公司」最相關的 3 到 5 條核心情報。
請用繁體中文輸出，並直接排成簡潔美觀的 HTML 格式（使用 <h3>、<ul>、<li> 標籤，不要輸出 ```html 標記），每條包含：
1. 【核心事件】
2. 【相關港股代號與名稱】
3. 【利好/利空判斷與簡評】

新聞素材如下：
{raw_news_text}
"""

response = client.chat.completions.create(
    model="openrouter/free",
    messages=[
        {"role": "system", "content": "你是一位專注香港股市的資深財經編輯，只輸出乾淨的 HTML 內容。"},
        {"role": "user", "content": prompt}
    ]
)
html_report = response.choices[0].message.content
print("步驟 2 完成：AI 分析完成！正在連線 Gmail 寄信...", flush=True)

# 4. 透過 Gmail 自動發送 HTML 郵件（設定 25 秒超時）
msg = MIMEText(html_report, "html", "utf-8")
msg["Subject"] = Header("📈 每日港股與財經熱點 AI 篩選簡報", "utf-8")
msg["From"] = SENDER_EMAIL
msg["To"] = RECEIVER_EMAIL

with smtplib.SMTP("https://gmail.com", 587, timeout=25) as server:
    server.ehlo()
    server.starttls()
    server.ehlo()
    server.login(SENDER_EMAIL, APP_PASSWORD)
    server.sendmail(SENDER_EMAIL, [RECEIVER_EMAIL], msg.as_string())

print("步驟 3 完成：今日港股簡報雲端發送成功！", flush=True)


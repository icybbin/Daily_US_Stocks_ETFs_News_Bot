import re
import os
import time
import io
import math
import yfinance as yf
import matplotlib.pyplot as plt
from openai import OpenAI
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.header import Header

# ==========================================
# [Language Switch] Options:
# "BILINGUAL" -> English & Traditional Chinese (Default)
# "EN"        -> English Only
# "ZH"        -> Traditional Chinese Only
# ==========================================
LANGUAGE = "BILINGUAL"

# 1. Load secrets from GitHub Actions environment variables
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
SENDER_EMAIL = os.environ.get("SENDER_EMAIL")
APP_PASSWORD = os.environ.get("APP_PASSWORD")
RECEIVER_EMAIL = os.environ.get("RECEIVER_EMAIL")

print(f"Starting US Stocks & ETFs briefing task (Language: {LANGUAGE})...", flush=True)

# 2. Watchlist & Chart Tickers (Feel free to customize)
WATCHLIST = {
    "SPY": ("S&P 500 ETF", "標普500 ETF"),
    "QQQ": ("Nasdaq 100 ETF", "納指100 ETF"),
    "VOO": ("Vanguard S&P 500", "Vanguard 標普500"),
    "VTI": ("Vanguard Total Stock Market", "Vanguard 全美股市"),
    "NVDA": ("NVIDIA", "輝達"),
    "AAPL": ("Apple", "蘋果"),
    "MSFT": ("Microsoft", "微軟"),
    "TSLA": ("Tesla", "特斯拉"),
}
CHART_SYMBOLS = ["SPY", "QQQ", "VOO", "VTI"]


stock_lines = []
table_rows = ""
chart_images = []

for symbol, (en_name, zh_name) in WATCHLIST.items():
    try:
        hist = yf.Ticker(symbol).history(period="2mo")
        if len(hist) < 2:
            continue
        closes = hist["Close"].dropna()
        if len(closes) < 2:
            continue
        close = closes.iloc[-1]
        prev = closes.iloc[-2]
        pct = ((close - prev) / prev) * 100 if prev else float("nan")
        pct_valid = math.isfinite(pct)
        pct_text = f"{'+' if pct_valid and pct > 0 else ''}{pct:.2f}%" if pct_valid else "—"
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
            display_name = f"{en_name}<br><span style='color:#666;font-size:12px;'>{zh_name}</span>"
            trend = f"{trend_en}<br><span style='color:#666;font-size:12px;'>{trend_zh}</span>"

        # US market convention: Green for up, Red for down
               # US market convention: Green for up, Red for down
        color = "#188038" if pct_valid and pct > 0 else ("#d93025" if pct_valid and pct < 0 else "#555")
        sign = "+" if pct_valid and pct > 0 else ""

        # Sparkline 
        spark_data = hist["Close"].tail(30)
        fig_sp, ax_sp = plt.subplots(figsize=(1.8, 0.55), dpi=100)
        ax_sp.plot(range(len(spark_data)), spark_data, color=color, linewidth=1.8)
        ax_sp.fill_between(range(len(spark_data)), spark_data, spark_data.min(), color=color, alpha=0.12)
        ax_sp.axis("off")
        plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
        buf_sp = io.BytesIO()
        plt.savefig(buf_sp, format="png", transparent=True)
        plt.close(fig_sp)
        buf_sp.seek(0)
        spark_cid = f"spark_{symbol}"
        chart_images.append((spark_cid, buf_sp.read()))
        # -------------------------------------------------------

        stock_lines.append(f"- {en_name} ({symbol}): Price ${close:.2f}, Daily Change {pct_text}, Trend: {trend_en}")
        table_rows += f"""
        <tr>
            <td style="padding:8px; border-bottom:1px solid #eee;"><b>{symbol}</b><br>{display_name}</td>
            <td style="padding:8px; border-bottom:1px solid #eee; text-align:center;">
                <img src="cid:{spark_cid}" style="width:90px; height:28px; display:block; margin:0 auto;">
            </td>
            <td style="padding:8px; border-bottom:1px solid #eee; text-align:right;"><b>${close:.2f}</b></td>
            <td style="padding:8px; border-bottom:1px solid #eee; text-align:right; color:{color};"><b>{pct_text}</b></td>
            <td style="padding:8px; border-bottom:1px solid #eee;">{trend}</td>
        </tr>
        """
        
        # Generate 30-day trend chart if in CHART_SYMBOLS
        if symbol in CHART_SYMBOLS:
            plot_data = hist.tail(30).copy()
            plot_data["MA5"] = hist["Close"].rolling(5).mean().tail(30)
            plot_data["MA20"] = hist["Close"].rolling(20).mean().tail(30)

            plt.figure(figsize=(7, 3.0), dpi=120)
            dates = [d.strftime("%m-%d") for d in plot_data.index]
            plt.plot(dates, plot_data["Close"], label="Close", color="#1a73e8", linewidth=2)
            plt.plot(dates, plot_data["MA5"], label="MA5", color="#f9ab00", linestyle="--", linewidth=1.2)
            plt.plot(dates, plot_data["MA20"], label="MA20", color="#e37400", linestyle=":", linewidth=1.2)

            plt.title(f"{symbol} ({en_name}) - 30-Day Trend (${close:.2f} | {pct_text})", fontsize=10, fontweight="bold")
            plt.xticks(dates[::5], fontsize=8)
            plt.yticks(fontsize=8)
            plt.grid(True, linestyle="--", alpha=0.4)
            plt.legend(loc="upper left", fontsize=8)
            plt.tight_layout()

            buf = io.BytesIO()
            plt.savefig(buf, format="png")
            plt.close()
            buf.seek(0)
            chart_images.append((symbol, buf.read()))

    except Exception as e:
        print(f"Failed to fetch {symbol}: {e}", flush=True)

stock_text = "\n".join(stock_lines)

if LANGUAGE == "EN":
    tbl_title = "US Stocks & ETFs Market Watch & Trends"
    chart_title = "30-Day Price & Moving Average Charts"
    col_ticker, col_chart, col_price, col_chg, col_trend = "Ticker", "30D Trend", "Close", "Change", "Trend Status"
elif LANGUAGE == "ZH":
    tbl_title = "美股與 ETF 最新行情與均線趨勢"
    chart_title = "重點 ETF 近 30 日走勢圖"
    col_ticker, col_chart, col_price, col_chg, col_trend = "標的", "30日走勢", "收盤價", "日漲跌", "趨勢狀態"
else:
    tbl_title = "US Stocks & ETFs Market Watch | 美股與 ETF 行情趨勢"
    chart_title = "30-Day Price Trend Charts | 近 30 日走勢圖"
    col_ticker, col_chart, col_price, col_chg, col_trend = "Ticker / 標的", "30D / 走勢", "Close / 收盤價", "Change / 日漲跌", "Trend / 趨勢狀態"


charts_html = ""
for sym, _ in chart_images:
    if not sym.startswith("spark_"):
        charts_html += f'<div style="margin:10px 0; text-align:center;"><img src="cid:{sym}" style="max-width:100%; border:1px solid #eee; border-radius:6px;"></div>'

stock_section_html = f"""
<h3>{tbl_title}</h3>
<table style="width:100%; border-collapse:collapse; margin-bottom:20px; font-size:14px;">
    <tr style="background:#f5f5f5; text-align:left;">
        <th style="padding:8px; border-bottom:2px solid #ddd;">{col_ticker}</th>
        <th style="padding:8px; border-bottom:2px solid #ddd; text-align:center;">{col_chart}</th>
        <th style="padding:8px; border-bottom:2px solid #ddd; text-align:right;">{col_price}</th>
        <th style="padding:8px; border-bottom:2px solid #ddd; text-align:right;">{col_chg}</th>
        <th style="padding:8px; border-bottom:2px solid #ddd;">{col_trend}</th>
    </tr>
    {table_rows}
</table>

<h3>{chart_title}</h3>
{charts_html}
<hr style="border:none; border-top:1px solid #eee; margin:20px 0;">
"""
print(f"Step 1 complete: Fetched {len(stock_lines)} tickers & generated {len(chart_images)} charts!", flush=True)

# 3. Fetch latest US financial news
news_list = []
for sym in ["SPY", "QQQ", "NVDA", "AAPL", "TSLA"]:
    try:
        items = yf.Ticker(sym).news or []
        for item in items[:3]:
            content = item.get("content", item)
            title = content.get("title", "")
            summary = content.get("summary", "")[:180]
            if title:
                news_list.append(f"- [{sym}] {title}: {summary}")
    except Exception as e:
        print(f"Failed to fetch news for {sym}: {e}", flush=True)

raw_news_text = "\n".join(dict.fromkeys(news_list))
print(f"Step 2 complete: Fetched {len(news_list)} US news articles! Calling AI...", flush=True)

# 4. Call OpenRouter free AI model to analyze market & news
or_base = "https://openrouter." + "ai" + "/api/v1"
client = OpenAI(
    base_url=or_base,
    api_key=OPENROUTER_API_KEY,
    timeout=30.0,
    max_retries=1,
)

if LANGUAGE == "EN":
    sys_role = "You are a senior US equity and ETF financial editor. Output clean HTML only."
    email_subject = "Daily US Stocks & ETFs AI Market Briefing"
    html_template = """
    <h3 style="color: #111; border-bottom: 2px solid #1a73e8; padding-bottom: 6px; margin-top: 24px; margin-bottom: 16px;">
        1. Market & Watchlist Trend Summary
    </h3>
    <div style="background-color: #ffffff; border: 1px solid #e0e0e0; border-radius: 6px; padding: 12px 16px; margin-bottom: 12px;">
        <div style="font-size: 14px; color: #111;">
            <b>{{ENGLISH_TAKEAWAY_TITLE}}</b> {{ENGLISH_ANALYSIS_SENTENCE}}
        </div>
    </div>
    <!-- Repeat the above block for 3 takeaways total -->

    <h3 style="color: #111; border-bottom: 2px solid #1a73e8; padding-bottom: 6px; margin-top: 28px; margin-bottom: 16px;">
        2. Top 5 Key US Stock & ETF News
    </h3>
    <div style="background-color: #f8f9fa; border: 1px solid #e8eaed; border-left: 4px solid #1a73e8; border-radius: 6px; padding: 14px 16px; margin-bottom: 20px;">
        <div style="font-size: 16px; font-weight: bold; color: #111; margin-bottom: 10px; padding-bottom: 8px; border-bottom: 1px dashed #dcdcdc;">
            1. {{ENGLISH_NEWS_HEADLINE}}
        </div>
        <div style="font-size: 13px; margin-bottom: 8px;">
            <b>Related Tickers:</b> <span style="color: #1a73e8; font-weight: bold;">TICKER1, TICKER2</span>
        </div>
        <div style="font-size: 14px; color: #222; margin-bottom: 10px;">
            <b>Core Event:</b> Concise English summary of the event.
        </div>
        <div style="font-size: 14px; color: #222; line-height: 1.5;">
            <b>Impact & Commentary:</b>
            <span style="display:inline-block; padding:1px 7px; border-radius:4px; font-size:12px; font-weight:bold; background-color:#e8eaed; color:#3c4043; margin-right:4px;">Bullish / Bearish / Neutral</span>
            Detailed English commentary.
        </div>
    </div>
    <!-- Repeat the above news card block for all 5 news items (numbered 1 to 5) -->
    """

elif LANGUAGE == "ZH":
    sys_role = "You are a senior US equity and ETF financial editor writing in Traditional Chinese. Output clean HTML only."
    email_subject = "每日美股與 ETF 趨勢 AI 篩選簡報"
    html_template = """
    <h3 style="color: #111; border-bottom: 2px solid #1a73e8; padding-bottom: 6px; margin-top: 24px; margin-bottom: 16px;">
        1. 市場與觀察清單趨勢總結
    </h3>
    <div style="background-color: #ffffff; border: 1px solid #e0e0e0; border-radius: 6px; padding: 12px 16px; margin-bottom: 12px;">
        <div style="font-size: 14px; color: #111;">
            <b>{{繁體中文重點標題}}</b> {{繁體中文簡潔分析，前面不要加任何圓點}}
        </div>
    </div>
    <!-- 重複以上區塊共 3 點重點總結 -->

    <h3 style="color: #111; border-bottom: 2px solid #1a73e8; padding-bottom: 6px; margin-top: 28px; margin-bottom: 16px;">
        2. 美股與 ETF 五大重點新聞
    </h3>
    <div style="background-color: #f8f9fa; border: 1px solid #e8eaed; border-left: 4px solid #1a73e8; border-radius: 6px; padding: 14px 16px; margin-bottom: 20px;">
        <div style="font-size: 16px; font-weight: bold; color: #111; margin-bottom: 10px; padding-bottom: 8px; border-bottom: 1px dashed #dcdcdc;">
            1. {{繁體中文新聞主標題}}
        </div>
        <div style="font-size: 13px; margin-bottom: 8px;">
            <b>相關標的：</b> <span style="color: #1a73e8; font-weight: bold;">TICKER1, TICKER2</span>
        </div>
        <div style="font-size: 14px; color: #222; margin-bottom: 10px;">
            <b>核心事件：</b> 繁體中文事件摘要。
        </div>
        <div style="font-size: 14px; color: #222; line-height: 1.5;">
            <b>多空影響與點評：</b>
            <span style="display:inline-block; padding:1px 7px; border-radius:4px; font-size:12px; font-weight:bold; background-color:#e8eaed; color:#3c4043; margin-right:4px;">偏多 / 偏空 / 中性</span>
            繁體中文詳細解讀與影響分析。
        </div>
    </div>
    <!-- 重複以上新聞卡片共 5 則新聞（編號 1 至 5） -->
    """

else:
    sys_role = "You are a bilingual (English & Traditional Chinese) US equity financial editor. Output clean HTML only."
    email_subject = "Daily US Stocks & ETFs AI Briefing | 每日美股與 ETF 雙語簡報"
    html_template = """
    <h3 style="color: #111; border-bottom: 2px solid #1a73e8; padding-bottom: 6px; margin-top: 24px; margin-bottom: 16px;">
        1. Market & Watchlist Trend Summary | 市場與觀察清單趨勢總結
    </h3>
    <div style="background-color: #ffffff; border: 1px solid #e0e0e0; border-radius: 6px; padding: 12px 16px; margin-bottom: 12px;">
        <div style="font-size: 14px; color: #111; margin-bottom: 4px;">
            <b>{{ENGLISH_TAKEAWAY_TITLE}}</b> {{ENGLISH_ANALYSIS_SENTENCE}}
        </div>
        <div style="font-size: 13px; color: #555;">
            <b>{{繁體中文重點標題}}</b> {{繁體中文簡潔分析，前面不要加任何圓點}}
        </div>
    </div>
    <!-- Repeat the above takeaway block for 3 takeaways total -->

    <h3 style="color: #111; border-bottom: 2px solid #1a73e8; padding-bottom: 6px; margin-top: 28px; margin-bottom: 16px;">
        2. Top 5 Key US Stock & ETF News | 美股與 ETF 五大重點新聞
    </h3>
    <div style="background-color: #f8f9fa; border: 1px solid #e8eaed; border-left: 4px solid #1a73e8; border-radius: 6px; padding: 14px 16px; margin-bottom: 20px;">
        <div style="font-size: 16px; font-weight: bold; color: #111; line-height: 1.4;">
            1. {{ENGLISH_NEWS_HEADLINE}}
        </div>
        <div style="font-size: 14px; font-weight: bold; color: #444; margin-top: 2px; margin-bottom: 10px; padding-bottom: 8px; border-bottom: 1px dashed #dcdcdc;">
            {{繁體中文新聞主標題}}
        </div>
        <div style="font-size: 13px; margin-bottom: 8px;">
            <b>Related Tickers / 相關標的：</b> <span style="color: #1a73e8; font-weight: bold;">TICKER1, TICKER2</span>
        </div>
        <div style="font-size: 14px; color: #222; margin-bottom: 2px;">
            <b>Core Event / 核心事件：</b> English summary of the event.
        </div>
        <div style="font-size: 13px; color: #555; margin-bottom: 10px;">
            繁體中文事件摘要。
        </div>
        <div style="font-size: 14px; color: #222; margin-bottom: 4px; line-height: 1.5;">
            <b>Impact & Commentary / 多空影響與點評：</b>
            <span style="display:inline-block; padding:1px 7px; border-radius:4px; font-size:12px; font-weight:bold; background-color:#e8eaed; color:#3c4043; margin-right:4px;">Bullish / Bearish / Neutral</span>
            English detailed commentary.
        </div>
        <div style="font-size: 13px; color: #555; line-height: 1.5;">
            <span style="display:inline-block; padding:1px 7px; border-radius:4px; font-size:12px; font-weight:bold; background-color:#e8eaed; color:#3c4043; margin-right:4px;">偏多 / 偏空 / 中性</span>
            繁體中文詳細解讀與影響分析。
        </div>
    </div>
    <!-- Repeat the above news card block for all 5 news items (numbered 1 to 5) -->
    """

prompt = f"""
You are a professional US equity and ETF analyst. Based on the [Watchlist Market Data] and [Latest US Financial News] below, create a comprehensive daily briefing.

CRITICAL FORMATTING RULES:
1. Output raw, clean HTML ONLY (do NOT wrap in ```html code blocks).
2. DO NOT use <ul> or <li> bullet lists anywhere in your response (no black bullet dots).
3. Strictly follow the exact <div> card layout and inline CSS styles shown in the template below, writing ONLY in the language(s) shown in the template.
4. Ensure generous spacing between each news item.
5. The template contains placeholders in double curly braces, like {{ENGLISH_TAKEAWAY_TITLE}}. Replace EVERY placeholder with your own words. NEVER output the braces, the placeholder names, or labels such as [English Takeaway Title] or [繁體中文重點標題] in your reply.
6. For the sentiment badge <span>, set style to:
   - Bullish / 偏多: background-color:#e6f4ea; color:#137333;
   - Bearish / 偏空: background-color:#fce8e6; color:#c5221f;
   - Neutral / Mixed / 中性: background-color:#e8eaed; color:#3c4043;
7. NUMBER UNITS: million = 百萬, billion = 十億, trillion = 萬億. Convert carefully: $687.4 million = 6.874 億美元 (NOT 687.4 億); $19 billion = 190 億美元 (NOT 1,900 億). The first time a large amount appears in the Chinese text, keep the original English figure in parentheses, e.g. 6.874 億美元（$687.4 million）, so readers can cross-check. Never change a number's magnitude when translating.
8. TRANSLATION FIDELITY: The Chinese text must translate the English text directly above it — same company, same person, same event, same numbers. Use ONLY these fixed Chinese names for watchlist tickers: SPY = 標普500 ETF; QQQ = 納指100 ETF; VOO = Vanguard 標普500; VTI = Vanguard 全美股市; NVDA = 輝達; AAPL = 蘋果; MSFT = 微軟; TSLA = 特斯拉. NVDA is NOT 納斯達克 and VOO is NOT 道瓊斯. Morgan Stanley = 摩根士丹利 (NOT 摩根大通, which is JPMorgan). For any company not in this fixed list, keep its English name in the Chinese text; do not invent or guess a Chinese name. Never copy another item's Chinese text into this item.

{html_template}

[Watchlist Market Data]:
{stock_text}

[Latest US Financial News]:
{raw_news_text}
"""


ai_report = ""
# Free-tier limits are often momentary or provider-specific, so retry once
# after a wait, then fall back to specific free models. The table/charts
# still go out either way; total failure only loses the AI section.
AI_MODELS = [
    "openrouter/free",
    "openrouter/free",
    "google/gemma-4-31b-it:free",
    "nvidia/nemotron-3.5-lightning:free",
]
for attempt, model_name in enumerate(AI_MODELS, start=1):
    if attempt > 1:
        time.sleep(60)
    try:
        print(f"Trying model: {model_name} (attempt {attempt}/{len(AI_MODELS)})...", flush=True)
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": sys_role},
                {"role": "user", "content": prompt}
            ]
        )
        ai_report = response.choices[0].message.content
        if ai_report:
            ai_report = ai_report.replace("```html", "").replace("```", "").strip()
            # Safety net: strip any template labels/placeholders the model copied literally
            ai_report = re.sub(r'\[(English Takeaway Title|Takeaway Title|繁體中文重點標題)\]\s*[:：]\s*', '', ai_report)
            ai_report = re.sub(r'\{\{[^}]*\}\}', '', ai_report)
            if ai_report:
                break
        print(f"AI model {model_name} returned empty content.", flush=True)
        ai_report = ""
    except Exception as e:
        # Log the real error in Actions; email wording stays generic because
        # not every failure is actually a rate limit.
        print(f"AI model error {model_name} (attempt {attempt}/{len(AI_MODELS)}): {type(e).__name__}: {e}", flush=True)

if not ai_report:
    ai_report = "<p>AI news analysis is temporarily unavailable today. Please check the market table and charts above.</p>"

full_html = f"""
<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; max-width: 680px; margin: 0 auto; color: #222; line-height: 1.6;">
    {stock_section_html}
    {ai_report}
</div>
"""
print("Step 3 complete: AI analysis & charts ready! Connecting to Gmail SMTP...", flush=True)


# 5. Send HTML email via Gmail SMTP
receivers = [email.strip() for email in RECEIVER_EMAIL.split(",") if email.strip()]

msg = MIMEMultipart("related")
msg["Subject"] = Header(email_subject, "utf-8")
msg["From"] = SENDER_EMAIL

msg["To"] = SENDER_EMAIL
msg["Bcc"] = ", ".join(receivers)
msg.attach(MIMEText(full_html, "html", "utf-8"))

for sym, img_bytes in chart_images:
    img = MIMEImage(img_bytes)
    img.add_header("Content-ID", f"<{sym}>")
    img.add_header("Content-Disposition", "inline", filename=f"{sym}.png")
    msg.attach(img)

mail_host = "smtp." + "gmail.com"
with smtplib.SMTP(mail_host, 587, timeout=25) as server:
    server.ehlo()
    server.starttls()
    server.ehlo()
    server.login(SENDER_EMAIL, APP_PASSWORD)
    server.sendmail(SENDER_EMAIL, [SENDER_EMAIL] + receivers, msg.as_string())

print("Step 4 complete: Daily US market briefing sent successfully!", flush=True)

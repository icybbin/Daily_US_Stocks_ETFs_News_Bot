# 📈 Daily US Stocks & ETFs AI Market Briefing Bot

> **[English](#english-version) | [繁中](#繁中版本)**

---

<a id="english-version"></a>
## English Version

Hi! This is an automated US equity & ETF market intelligence, technical chart generator, and AI financial briefing tool powered by **Python**, **yfinance**, **Matplotlib**, **OpenRouter AI**, and **GitHub Actions**.
Every trading day, the bot fetches real-time closing prices, calculates moving averages (MA5 & MA20), renders inline 30-day trend charts and table sparklines, summarizes top Wall Street news via LLMs, and delivers a clean, responsive HTML briefing directly to your inbox.

### 💡 Motivation & Background

> *"Built with AI assistance to turn a cluttered daily routine into a clean, personalized morning market briefing!"*

The inspiration behind this tool came from a routine market email titled **"Today's Update"** that arrives in my work inbox every morning. While helpful, it often includes too much information I'm not particularly interested in, and the plain-text numbers lack visual intuition and clarity. 

Because of this, I wanted a **personalized morning briefing dedicated exclusively to US stocks and US ETFs**—focusing solely on the tickers I truly care about, using trend charts to visualize price changes and moving average momentum at a glance, and leveraging AI to distill overwhelming overnight news into clear, structured takeaways.

What started as a personal tool to help me grasp US market movements thoroughly in just one or two minutes each morning now runs smoothly on full autopilot. If you are also looking for a clean, visual, and fully customizable daily US market briefing, feel free to fork and use it. Thank you!

### ✨ Key Features

* **Automated Market Watch & MA Trend Detection**: Fetches latest prices and daily changes via `yfinance` for major US ETFs (`SPY`, `QQQ`, `VOO`, `VTI`) and mega-cap tech stocks (`NVDA`, `AAPL`, `MSFT`, `TSLA`), automatically classifying momentum based on **MA5** and **MA20** crossovers.
* **Inline Sparklines & 30-Day Trend Charts**: Dynamically generates minimalist 30-day sparkline charts for every row in the watchlist table, plus high-resolution 30-day price & moving average charts embedded directly via MIME `Content-ID` (no external image hosting needed).
* **Multi-Model AI News Curation & Sentiment Analysis**: Aggregates top financial headlines, deduplicates stories, and uses **OpenRouter API** with automatic free-model fallback (`Llama 3.3 70B`, `Qwen 3`, `Mistral`, etc.) to extract the Top 5 market-moving events with **Bullish / Bearish / Neutral** sentiment badges.
* **Flexible Language Switch (`LANGUAGE`)**: Supports `"BILINGUAL"` (English + Traditional Chinese side-by-side), `"EN"` (English Only), and `"ZH"` (Traditional Chinese Only) via a single configuration variable.
- **Zero-Server Cloud Automation:** Runs on GitHub Actions and is triggered on time via `workflow_dispatch` using an external scheduler (e.g., cron-job.org) to avoid GitHub native cron delays or skipped runs, then sends formatted HTML emails via Gmail SMTP.

### 🛠️ Tech Stack

* **Language**: Python 3.11+
* **Market Data & Visualization**: `yfinance`, `matplotlib`
* **AI Engine**: `openai` SDK connected to **OpenRouter API** (Multi-model fallback)
* **Delivery & CI/CD**: `smtplib` (MIME Multipart HTML + Inline Images), **GitHub Actions**, **GitHub Secrets**

### ⚙️ Configuration & Setup

1. **Fork or Clone** this repository.
2. Go to **Settings -> Secrets and variables -> Actions** and add the following Repository Secrets:
   * `OPENROUTER_API_KEY`: Your API key from [OpenRouter](https://openrouter.ai).
   * `SENDER_EMAIL`: Your Gmail address used to send the briefing.
   * `APP_PASSWORD`: Your 16-character [Google App Password](https://google.com).
   * `RECEIVER_EMAIL`: Destination email address for receiving the daily report.
3. *(Optional)* Customize `LANGUAGE`, `WATCHLIST`, or `CHART_SYMBOLS` at the top of `daily_news.py`.
4. **Set up Reliable Daily Scheduling (External Cron via `workflow_dispatch`):**
   - Since GitHub Actions' built-in `schedule` (cron) can be delayed or dropped under high load, this workflow uses `workflow_dispatch` for exact timing.
   - Generate a **Fine-grained Personal Access Token** in GitHub (`Settings -> Developer settings -> Personal access tokens -> Fine-grained tokens`) with **Actions: Read and write** permission for this repository.
   - Create a free daily job on **cron-job.org** (e.g., `08:30` `Asia/Hong_Kong`) with the following HTTP request settings:
     - **Method:** `POST`
     - **URL:** `https://api.github.com/repos/<YOUR_USERNAME>/<YOUR_REPO>/actions/workflows/daily.yml/dispatches`
     - **Headers:**
       - `Authorization`: `Bearer <YOUR_GITHUB_PAT>`
       - `Accept`: `application/vnd.github+json`
     - **Body:** `{"ref":"main"}`
---

<a id="繁中版本"></a>
## 繁中版本

Hi! 這是一個基於 **Python**、**yfinance**、**Matplotlib**、**OpenRouter AI** 與 **GitHub Actions** 打造的自動化美股與 ETF 情報聚合與視覺化簡報工具。
系統每個交易日自動抓取最新收盤行情、計算均線趨勢、繪製表格迷你走勢圖與近30日均線大圖，並透過大語言模型（LLM）精選五大核心財經新聞與多空點評，最終生成排版美觀的響應式HTML郵件發送至指定信箱。

### 💡 創作初衷與背景

> *「結合 AI 協作打造而成的自動化工具，初衷是為了解決自己每天看盤的小痛點！」*

開發的靈感和動力來自於我的公司郵箱每天早上都會收到一封例行的股市資訊郵件「Today's Update」，但內容往往涵蓋太多我並不太感興趣的信息，并且純文字的數據也不夠直觀和清晰。

所以我一直希望能擁有一份**專屬於自己的美股與美股ETF晨間簡報** ——— 只聚焦在我真正關注的標的上，同時透過走勢圖表一眼就能看清漲跌幅度與均線趨勢，再由AI幫我把紛繁雜亂的隔夜新聞濃縮成清晰、有重點的總結。

這個工具的開發初衷只是為了讓我每天早上花一兩分鐘的時間就能充分詳實的掌握美股動態，如今它已經能穩定全自動運作了。如果您亦都需要一份乾淨、視覺化且完全客製化的美股日報，歡迎直接複製使用！謝謝~

### ✨ 核心功能

* **美股行情追蹤與均線多空判斷**：透過 `yfinance` 自動抓取美股大盤指數 ETF（`SPY`、`QQQ`、`VOO`、`VTI`）及科技龍頭股（`NVDA`、`AAPL`、`MSFT`、`TSLA`）最新數據，並結合 **5日均線（MA5）** 與 **20日均線（MA20）** 自動判定「強勢多頭」、「震盪偏多」、「震盪偏弱」與「弱勢空頭」。
* **內嵌迷你折線圖與 30 日趨勢大圖**：使用 `Matplotlib` 在記憶體中即時繪製每檔標的的 30 日迷你走勢圖（Sparklines）以及重點 ETF 的近 30 日均線圖表，並透過 MIME `Content-ID` 技術直接內嵌於郵件正文，無需依賴外部圖床。
* **多模型備援 AI 新聞去噪與多空點評**：自動彙整最新美股新聞並過濾重複資訊，接入 **OpenRouter API** 並內建多組免費模型自動輪詢機制（`Llama 3.3 70B`、`Qwen 3`、`Mistral` 等），精煉出「市場趨勢總結」與「五大重點新聞卡片」，附帶**偏多 / 偏空 / 中性**彩色徽章標籤。
* **可切換語言模式（`LANGUAGE`）**：支援 `"BILINGUAL"`（英繁雙語對照）、`"EN"`（純英文）與 `"ZH"`（純繁中）三種輸出模式。
- **零伺服器全自動排程：** 利用 GitHub Actions 搭配外部免費排程服務（如 cron-job.org）定時透過 `workflow_dispatch` API 準時觸發執行，避免 GitHub 原生 cron 排程延遲或漏跑，並透過 Gmail SMTP 穩定寄送 HTML 簡報。

### 🛠️ 技術棧

* **程式語言**：Python 3.11+
* **金融數據與繪圖**：`yfinance`、`matplotlib`
* **AI 分析介面**：`openai` SDK 串接 **OpenRouter API**（支援多模型自動備援）
* **郵件與自動化部署**：`smtplib`、**GitHub Actions**、**GitHub Secrets**

### ⚙️ 部署與環境變數設定

1. **Fork 或複製**本專案至GitHub帳號。
2. 前往專案的 **Settings -> Secrets and variables -> Actions**，新增以下四個Repository Secrets：
   * `OPENROUTER_API_KEY`：從 [OpenRouter](https://openrouter.ai)申請的API KEY。
   * `SENDER_EMAIL`：負責寄信的Gmail 信箱帳號。
   * `APP_PASSWORD`：Google帳號生成的16位元[應用程式密碼]。
   * `RECEIVER_EMAIL`：接收每日美股簡報的目標信箱。
3. *（可自行修改）* 可直接在 `daily_news.py` 頂部自訂 `LANGUAGE` 語言模式、`WATCHLIST` 觀察清單或 `CHART_SYMBOLS` 繪圖標的。
4. **設定準時外部排程觸發（`cron-job.org` + `workflow_dispatch`）：**
   - 由於 GitHub Actions 原生 `schedule` 在高負載時可能延遲或略過執行，本專案改用外部排程搭配 `workflow_dispatch` 確保每日準時寄信。
   - 前往 GitHub 產生一組 **Fine-grained Personal Access Token**（`Settings -> Developer settings -> Personal access tokens -> Fine-grained tokens`），僅針對本專案開啟 **Actions: Read and write** 權限。
   - 前往免費排程服務 **cron-job.org** 建立每日任務（例如設定時區 `Asia/Hong_Kong`、時間 `08:30`），並填入以下請求設定：
     - **Request method：** `POST`
     - **URL：** `https://api.github.com/repos/<YOUR_USERNAME>/<YOUR_REPO>/actions/workflows/daily.yml/dispatches`
     - **Headers：**
       - `Authorization`：`Bearer <你的_GITHUB_PAT>`
       - `Accept`：`application/vnd.github+json`
     - **Request body：** `{"ref":"main"}`
    
     
### 🎨 視覺效果
<img width="836" height="912" alt="image" src="https://github.com/user-attachments/assets/4593e112-f84c-4ff1-b331-8e1c4b3843fc" />

<img width="863" height="1123" alt="image" src="https://github.com/user-attachments/assets/291159c9-89e6-4b0a-a900-c7e0c8fbb392" />

<img width="884" height="929" alt="image" src="https://github.com/user-attachments/assets/96112dca-e28c-4210-b49f-74aa6a7fa8c1" />

<img width="857" height="966" alt="image" src="https://github.com/user-attachments/assets/b2364ad0-46a7-4df3-b19b-37663bb294e8" />

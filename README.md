# 📈 每日港股與財經熱點 AI 情報篩選器 (Daily HK Stock News Bot)

這是一個基於 **Python** 與 **GitHub Actions** 打造的自動化財經情報聚合與篩選工具。系統每天早上香港時間 08:30 自動從多個香港主流財經 RSS 源抓取最新快訊，透過大語言模型（LLM）進行語義過濾與核心重點提煉，並自動生成結構化 HTML 早報發送至指定信箱。

## ✨ 核心功能
* **多源情報自動抓取**：自動解析香港電台（RTHK）財經快訊及 Google 新聞香港財經版塊的最新動態。
* **AI 智能去噪與分析**：接入 OpenRouter API 呼叫大語言模型，自動過濾無關廣告與瑣碎資訊，精準提取**核心事件**、**相關港股代號**及**利好/利空簡評**。
* **零伺服器全自動排程**：利用 GitHub Actions 實現每天定時雲端執行，並透過 SMTP 自動發送排版整潔的 HTML 郵件。

## 🛠️ 技術棧 (Tech Stack)
* **語言**：Python 3.11 (`feedparser`, `openai`, `smtplib`, `urllib`)
* **AI 接口**：OpenRouter API (OpenAI SDK 標準介面)
* **自動化與部署**：GitHub Actions (CI/CD 定時排程) & GitHub Secrets (環境變數加密)




----------

# 📈 Daily US Stocks & ETFs AI Market Briefing Bot

> **[English](#english-version) | [繁體中文](#繁體中文版本)**

---

<a id="english-version"></a>
## 🇺🇸 English Version

An automated US equity & ETF market intelligence, technical chart generator, and AI financial briefing tool powered by **Python**, **yfinance**, **Matplotlib**, **OpenRouter AI**, and **GitHub Actions**.

Every trading day, the bot fetches real-time closing prices, calculates moving averages (MA5 & MA20), renders inline 30-day trend charts and table sparklines, summarizes top Wall Street news via LLMs, and delivers a clean, responsive HTML briefing directly to your inbox.

### ✨ Key Features

* **Automated Market Watch & MA Trend Detection**: Fetches latest prices and daily changes via `yfinance` for major US ETFs (`SPY`, `QQQ`, `VOO`, `VTI`) and mega-cap tech stocks (`NVDA`, `AAPL`, `MSFT`, `TSLA`), automatically classifying momentum based on **MA5** and **MA20** crossovers.
* **Inline Sparklines & 30-Day Trend Charts**: Dynamically generates minimalist 30-day sparkline charts for every row in the watchlist table, plus high-resolution 30-day price & moving average charts embedded directly via MIME `Content-ID` (no external image hosting needed).
* **Multi-Model AI News Curation & Sentiment Analysis**: Aggregates top financial headlines, deduplicates stories, and uses **OpenRouter API** with automatic free-model fallback (`Llama 3.3 70B`, `Qwen 3`, `Mistral`, etc.) to extract the Top 5 market-moving events with **Bullish / Bearish / Neutral** sentiment badges.
* **Flexible Language Switch (`LANGUAGE`)**: Supports `"BILINGUAL"` (English + Traditional Chinese side-by-side), `"EN"` (English Only), and `"ZH"` (Traditional Chinese Only) via a single configuration variable.
* **Zero-Server Cloud Automation**: Runs automatically on **GitHub Actions** cron schedules and sends formatted HTML emails via Gmail SMTP.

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

---

<a id="繁體中文版本"></a>
## 🇹🇼 繁體中文版本

這是一個基於 **Python**、**yfinance**、**Matplotlib**、**OpenRouter AI** 與 **GitHub Actions** 打造的自動化美股與 ETF 情報聚合與視覺化簡報工具。

系統每個交易日自動抓取最新收盤行情、計算均線趨勢（MA5 與 MA20）、繪製表格迷你走勢圖（Sparklines）與近 30 日均線大圖，並透過大語言模型（LLM）精選五大核心財經新聞與多空點評，最終生成排版美觀的響應式 HTML 郵件發送至指定信箱。

### ✨ 核心功能

* **美股行情追蹤與均線多空判斷**：透過 `yfinance` 自動抓取美股大盤指數 ETF（`SPY`、`QQQ`、`VOO`、`VTI`）及科技龍頭股（`NVDA`、`AAPL`、`MSFT`、`TSLA`）最新數據，並結合 **5日均線（MA5）** 與 **20日均線（MA20）** 自動判定「強勢多頭」、「震盪偏多」、「震盪偏弱」與「弱勢空頭」。
* **內嵌迷你折線圖與 30 日趨勢大圖**：使用 `Matplotlib` 在記憶體中即時繪製每檔標的的 30 日迷你走勢圖（Sparklines）以及重點 ETF 的近 30 日均線圖表，並透過 MIME `Content-ID` 技術直接內嵌於郵件正文，無需依賴外部圖床。
* **多模型備援 AI 新聞去噪與多空點評**：自動彙整最新美股新聞並過濾重複資訊，接入 **OpenRouter API** 並內建多組免費模型自動輪詢機制（`Llama 3.3 70B`、`Qwen 3`、`Mistral` 等），精煉出「市場趨勢總結」與「五大重點新聞卡片」，附帶**偏多 / 偏空 / 中性**彩色徽章標籤。
* **一鍵切換語言模式（`LANGUAGE`）**：支援 `"BILINGUAL"`（英繁雙語對照）、`"EN"`（純英文）與 `"ZH"`（純繁體中文）三種輸出模式。
* **零伺服器全自動排程**：利用 **GitHub Actions** 雲端定時自動執行，並透過 Gmail SMTP 穩定寄送 HTML 簡報。

### 🛠️ 技術棧 (Tech Stack)

* **程式語言**：Python 3.11+
* **金融數據與繪圖**：`yfinance`、`matplotlib`
* **AI 分析介面**：`openai` SDK 串接 **OpenRouter API**（支援多模型自動備援）
* **郵件與自動化部署**：`smtplib`（MIME HTML 與內嵌圖片）、**GitHub Actions**、**GitHub Secrets**

### ⚙️ 部署與環境變數設定

1. **Fork 或複製**本專案至你的 GitHub 帳號。
2. 前往專案的 **Settings -> Secrets and variables -> Actions**，新增以下四個機密變數（Repository Secrets）：
   * `OPENROUTER_API_KEY`：從 [OpenRouter](https://openrouter.ai) 申請的 API 金鑰。
   * `SENDER_EMAIL`：負責寄信的 Gmail 信箱帳號。
   * `APP_PASSWORD`：Google 帳號生成的 16 位元[應用程式密碼](https://google.com)。
   * `RECEIVER_EMAIL`：接收每日美股簡報的目標信箱。
3. *（選填）* 可直接在 `daily_news.py` 頂部自訂 `LANGUAGE` 語言模式、`WATCHLIST` 觀察清單或 `CHART_SYMBOLS` 繪圖標的。

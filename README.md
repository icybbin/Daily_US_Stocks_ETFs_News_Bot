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

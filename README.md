# LifePilot AI｜真正 AI 版本

這個版本不是靜態範例頁。網頁按下「讓 AI 幫我規劃」後，會呼叫 Python 後端，後端依序呼叫 Groq API 兩次：

1. Planner：分析任務、固定時段、預估時間、優先順序與衝突。
2. Scheduler：接收原始需求與 Planner 分析，產生建議行程。

## 本機執行（Windows）

1. 安裝 Python 3.10 以上。
2. 在此資料夾開啟終端機：
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. 到 Groq Console 建立 API Key。
4. 在 PowerShell 設定環境變數（只在目前終端機有效）：
   ```powershell
   $env:GROQ_API_KEY="你的 Groq API Key"
   ```
5. 啟動：
   ```bash
   python app.py
   ```
6. 瀏覽器開啟 `http://127.0.0.1:7860`。

## 部署到 Render

1. 將本資料夾所有檔案上傳到 GitHub repository。
2. Render 建立 **New → Web Service**，連接該 repository。
3. Runtime 選 Python。
4. Build Command：
   ```bash
   pip install -r requirements.txt
   ```
5. Start Command：
   ```bash
   gunicorn app:app
   ```
6. 在 Render 的 Environment 新增：
   - `GROQ_API_KEY` = 你的 Groq API Key
   - `GROQ_MODEL` = `openai/gpt-oss-20b`（可依 Groq 帳號可用模型調整）
7. 部署完成後，使用 Render 提供的網址開啟。

## 安全與限制

- **絕對不要**把 Groq API Key 寫進 `index.html`、JavaScript 或 GitHub。
- API Key 只放在本機環境變數或 Render Environment。
- GitHub Pages 只能託管靜態 HTML，不能直接執行本專案的 Python API。若要有 AI 功能，前端與後端必須部署在支援 Python 的主機。
- 本專案只提供規劃建議，不會自動新增 Google Calendar 事件或發送通知。
- AI 對耗時與時間安排的估計可能不準，請自行確認。

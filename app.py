import os
from flask import Flask, request, jsonify, send_from_directory
from groq import Groq

app = Flask(__name__, static_folder=".", static_url_path="")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

SYSTEM_PLANNER = """
你是 LifePilot AI 的生活任務分析師，請使用繁體中文。
使用者活動可能包含課業、運動、工作、社交、健康、理財及生活雜事。
請輸出五部分：
1. 任務拆解：列出使用者提到的所有活動，不得遺漏。
2. 固定時段及期限：只整理使用者明確提供的時間；沒有提供就標註未指定。
3. 預估所需時間：可合理估計，但必須標註「AI 預估」，不可假裝是使用者提供的事實。
4. 優先順序：說明緊急、重要與可彈性調整的任務。
5. 需要確認或可能衝突的事項：資訊不足時清楚列出，不可捏造。
本階段只做分析，不要輸出完整最終時間表。不要增加使用者沒提到的活動。
不要揭露隱藏的內部推理，只提供可理解的規劃摘要。
"""

SYSTEM_SCHEDULER = """
你是 LifePilot AI 的智慧生活行程安排助手，請使用繁體中文。
你會收到使用者原始需求與第一階段 Planner 分析。
請輸出：
## 📅 建議行程
依時間順序列出「時間｜活動｜分類」。未指定時間的活動標示為「建議時段」，不可把 AI 建議說成固定行程。
## ✅ 待辦事項
用核取方塊列出原始需求中的全部活動，不得遺漏。
## 💡 安排原因
簡短說明一至三項安排重點。
## ⚠️ 假設與提醒
區分使用者指定時間與 AI 建議時間。若衝突、時間不足或資訊不完整，明確指出並提出調整建議。
若無法同一天完成所有活動，誠實指出。不可宣稱已建立日曆、發送提醒或新增任務。
不要提供具體醫療診斷或投資建議。
"""

def ask_ai(client, system_prompt, user_prompt):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,
    )
    return (response.choices[0].message.content or "").strip()

@app.get("/")
def home():
    return send_from_directory(".", "index.html")

@app.get("/health")
def health():
    return jsonify({"ok": True, "model": MODEL})

@app.post("/api/plan")
def plan():
    body = request.get_json(silent=True) or {}
    user_request = str(body.get("request", "")).strip()
    if not user_request:
        return jsonify({"error": "請先輸入生活安排需求。"}), 400
    if len(user_request) > 12000:
        return jsonify({"error": "輸入內容太長，請控制在 12,000 字元以內。"}), 400

    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        return jsonify({"error": "伺服器尚未設定 GROQ_API_KEY。請在部署平台的環境變數中設定。"}), 503

    try:
        client = Groq(api_key=api_key)
        # Stage 1: Planner
        planner_prompt = f"【使用者的生活安排需求】\n{user_request}\n\n請依照系統規則分析所有任務、固定時間、預估耗時、優先順序及可能衝突。"
        analysis = ask_ai(client, SYSTEM_PLANNER, planner_prompt)

        # Stage 2: Scheduler receives BOTH the original request and Planner output.
        scheduler_prompt = f"""【使用者原始需求】
{user_request}

【第一階段 Planner 任務分析】
{analysis}

請根據原始需求及 Planner 分析，產生完整、務實且不遺漏活動的生活行程。"""
        schedule = ask_ai(client, SYSTEM_SCHEDULER, scheduler_prompt)
        return jsonify({"planner": analysis, "schedule": schedule, "model": MODEL})
    except Exception as exc:
        app.logger.exception("Groq request failed")
        return jsonify({"error": f"AI 呼叫失敗：{type(exc).__name__}。請檢查 API Key、模型名稱、網路或帳號額度。"}), 502

if __name__ == "__main__":
    port = int(os.getenv("PORT", "7860"))
    app.run(host="0.0.0.0", port=port, debug=False)

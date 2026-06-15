import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
from pypdf import PdfReader

app = Flask(__name__)
CORS(app)

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))


def extract_pdf_text(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    return text[:8000]


@app.route("/", methods=["GET"])
def home():
    return "AI Study Planner API is running."


@app.route("/study-plan", methods=["POST"])
def study_plan():
    data = request.json

    days = data.get("days")
    subjects = data.get("subjects")
    hours = data.get("hours_per_day")
    weak = data.get("weak_subject")
    goal = data.get("goal", "80分以上")

    prompt = f"""
你是一位專業讀書規劃助理。

請根據以下資訊生成詳細讀書計畫：

距離考試天數：{days}
科目：{subjects}
每天可讀書時間：{hours}
弱科：{weak}
學習目標：{goal}

請輸出：
1. 每日讀書安排
2. 科目時間分配
3. 弱科加強建議
4. 考前複習建議

請使用繁體中文。
不要輸出 JSON。
不要輸出程式碼。
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "你是一位專業讀書規劃助理。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    result = response.choices[0].message.content

    return jsonify({
        "result": result
    })


@app.route("/study-plan-with-pdf", methods=["POST"])
def study_plan_with_pdf():
    days = request.form.get("days")
    hours = request.form.get("hours_per_day")
    weak = request.form.get("weak_subject")
    goal = request.form.get("goal", "80分以上")

    if "pdf" not in request.files:
        return jsonify({
            "error": "沒有收到 PDF 檔案，欄位名稱必須是 pdf"
        }), 400

    pdf_file = request.files["pdf"]

    os.makedirs("uploads", exist_ok=True)
    pdf_path = os.path.join("uploads", pdf_file.filename)
    pdf_file.save(pdf_path)

    pdf_text = extract_pdf_text(pdf_path)

    prompt = f"""
你是一位專業的 AI 讀書規劃助理。

以下是學生上傳的教材內容：

{pdf_text}

學生資訊：
距離考試：{days} 天
每天可讀書時間：{hours} 小時
弱科：{weak}
學習目標：{goal}

請你先分析教材內容，再根據學生情況安排讀書計畫。

請依照以下步驟完成：

一、教材內容分析
請根據 PDF 內容整理：
1. 主要章節或主題
2. 每個主題的學習重點
3. 哪些內容偏觀念理解
4. 哪些內容偏公式記憶
5. 哪些內容偏計算或題目練習
6. 哪些內容可能較難，需要安排更多時間

二、讀書時間分配原則
請依照以下規則分配時間：
1. 弱科要安排更多讀書時間
2. 較難章節要安排更多時間
3. 公式多的章節要安排記憶與複習時間
4. 計算題多的章節要安排練習題時間
5. 考前最後一天要以總複習與錯題整理為主
6. 每讀 90 到 120 分鐘，安排 10 到 30 分鐘休息
7. 不要把每天行程排得過度密集

三、根據學習目標調整計畫
如果目標是「及格」：
- 以基本觀念、重要公式、常考題型為主
- 不安排太多進階題

如果目標是「80分以上」：
- 觀念理解與題目練習並重
- 安排中等難度題目與錯題檢討

如果目標是「拼高分」：
- 增加進階題、綜合題、模擬考
- 安排更多弱科加強與總複習

四、最後輸出讀書計畫
請輸出：
1. 教材重點分析
2. 每日讀書安排
3. 每個時段的科目與主題
4. 每個時段的學習方式
5. 弱科加強建議
6. 考前總複習建議

輸出格式規則：
- 使用繁體中文
- 不要輸出 JSON
- 不要輸出程式碼
- 不要使用表格
- 每一天用「📚 第一天」、「📚 第二天」作為標題
- 每個時段請標示時間、科目、主題、學習方式
- 回答要像真正的個人化讀書計畫，不要只是單純列出章節
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "你是一位專業讀書規劃助理。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    result = response.choices[0].message.content

    return jsonify({
        "result": result
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
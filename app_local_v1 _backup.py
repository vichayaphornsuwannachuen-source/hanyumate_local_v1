import streamlit as st
import json
import requests
import random

# ========================= PAGE CONFIG =========================
st.set_page_config(
    page_title="HanyuMate — HSK Vocabulary & Quiz",
    page_icon="📘",
    layout="centered"
)

# ========================= GLOBAL STYLE =========================
st.markdown(
    """
    <style>
    /* ขยับขนาดเนื้อหาตรงกลางให้อ่านง่าย */
    .block-container {
        max-width: 900px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* การ์ดคำถามหลัก */
    .question-card {
        background: #11131a;
        border-radius: 18px;
        padding: 24px 24px 18px 24px;
        border: 1px solid #2c2f3a;
        box-shadow: 0 18px 45px rgba(0, 0, 0, 0.45);
    }

    .question-title {
        font-size: 1.6rem;
        font-weight: 800;
        margin-bottom: 0.25rem;
    }

    .question-sub {
        font-size: 0.92rem;
        color: #babfc7;
        margin-bottom: 0.75rem;
    }

    /* badge คะแนนด้านบนขวา */
    .score-badge {
        background: #111827;
        padding: 6px 14px;
        border-radius: 999px;
        font-size: 0.85rem;
        color: #e5e7eb;
        border: 1px solid #374151;
        display: inline-block;
    }

    /* ปรับปุ่มของ st.button ให้ดูนิ่มขึ้น */
    .stButton > button {
        border-radius: 12px !important;
        padding: 0.4rem 1.6rem !important;
        font-weight: 600 !important;
        border: 1px solid #4b5563 !important;
    }

    /* ปุ่มหลัก (ตรวจคำตอบ / ถัดไป ฯลฯ) ใช้สีเด่นกว่า */
    div[data-testid="column"] .stButton > button:first-child {
        background: #2563eb !important;
        border-color: #1d4ed8 !important;
        color: white !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ========================= UI LANGUAGE TOGGLE =========================
ui_en = st.toggle("สลับ UI เป็นภาษาอังกฤษ", value=False)
TXT = {
    "quiz_mode_th": "แบบทดสอบคำศัพท์",
    "quiz_mode_en": "Vocabulary Quiz",
    "next_th": "ถัดไป ➡️",
    "next_en": "Next ➡️",
    "prev_th": "⬅️ ย้อนกลับ",
    "prev_en": "⬅️ Previous",
    "check_th": "ตรวจคำตอบ ✅",
    "check_en": "Check Answer ✅",
    "score_th": "คะแนนรวม",
    "score_en": "Total Score",
    "subtitle_th": "🧠 ฝึกจำคำศัพท์ HSK พร้อมแบบทดสอบและ AI อธิบายคำตอบ",
    "subtitle_en": "🧠 Practice HSK vocabulary with quizzes and AI explanations."
}

# ========================= LOAD VOCAB =========================
@st.cache_data
def load_vocab(level):
    with open(f"data/hsk{level}.json", "r", encoding="utf-8") as f:
        return json.load(f)

# ========================= OLLAMA EXPLAIN FUNCTION =========================
def explain_with_ollama(question):
    try:
        response = requests.post(
            "http://127.0.0.1:11434/api/chat",
            json={
                "model": "phi3",
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are a Chinese tutor who explains meanings in both "
                            "Thai and English. Give short grammar explanations and "
                            "1-2 example sentences."
                        ),
                    },
                    {"role": "user", "content": question},
                ],
                "stream": False,
            },
            timeout=60,
        )
        data = response.json()
        return data["message"]["content"]
    except Exception as e:
        return f"⚠️ ไม่สามารถเรียก Ollama API ได้: {e}"

# ========================= APP STATE INIT =========================
level = st.selectbox("เลือกระดับ / Level", ["1", "2", "3"])
vocab = load_vocab(level)

# รีเซ็ต state ถ้าเปลี่ยนระดับ
if "current_level" not in st.session_state:
    st.session_state.current_level = level

if st.session_state.current_level != level:
    st.session_state.current_level = level
    st.session_state.index = 0
    st.session_state.score = 0
    st.session_state.answers = [None] * len(vocab)
    st.session_state.show_explanation = False

# SESSION STATES
if "index" not in st.session_state:
    st.session_state.index = 0
if "score" not in st.session_state:
    st.session_state.score = 0
if "answers" not in st.session_state:
    st.session_state.answers = [None] * len(vocab)
if "show_explanation" not in st.session_state:
    st.session_state.show_explanation = False

# ========================= HEADER (TITLE + SCORE BADGE) =========================
col_left, col_right = st.columns([3, 1])

with col_left:
    if ui_en:
        st.markdown("## HanyuMate — HSK1–3 Vocab & Quiz")
        st.caption(TXT["subtitle_en"])
    else:
        st.markdown("## HanyuMate — HSK1–3 Vocab & Quiz")
        st.caption(TXT["subtitle_th"])

with col_right:
    st.markdown(
        f"""
        <div style="text-align:right;" class="score-badge">
            {TXT['score_en'] if ui_en else TXT['score_th']} :
            <strong>{st.session_state.score}</strong> / {len(vocab)}
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

# ========================= CURRENT WORD =========================
word = vocab[st.session_state.index]

with st.container():
    # เปิดการ์ดคำถาม
    st.markdown('<div class="question-card">', unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="question-title">
            {st.session_state.index + 1}. {word['hanzi']} ({word['pinyin']})
        </div>
        <div class="question-sub">
            เลือกคำแปลที่ถูกต้อง / Choose the correct meaning:
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ========================= QUIZ SECTION =========================
    choices = word["choices"]
    correct_answer = word["answer"]

    selected = st.radio(
        "",
        choices,
        key=f"q_{st.session_state.index}",
    )
    st.session_state.answers[st.session_state.index] = selected

    # ========================= CHECK ANSWER BUTTON =========================
    if st.button(TXT["check_en"] if ui_en else TXT["check_th"]):
        if selected == correct_answer:
            st.success(
                f"✅ ถูกต้อง! {word['hanzi']} ({word['pinyin']}) = {correct_answer}"
            )
            st.session_state.score += 1
        else:
            st.error(f"❌ ผิดจ้า คำตอบที่ถูกคือ: {correct_answer}")

        with st.spinner("กำลังอธิบายคำตอบด้วย AI ..."):
            explanation = explain_with_ollama(
                f"อธิบายคำว่า {word['hanzi']} ({word['pinyin']}) หมายถึงอะไร "
                f"ใช้อย่างไรในภาษาจีน พร้อมตัวอย่างประโยค"
            )
        st.info(explanation)
        st.session_state.show_explanation = True

    st.markdown("</div>", unsafe_allow_html=True)  # ปิด question-card

# ========================= NAVIGATION =========================
col1, col2 = st.columns(2)
with col1:
    if st.button(TXT["prev_en"] if ui_en else TXT["prev_th"]) and st.session_state.index > 0:
        st.session_state.index -= 1
        st.session_state.show_explanation = False

with col2:
    if st.button(TXT["next_en"] if ui_en else TXT["next_th"]) and st.session_state.index < len(vocab) - 1:
        st.session_state.index += 1
        st.session_state.show_explanation = False

# ========================= SCORE FOOTER =========================
st.divider()
st.write(
    f"📊 {TXT['score_en'] if ui_en else TXT['score_th']}: "
    f"{st.session_state.score}/{len(vocab)}"
)
st.caption("💡 เฉลยพร้อมคำอธิบายโดย Ollama (phi3) | AI Grammar Support Enabled")

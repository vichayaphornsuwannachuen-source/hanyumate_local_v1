import os
import json
import random
from pathlib import Path
from datetime import datetime
import csv

import pandas as pd
import streamlit as st


# --------------------- การตั้งค่าภาษา UI รวม --------------------- #
if "ui_lang" not in st.session_state:
    st.session_state["ui_lang"] = "th"

toggle_th = st.sidebar.toggle(
    "Switch UI to Thai",
    value=(st.session_state["ui_lang"] == "th"),
)
st.session_state["ui_lang"] = "th" if toggle_th else "en"


def t(th: str, en: str) -> str:
    return th if st.session_state["ui_lang"] == "th" else en


# --------------------- โหลดคำศัพท์จากไฟล์ JSON --------------------- #
@st.cache_data
def load_vocab(level: int) -> pd.DataFrame:
    file_path = f"data/hsk{level}_words.json"
    if not os.path.exists(file_path):
        raise FileNotFoundError(
            t(
                f"ไม่พบไฟล์คำศัพท์: {file_path}",
                f"Vocabulary file not found: {file_path}",
            )
        )

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    df = pd.DataFrame(data)

    required_cols = ["hanzi", "pinyin", "th", "en"]
    for col in required_cols:
        if col not in df.columns:
            raise KeyError(f"Missing column in JSON: {col}")

    df = df[required_cols].reset_index(drop=True)
    return df


# --------------------- ฟังก์ชันบันทึกคะแนนลงไฟล์ --------------------- #
def save_score(hsk_level: int, quiz_type: str, num_questions: int, correct: int):
    scores_path = Path("scores") / "scores_local.csv"
    scores_path.parent.mkdir(exist_ok=True)

    accuracy = round((correct / num_questions) * 100, 2) if num_questions else 0

    row = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "hsk_level": f"HSK{hsk_level}",
        "quiz_type": "multiple_choice" if quiz_type == "mc" else "type_answer",
        "num_questions": num_questions,
        "correct": correct,
        "accuracy": accuracy,
    }

    file_exists = scores_path.is_file()
    with scores_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


# --------------------- ฟังก์ชันแสดงแฟลชการ์ด --------------------- #
def render_word_card(row: pd.Series, idx: int, total: int):
    st.header(row["hanzi"])
    st.write(f"Pinyin: **{row['pinyin']}**")
    st.write(t("ความหมายภาษาไทย:", "Thai meaning:") + f" **{row['th']}**")
    st.write(f"English meaning: **{row['en']}**")
    st.caption(t(f"คำที่ {idx + 1} จาก {total}", f"Word {idx + 1} of {total}"))


# --------------------- Quiz State helpers --------------------- #
def init_quiz(df: pd.DataFrame, num_questions: int, quiz_type: str, level: int):
    """
    สร้างชุดคำถามใหม่แล้วเก็บไว้ใน st.session_state["quiz"]
    quiz_type: "mc" หรือ "type"
    """
    n_words = len(df)
    n_q = min(num_questions, n_words)

    indices = random.sample(range(n_words), k=n_q)

    questions = []
    for idx in indices:
        row = df.iloc[idx]
        if quiz_type == "mc":
            correct = row["en"]  # ช้อยส์เป็น EN
            other_df = df[df.index != idx]
            if len(other_df) >= 3:
                wrong_options = (
                    other_df["en"]
                    .sample(3, replace=False)
                    .tolist()
                )
            else:
                wrong_options = other_df["en"].tolist()

            options = wrong_options + [correct]
            random.shuffle(options)

            questions.append(
                {
                    "word_idx": idx,
                    "options": options,
                    "correct": correct,
                }
            )
        else:
            # โหมดพิมพ์คำตอบ ใช้ทั้งไทยและอังกฤษตอนตรวจ
            questions.append(
                {
                    "word_idx": idx,
                    "correct": row["en"],  # เก็บ EN ไว้ เผื่อใช้
                }
            )

    st.session_state["quiz"] = {
        "level": level,           # เก็บ level ปัจจุบัน
        "type": quiz_type,
        "questions": questions,
        "current": 0,
        "answers": [None] * n_q,
        "submitted": False,
        "result": None,
    }


def get_quiz_state():
    return st.session_state.get("quiz", None)


# --------------------- หน้า UI หลัก --------------------- #

st.title(t("📚 HSK Vocabulary Trainer", "📚 HSK Vocabulary Trainer"))

# เลือกระดับ HSK
level = st.selectbox(
    t("เลือกระดับ HSK:", "Select HSK level:"),
    options=[1, 2, 3],
    format_func=lambda x: f"HSK{x}",
)

df = load_vocab(level)
n_words = len(df)
st.caption(
    t(
        f"จำนวนคำศัพท์ในระดับนี้: {n_words} คำ",
        f"Number of words in this level: {n_words}",
    )
)

# ถ้าเคยมี quiz อยู่ แล้ว level เปลี่ยน ให้ลบ quiz เดิมทิ้งก่อน
quiz = get_quiz_state()
if quiz and quiz.get("level") != level:
    del st.session_state["quiz"]
    quiz = None

# เลือกโหมดหลัก
main_mode = st.radio(
    t("โหมดการใช้งาน", "Mode"),
    options=["learn", "quiz"],
    format_func=lambda x: t(
        "เรียนคำศัพท์" if x == "learn" else "โหมดแบบทดสอบ",
        "Learn vocabulary" if x == "learn" else "Quiz mode",
    ),
    horizontal=True,
)

# --------------------- โหมด: Learn vocabulary --------------------- #
if main_mode == "learn":
    # สร้างแท็บ 2 แบบ: ตาราง + คำเดียว
    tab_table, tab_single = st.tabs(
        [
            t("มุมมองตาราง", "Table View"),
            t("มุมมองคำเดียว", "Single Word View"),
        ]
    )

    with tab_table:
        st.subheader(t("ตารางคำศัพท์", "Vocabulary table"))

        # ช่องค้นหา
        query = st.text_input(
            t("ค้นหาคำศัพท์ (ค้นได้ทั้งจีน พินอิน ไทย อังกฤษ)", "Search (Hanzi / Pinyin / Thai / English)"),
            "",
        ).strip()

        filtered = df
        if query:
            q_lower = query.lower()
            mask = (
                df["hanzi"].astype(str).str.contains(q_lower, case=False, na=False)
                | df["pinyin"].astype(str).str.contains(q_lower, case=False, na=False)
                | df["th"].astype(str).str.contains(q_lower, case=False, na=False)
                | df["en"].astype(str).str.contains(q_lower, case=False, na=False)
            )
            filtered = df[mask].reset_index(drop=True)

        # เปลี่ยนชื่อคอลัมน์ให้ดูสวย
        show_df = filtered.rename(
            columns={
                "hanzi": "hanzi",
                "pinyin": "pinyin",
                "th": t("thai", "th"),
                "en": t("english", "en"),
            }
        )

        st.dataframe(
            show_df,
            use_container_width=True,
            hide_index=True,
        )

    with tab_single:
        st.subheader(t("ดูคำทีละคำ", "Single word view"))

        if "learn_index" not in st.session_state:
            st.session_state["learn_index"] = 0

        idx = st.session_state["learn_index"]
        render_word_card(df.iloc[idx], idx, n_words)

        col_prev, col_next = st.columns(2)
        with col_prev:
            if st.button(t("⬅ ก่อนหน้า", "⬅ Previous"), use_container_width=True):
                st.session_state["learn_index"] = (idx - 1) % n_words
                st.rerun()
        with col_next:
            if st.button(t("ถัดไป ➡", "Next ➡"), use_container_width=True):
                st.session_state["learn_index"] = (idx + 1) % n_words
                st.rerun()

# --------------------- โหมด: Quiz --------------------- #
else:
    st.subheader(t("📝 โหมดแบบทดสอบ", "📝 Quiz mode"))

    # เลือกประเภท Quiz
    quiz_type = st.radio(
        t("เลือกประเภทแบบทดสอบ:", "Choose quiz type:"),
        options=["mc", "type"],
        format_func=lambda x: t(
            "เลือกตอบ (Multiple choice)" if x == "mc" else "พิมพ์คำตอบ",
            "Multiple choice" if x == "mc" else "Type the answer",
        ),
        horizontal=True,
    )

    # จำนวนคำถามในชุด (ไม่เกินจำนวนคำศัพท์จริง)
    max_q = min(30, n_words)
    num_questions = st.slider(
        t("จำนวนข้อในชุดนี้", "Number of questions in this set"),
        min_value=5,
        max_value=max_q,
        value=min(10, max_q),
    )

    # ปุ่มเริ่มชุดใหม่
    if st.button(t("เริ่มชุดใหม่ 🔁", "Start new set 🔁")) or get_quiz_state() is None:
        init_quiz(df, num_questions, quiz_type, level)

    quiz = get_quiz_state()

    # ถ้าประเภทเปลี่ยน แต่ยังไม่กดเริ่มชุดใหม่ ให้ sync กัน
    if quiz and quiz["type"] != quiz_type:
        init_quiz(df, num_questions, quiz_type, level)
        quiz = get_quiz_state()

    if not quiz:
        st.info(t("กดปุ่ม 'เริ่มชุดใหม่' เพื่อเริ่มทำแบบทดสอบ", "Press 'Start new set' to begin."))
    else:
        q_list = quiz["questions"]
        cur = quiz["current"]
        total_q = len(q_list)

        # ป้องกัน index หลุดขอบ
        if cur < 0:
            cur = 0
        if cur >= total_q:
            cur = total_q - 1
        quiz["current"] = cur

        q = q_list[cur]

        # ป้องกัน word_idx หลุดขอบจาก df
        if q["word_idx"] >= len(df):
            st.warning("มีข้อสอบบางข้ออ้างอิงคำศัพท์เกินจากชุดปัจจุบัน ระบบจะสร้างชุดใหม่ให้อัตโนมัติค่ะ")
            init_quiz(df, num_questions, quiz_type, level)
            quiz = get_quiz_state()
            q_list = quiz["questions"]
            cur = quiz["current"]
            total_q = len(q_list)
            q = q_list[cur]

        row = df.iloc[q["word_idx"]]

        st.markdown(
            t(
                f"**ข้อที่ {cur + 1} / {total_q}**",
                f"**Question {cur + 1} / {total_q}**",
            )
        )

        st.header(row["hanzi"])
        st.write(f"Pinyin: **{row['pinyin']}**")

        # ---------- แสดงคำถามตามประเภท ---------- #
        if quiz_type == "mc":
            st.write(
                t(
                    "เลือกความหมายภาษาอังกฤษที่ถูกต้อง:",
                    "Choose the correct English meaning:",
                )
            )
            options = q["options"]
            prev_answer = quiz["answers"][cur]

            radio_key = f"mc_q_{cur}"

            if prev_answer is not None and prev_answer in options:
                choice = st.radio(
                    t("คำตอบของคุณ:", "Your answer:"),
                    options=options,
                    index=options.index(prev_answer),
                    key=radio_key,
                )
            else:
                choice = st.radio(
                    t("คำตอบของคุณ:", "Your answer:"),
                    options=options,
                    index=None,
                    key=radio_key,
                )

            quiz["answers"][cur] = choice

        else:  # type answer
            st.write(
                t(
                    "พิมพ์ความหมายของคำนี้ (ตอบเป็นไทยหรืออังกฤษก็ได้):",
                    "Type the meaning of this word (Thai or English):",
                )
            )
            prev_answer = quiz["answers"][cur] or ""
            text = st.text_input(
                t("คำตอบของคุณ:", "Your answer:"),
                value=prev_answer,
                key=f"type_q_{cur}",   # แยก state ตามข้อ
            )
            quiz["answers"][cur] = text.strip()

        # ---------- ปุ่มเลื่อนข้อ ---------- #
        col_prev, col_next = st.columns(2)
        with col_prev:
            if st.button(t("⬅ ข้อก่อนหน้า", "⬅ Previous question"), use_container_width=True):
                if cur > 0:
                    quiz["current"] = cur - 1
                    st.rerun()
        with col_next:
            if st.button(t("ข้อถัดไป ➡", "Next question ➡"), use_container_width=True):
                if cur < total_q - 1:
                    quiz["current"] = cur + 1
                    st.rerun()

        st.divider()

        # ---------- ปุ่มส่งชุดนี้ ---------- #
        if not quiz["submitted"]:
            if st.button(
                t("ส่งชุดนี้ ✅", "Submit this set ✅"),
                use_container_width=True,
            ):
                correct_count = 0
                details = []

                for i, qq in enumerate(q_list):
                    if qq["word_idx"] >= len(df):
                        continue  # กันหลุดขอบ

                    row_i = df.iloc[qq["word_idx"]]
                    user_ans = quiz["answers"][i]

                    # ค่า correct ทั้งสองภาษา
                    correct_en = row_i["en"]
                    correct_th = row_i["th"]

                    if quiz_type == "mc":
                        # ช้อยส์เป็น EN
                        is_correct = user_ans == correct_en
                    else:
                        # เทียบแบบหลวมๆ ไทยหรืออังกฤษก็ถือว่าถูก
                        user_norm = (user_ans or "").strip().lower()
                        is_correct = (
                            user_norm == correct_en.strip().lower()
                            or user_norm == correct_th.strip().lower()
                        )

                    if is_correct:
                        correct_count += 1

                    details.append(
                        {
                            "hanzi": row_i["hanzi"],
                            "pinyin": row_i["pinyin"],
                            "correct_en": correct_en,
                            "correct_th": correct_th,
                            "user": user_ans,
                            "is_correct": is_correct,
                        }
                    )

                # บันทึกคะแนน
                save_score(
                    hsk_level=level,
                    quiz_type=quiz_type,
                    num_questions=total_q,
                    correct=correct_count,
                )

                quiz["submitted"] = True
                quiz["result"] = {
                    "score": correct_count,
                    "total": total_q,
                    "details": details,
                }
                st.rerun()

        # ---------- แสดงผลหลังส่ง ---------- #
        if quiz["submitted"] and quiz["result"] is not None:
            score = quiz["result"]["score"]
            total = quiz["result"]["total"]

            st.success(
                t(
                    f"คุณได้ {score} / {total} คะแนน",
                    f"Your score: {score} / {total}",
                )
            )

            st.markdown(
                t("### เฉลยพร้อมคำอธิบาย", "### Answers and explanations")
            )

            for item in quiz["result"]["details"]:
                with st.expander(
                    f"{item['hanzi']} ({item['pinyin']})  –  { '✅' if item['is_correct'] else '❌' }"
                ):
                    st.write(f"**Correct (EN):** {item['correct_en']}")
                    st.write(f"**Correct (TH):** {item['correct_th']}")
                    st.write(f"**Your answer:** {item['user']}")

            if st.button(
                t("เริ่มชุดใหม่อีกครั้ง 🔁", "Start another set 🔁"),
                use_container_width=True,
            ):
                init_quiz(df, num_questions, quiz_type, level)
                st.rerun()

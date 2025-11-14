import streamlit as st
import requests
import json

# ---------- ตั้งค่า Ollama ----------
MODEL_NAME = "phi3:latest"  # หรือชื่อโมเดลที่ใช้จริง
OLLAMA_URL = "http://localhost:11434/api/chat"


def load_core_prompt():
    try:
        with open("core_prompt.txt", "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return "You are a friendly Chinese tutor who explains Chinese vocabulary and grammar in Thai."


CORE_PROMPT = load_core_prompt()


# ----------------- ภาษารวมทั้งแอป -----------------
if "ui_lang" not in st.session_state:
    st.session_state["ui_lang"] = "th"

with st.sidebar:
    lang_is_th = st.toggle(
        "Switch UI to Thai",
        key="ui_lang_toggle",
        value=(st.session_state["ui_lang"] == "th"),
    )
st.session_state["ui_lang"] = "th" if lang_is_th else "en"
# ---------------------------------------------------


def call_ollama(user_input: str) -> dict | str:
    """เรียก Ollama แล้วพยายาม parse เป็น JSON dict"""
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": CORE_PROMPT},
            {"role": "user", "content": user_input},
        ],
        "stream": False,
    }

    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=180)
        resp.raise_for_status()
        data = resp.json()

        # ปกติ /chat จะส่ง {"message": {"role": "...", "content": "..."}, ...}
        content = data.get("message", {}).get("content", "")
        # พยายาม parse เป็น JSON
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # ถ้าไม่ใช่ JSON ก็ส่ง string กลับ
            return content

    except requests.exceptions.ConnectionError:
        return "❌ ต่อกับ Ollama ไม่ได้\n\nเช็คให้แน่ใจว่าได้เปิด Ollama แล้ว และรันบนเครื่องเดียวกัน (localhost:11434)"
    except Exception as e:
        return f"❌ Error: {e}"


# ----------------- หน้า UI หลัก -----------------
def main():
    st.title("🤖 AI Chinese Tutor")

    if st.session_state["ui_lang"] == "th":
        st.write(
            "ถามอะไรก็ได้เกี่ยวกับภาษาจีน เช่น คำศัพท์ ไวยากรณ์ ตัวอย่างประโยค หรือให้ช่วยสร้างควิซ"
        )
        prompt_label = "พิมพ์คำถามที่นี่:"
        ask_button = "ส่งคำถามไปถาม AI 🚀"
        answer_title = "คำตอบจาก AI:"
    else:
        st.write(
            "Ask anything about Chinese: vocabulary, grammar, example sentences, or quiz suggestions."
        )
        prompt_label = "Type your question here:"
        ask_button = "Ask AI 🚀"
        answer_title = "Answer from AI:"

    user_input = st.text_area(prompt_label, height=150)

    if st.button(ask_button, use_container_width=True):
        if not user_input.strip():
            st.warning("กรุณาพิมพ์คำถามก่อนนะคะ")
            return

        with st.spinner("AI กำลังคิดคำตอบให้..."):
            result = call_ollama(user_input)

        st.subheader(answer_title)

        # ----- ถ้าเป็น string แสดงตรง ๆ -----
        if isinstance(result, str):
            st.markdown(result)
            return

        # ----- ถ้าเป็น dict (JSON) -----
        data = result

        hanzi = data.get("hanzi")
        pinyin = data.get("pinyin")
        tone = data.get("tone")
        thai_meaning = data.get("thai_meaning")
        eng_meaning = data.get("english_meaning")
        tone_tip = data.get("tone_tip")
        examples = data.get("usage_examples", [])

        # คำศัพท์หลัก
        if hanzi:
            st.markdown("### 🧠 คำศัพท์หลัก:")
            st.markdown(f"# {hanzi}")
            if pinyin:
                st.write(f"**Pinyin:** {pinyin}")
            if tone:
                st.write(f"**โทนเสียง:** {tone}")
            if thai_meaning:
                st.write(f"**แปลไทย:** {thai_meaning}")
            if eng_meaning:
                st.write(f"**English meaning:** {eng_meaning}")

        # ทิปเรื่องโทนเสียง
        if tone_tip:
            st.markdown("### 💡 เกร็ดโทนเสียง:")
            st.info(tone_tip)

        # ตัวอย่างประโยค (แทนที่ควิซเล็ก ๆ)
        st.markdown("### 📖 ตัวอย่างประโยค")

        if examples:
            for ex in examples:
                zh = ex.get("chinese", "")
                py = ex.get("pinyin", "")
                th = ex.get("thai", "")
                st.markdown(
                    f"- **จีน:** {zh}  \n"
                    f"  *Pinyin:* {py}  \n"
                    f"  *แปลไทย:* {th}"
                )
        else:
            st.write("โมเดลยังไม่ได้ส่งตัวอย่างประโยคกลับมา")

        # ดู JSON ดิบจากโมเดล
        with st.expander("ดู JSON เต็มจากโมเดล"):
            st.json(data)


if __name__ == "__main__":
    main()

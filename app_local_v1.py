import streamlit as st

# ----------------- ตั้งค่า global UI language -----------------
if "ui_lang" not in st.session_state:
    st.session_state["ui_lang"] = "th"

with st.sidebar:
    lang_is_th = st.toggle(
        "Switch UI to Thai",
        key="ui_lang_toggle",
        value=(st.session_state["ui_lang"] == "th"),
    )
st.session_state["ui_lang"] = "th" if lang_is_th else "en"
# ---------------------------------------------------------------

if st.session_state["ui_lang"] == "th":
    st.title("🏠 หน้าแรก (Home)")
    st.markdown(
        """
        ยินดีต้อนรับสู่โปรเจกต์ **HSK Vocabulary Trainer + AI Chinese Tutor** 🎉  
        
        ใช้เมนูด้านซ้ายเพื่อไปยัง  
        - หน้า **HSK Trainer** สำหรับฝึกคำศัพท์  
        - หน้า **AI Tutor** สำหรับถาม–ตอบและดูตัวอย่างประโยคจาก AI  
        """
    )
else:
    st.title("🏠 Home")
    st.markdown(
        """
        Welcome to **HSK Vocabulary Trainer + AI Chinese Tutor** 🎉  

        Use the left sidebar to navigate to  
        - **HSK Trainer** for vocabulary practice  
        - **AI Tutor** for AI-powered explanations and examples  
        """
    )

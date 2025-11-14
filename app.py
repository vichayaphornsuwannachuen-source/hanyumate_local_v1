import streamlit as st

st.set_page_config(
    page_title="HanyuMate Local v1",
    page_icon="🎓",
    layout="wide"
)

# Sidebar
st.sidebar.toggle("Switch UI to English")

st.sidebar.markdown("### Go to")
page = st.sidebar.radio(
    "",
    ["Home", "Lessons", "Quizzes", "Scores", "Settings"]
)

# Redirect pages
if page == "Home":
    st.switch_page("pages/1_Home.py")
elif page == "Lessons":
    st.switch_page("pages/2_Lessons.py")
elif page == "Quizzes":
    st.switch_page("pages/3_Quizzes.py")
elif page == "Scores":
    st.switch_page("pages/4_Scores.py")
elif page == "Settings":
    st.switch_page("pages/5_Settings.py")

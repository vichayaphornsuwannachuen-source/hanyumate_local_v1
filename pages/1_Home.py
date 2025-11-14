import streamlit as st

st.markdown("## 🎓 HanyuMate Local v1 — Chinese Vocab + Pinyin + Quiz (HSK1–3)")

st.success(
    "Offline & free — learn vocab, take quizzes, save scores to CSV."
)

st.markdown("""
- `data/hsk1.json`, `data/hsk2.json`, `data/hsk3.json`
- Tone-marked pinyin supported (e.g., **Nǐ hǎo**)
- Score history saved in `scores/scores_local.csv`
""")

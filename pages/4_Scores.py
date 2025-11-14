import streamlit as st
import pandas as pd
from pathlib import Path

def load_scores():
    path = Path("scores") / "scores_local.csv"
    if not path.is_file():
        return None
    return pd.read_csv(path)

def main():
    st.title("📊 Score History")

    df = load_scores()
    if df is None or df.empty:
        st.info("ยังไม่มีคะแนนถูกบันทึกเลยค่ะ ลองไปทำควิซก่อนนะ 📝")
        return

    st.subheader("All quiz results")
    st.dataframe(df, use_container_width=True)

    if "accuracy" in df.columns:
        st.subheader("Accuracy over time")
        st.line_chart(df["accuracy"])

if __name__ == "__main__":
    main()

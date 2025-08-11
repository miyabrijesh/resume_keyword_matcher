
import streamlit as st
import re
from collections import Counter
import pandas as pd

st.set_page_config(page_title="Resume Keyword Matcher", page_icon="🧩", layout="wide")
st.title("Resume Keyword Matcher")

st.markdown("Paste your resume text and a job description. We'll highlight keyword matches, gaps, and suggest additions.")

def normalize(text: str):
    text = text.lower()
    text = re.sub(r"[^a-z0-9+/#&\-\s]", " ", text)
    tokens = [t for t in text.split() if t]
    return tokens

STOPWORDS = set(\"\"\"a an the and or but if while is are was were be being been of for on in to from with by as at into over under above below this that these those i me my we our you your he she it they them his her its their than then so such via per etc etc.\"\"\".split())

def extract_keywords(text: str, min_len=2):
    toks = normalize(text)
    toks = [t for t in toks if len(t) >= min_len and t not in STOPWORDS]
    return toks

# Inputs
c1, c2 = st.columns(2)
with c1:
    resume_src = st.text_area("Resume Text", height=260, placeholder="Paste your resume text here (skills, projects, experience)...")
with c2:
    jd_src = st.text_area("Job Description", height=260, placeholder="Paste the JD here...")

kw_hint = st.text_input("Optional: Important keywords (comma-separated)", placeholder="e.g., react, docker, numpy, kubernetes")

if st.button("Analyze"):
    if not resume_src.strip() or not jd_src.strip():
        st.error("Please paste both resume text and job description.")
    else:
        resume_kw = extract_keywords(resume_src)
        jd_kw = extract_keywords(jd_src)

        # Consider comma-separated hint keywords as must-check
        hint_kw = [k.strip().lower() for k in kw_hint.split(",") if k.strip()] if kw_hint else []

        resume_set = set(resume_kw)
        jd_counts = Counter(jd_kw)

        matched = sorted({k for k in jd_counts if k in resume_set or k in hint_kw})
        missing = sorted({k for k in jd_counts if k not in resume_set and k not in hint_kw})

        match_pct = 0.0 if not jd_counts else round(100 * (len(matched) / (len(matched) + len(missing))), 1)

        c3, c4, c5 = st.columns(3)
        c3.metric("JD Keywords", len(jd_counts))
        c4.metric("Matched", len(matched))
        c5.metric("Match %", f"{match_pct}%")

        st.subheader("Matched Keywords")
        st.write(", ".join(matched) if matched else "None")

        st.subheader("Missing / Underrepresented Keywords")
        st.write(", ".join(missing) if missing else "None")

        # Suggestions
        st.subheader("Suggested Resume Bullet Starters")
        suggestions = []
        for k in missing[:10]:
            suggestions.append(f"• Implemented {k} in a project to achieve measurable improvement in performance or reliability.")
        if not suggestions:
            suggestions = ["• Aligned resume to JD keywords; consider quantifying impact (%, ms, ₹/$, users)."]
        st.write("\n".join(suggestions))

        # Table
        rows = []
        for k, cnt in jd_counts.items():
            rows.append({"keyword": k, "in_jd_count": cnt, "in_resume": (k in resume_set)})
        df = pd.DataFrame(sorted(rows, key=lambda x: (-x["in_resume"], -x["in_jd_count"], x["keyword"])))
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.download_button("⬇️ Download missing_keywords.txt", "\n".join(missing).encode("utf-8"), file_name="missing_keywords.txt")

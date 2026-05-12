import streamlit as st
import pdfplumber
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date
import re  # 1. Added Regular Expressions for precision matching
from skills_db import TECH_SKILLS

# --- 1. SETUP & THEME ---
st.set_page_config(page_title="HireStream AI", page_icon="🛡️", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #f0f2f6; }
    [data-testid="stMetricValue"] { color: #1f77b4 !important; font-weight: bold; font-size: 40px !important; }
    [data-testid="stMetricLabel"] { color: #333333 !important; font-size: 20px !important; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 8px; border: 1px solid #e0e0e0; }
    .stTable { font-size: 20px !important; }
    .status-box { padding: 15px; border-radius: 12px; text-align: center; font-weight: bold; font-size: 24px; margin-bottom: 20px; }
    .footer { position: fixed; bottom: 0; left: 0; width: 100%; text-align: center; color: #666; font-size: 12px; padding: 10px; }
    [data-testid="stSidebarNav"] { padding-top: 20px; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. LOGIC ---
def extract_text(file):
    with pdfplumber.open(file) as pdf:
        return " ".join([page.extract_text() for page in pdf.pages if page.extract_text()])

def get_skills(text):
    text = text.lower()
    found_skills = set()
    
    for skill in TECH_SKILLS:
        skill_clean = skill.lower()
        # \b ensures we match only whole words (Go != Google)
        # re.escape handles special characters like C++ or .NET
        pattern = rf"\b{re.escape(skill_clean)}\b"
        
        if re.search(pattern, text):
            found_skills.add(skill)
            
    return found_skills

# --- 3. UI ---
try:
    st.sidebar.image("logo.png", width=80)
except:
    st.sidebar.warning("Logo file not found.")

st.sidebar.markdown("<h2 style='color: #1f77b4; margin-top: -20px;'>HireStream AI</h2>", unsafe_allow_html=True)
st.sidebar.markdown("<p style='font-size: 14px;'>Smart Talent Matcher</p>", unsafe_allow_html=True)
st.sidebar.divider()

st.sidebar.header("Control Panel")
threshold = st.sidebar.select_slider("Required Pass Score (%)", options=[0, 20, 40, 50, 60, 70, 80, 90, 100], value=60)

st.sidebar.divider()
st.sidebar.write("👤 **Developer:** Ambili M.")
st.sidebar.write(f"📅 **Date:** {date.today().strftime('%B %d, %Y')}")
st.sidebar.write("📌 **Internship Project**")

st.title("🛡️ HireStream AI: Resume Keyword Matcher")
st.markdown("_Ensuring the perfect match between talent and requirements_")
st.divider()

c1, c2 = st.columns(2)
with c1:
    st.markdown("##### 📁 Candidate Resume")
    uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"], label_visibility="collapsed")
with c2:
    st.markdown("##### 📋 Job Requirements")
    job_description = st.text_area("Paste Requirements", height=68, label_visibility="collapsed")

if st.button("🚀 RUN FULL ANALYSIS", use_container_width=True):
    if uploaded_file and job_description:
        resume_text = extract_text(uploaded_file)
        required_skills = get_skills(job_description)
        candidate_skills = get_skills(resume_text)
        matched = required_skills.intersection(candidate_skills)
        missing = required_skills - candidate_skills
        score = (len(matched) / len(required_skills)) * 100 if required_skills else 0

        if score >= threshold:
            st.markdown(f'<div class="status-box" style="background-color: #ebfaf0; color: #1e7e34; border: 2px solid #28a745;">✅ STATUS: QUALIFIED ({round(score)}%)</div>', unsafe_allow_html=True)
            st.balloons()
        else:
            st.markdown(f'<div class="status-box" style="background-color: #fff5f5; color: #c53030; border: 2px solid #dc3545;">⚠️ STATUS: REJECTED ({round(score)}%)</div>', unsafe_allow_html=True)

        col_left, col_right = st.columns([1.5, 0.5], gap="medium")
        with col_left:
            st.write("##### 📊 Matching Analytics")
            m1, m2 = st.columns(2)
            m1.metric("Required Skills", len(required_skills))
            m2.metric("Candidate Match", len(matched))
            st.progress(score / 100)
            
            df = pd.DataFrame({
                "Skill Status": ["✅ Matched", "❌ Missing"],
                "Count": [len(matched), len(missing)],
                "Details": [", ".join(list(matched)), ", ".join(list(missing))]
            })
            st.table(df)
            if missing:
                st.info(f"**AI Advice:** Improve match by adding: **{', '.join(list(missing)).upper()}**")

        with col_right:
            st.write("##### 🍰 Distribution")
            if required_skills:
                fig, ax = plt.subplots(figsize=(1.2, 1.2)) 
                fig.patch.set_facecolor('#f0f2f6')
                ax.pie([len(matched), len(missing)], labels=['Found', 'Missing'], 
                       autopct='%1.0f%%', startangle=140, colors=['#4b6bfb', '#ff4b4b'],
                       textprops={'fontsize': 5})
                st.pyplot(fig)
    else:
        st.error("Please provide both inputs.")

st.markdown(f"""<div class="footer">© {date.today().year} HireStream AI | Designed by Ambili M. | Internship Project</div>""", unsafe_allow_html=True)
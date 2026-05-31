import streamlit as st
import pandas as pd
import plotly.express as px

from database import (
    create_tables,
    register_user,
    login_user,
    save_analysis,
    get_user_history,
    get_all_history
)

from utils import (
    extract_resume_text,
    local_ats_score,
    generate_pdf_report
)

from ai_chains import analyze_resume_ai


# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="AI Resume Analyzer Pro",
    page_icon="📄",
    layout="wide"
)

create_tables()


# =========================================================
# ADVANCED CSS
# =========================================================
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #f8fafc, #eef2ff, #fdf2f8);
}

.hero {
    background: linear-gradient(135deg, #1e3a8a, #4f46e5);
    padding: 35px;
    border-radius: 25px;
    color: white;
    text-align: center;
    box-shadow: 0 12px 30px rgba(30, 58, 138, 0.25);
    margin-bottom: 30px;
}

.hero h1 {
    font-size: 42px;
    font-weight: 900;
}

.hero p {
    font-size: 18px;
    color: #e0e7ff;
}

.card {
    background: white;
    padding: 24px;
    border-radius: 20px;
    box-shadow: 0 8px 24px rgba(15,23,42,0.08);
    border: 1px solid #e5e7eb;
    margin-bottom: 18px;
}

.green-card {
    border-left: 6px solid #16a34a;
}

.red-card {
    border-left: 6px solid #dc2626;
}

.blue-card {
    border-left: 6px solid #4f46e5;
}

.yellow-card {
    border-left: 6px solid #f59e0b;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827, #1e3a8a);
}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: white !important;
}

[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea,
[data-testid="stSidebar"] select {
    color: #111827 !important;
    background-color: white !important;
}

.stButton > button {
    background: linear-gradient(135deg, #4f46e5, #2563eb);
    color: white;
    border: none;
    border-radius: 14px;
    padding: 12px;
    font-weight: 800;
    width: 100%;
}

.stDownloadButton > button {
    background: linear-gradient(135deg, #059669, #16a34a);
    color: white;
    border: none;
    border-radius: 14px;
    padding: 12px;
    font-weight: 800;
}

[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 18px;
    box-shadow: 0 6px 18px rgba(15,23,42,0.08);
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# SESSION STATE
# =========================================================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None


# =========================================================
# HEADER
# =========================================================
st.markdown("""
<div class="hero">
    <h1>📄 AI Resume Analyzer Pro</h1>
    <p>Student Dashboard • HR Dashboard • Admin Analytics • ATS Score • PDF Reports • Resume Builder</p>
</div>
""", unsafe_allow_html=True)


# =========================================================
# AUTHENTICATION
# =========================================================
if not st.session_state.logged_in:

    tab_login, tab_signup = st.tabs(["Login", "Signup"])

    with tab_login:
        st.subheader("Login")

        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            user = login_user(email, password)

            if user:
                st.session_state.logged_in = True
                st.session_state.user = {
                    "name": user[0],
                    "email": user[1],
                    "role": user[2]
                }
                st.rerun()
            else:
                st.error("Invalid email or password")

    with tab_signup:
        st.subheader("Create Account")

        name = st.text_input("Full Name")
        signup_email = st.text_input("Signup Email")
        signup_password = st.text_input("Signup Password", type="password")

        role = st.selectbox(
            "Select Role",
            ["Student", "HR", "Admin"]
        )

        if st.button("Create Account"):
            if register_user(name, signup_email, signup_password, role):
                st.success("Account created successfully. Please login.")
            else:
                st.error("Email already exists.")

    st.stop()


# =========================================================
# LOGGED IN SIDEBAR
# =========================================================
user = st.session_state.user

st.sidebar.success(f"Logged in as {user['name']}")
st.sidebar.write(f"Role: {user['role']}")

if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.session_state.user = None
    st.rerun()


# =========================================================
# STUDENT DASHBOARD
# =========================================================
def student_dashboard():
    st.header("🎓 Student Dashboard")

    tab1, tab2, tab3 = st.tabs([
        "Resume Analyzer",
        "Resume Builder",
        "Analysis History"
    ])

    with tab1:
        uploaded_file = st.file_uploader("Upload Resume", type=["pdf", "docx", "txt"])
        job_position = st.text_input("Target Job Position", placeholder="Example: Python Developer")
        job_description = st.text_area("Job Description", height=180)

        if st.button("Analyze My Resume"):

            if not uploaded_file or not job_position or not job_description:
                st.warning("Please fill all fields.")
                return

            resume_text = extract_resume_text(uploaded_file)

            if not resume_text.strip():
                st.error("Could not read resume.")
                return

            try:
                with st.spinner("Running AI resume analysis..."):
                    result = analyze_resume_ai(resume_text, job_position, job_description)

                display_result(result, job_position, user["email"])

            except Exception as e:
                st.warning("AI quota may be finished. Showing offline ATS result.")
                ats_score, matched, missing = local_ats_score(resume_text, job_description)

                st.metric("Offline ATS Score", f"{ats_score}/100")
                st.write("### Matched Keywords")
                st.write(", ".join(matched))
                st.write("### Missing Keywords")
                st.write(", ".join(missing))
                st.error(e)

    with tab2:
        resume_builder()

    with tab3:
        show_history(user["email"])


# =========================================================
# HR DASHBOARD
# =========================================================
def hr_dashboard():
    st.header("🏢 HR Dashboard")

    uploaded_files = st.file_uploader(
        "Upload Multiple Resumes",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    job_position = st.text_input("Job Position")
    job_description = st.text_area("Job Description", height=180)

    if st.button("Rank Candidates"):

        if not uploaded_files or not job_position or not job_description:
            st.warning("Please fill all fields.")
            return

        ranking_data = []

        for file in uploaded_files:
            resume_text = extract_resume_text(file)
            ats_score, matched, missing = local_ats_score(resume_text, job_description)

            ranking_data.append({
                "Candidate File": file.name,
                "ATS Score": ats_score,
                "Matched Keywords": ", ".join(matched[:10]),
                "Missing Keywords": ", ".join(missing[:10])
            })

        df = pd.DataFrame(ranking_data)
        df = df.sort_values(by="ATS Score", ascending=False)

        st.subheader("🏆 Resume Ranking")
        st.dataframe(df, use_container_width=True)

        fig = px.bar(df, x="Candidate File", y="ATS Score", title="Candidate ATS Ranking")
        st.plotly_chart(fig, use_container_width=True)


# =========================================================
# ADMIN DASHBOARD
# =========================================================
def admin_dashboard():
    st.header("🛠️ Admin Dashboard")

    data = get_all_history()

    if not data:
        st.info("No analysis history available.")
        return

    df = pd.DataFrame(data, columns=[
        "User Email",
        "Candidate Name",
        "Job Position",
        "Eligibility Score",
        "ATS Score",
        "Status",
        "Created At"
    ])

    st.dataframe(df, use_container_width=True)

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Reports", len(df))
    col2.metric("Average ATS Score", round(df["ATS Score"].mean(), 2))
    col3.metric("Average Eligibility Score", round(df["Eligibility Score"].mean(), 2))

    fig1 = px.histogram(df, x="ATS Score", title="ATS Score Distribution")
    st.plotly_chart(fig1, use_container_width=True)

    fig2 = px.histogram(df, x="Eligibility Score", title="Eligibility Score Distribution")
    st.plotly_chart(fig2, use_container_width=True)


# =========================================================
# DISPLAY ANALYSIS RESULT
# =========================================================
def display_result(result, job_position, user_email):
    st.subheader("✅ Analysis Result")

    col1, col2, col3 = st.columns(3)

    col1.metric("Eligibility", result.eligibility_status)
    col2.metric("Eligibility Score", f"{result.eligibility_score}/100")
    col3.metric("ATS Score", f"{result.ats_score}/100")

    st.progress(result.eligibility_score / 100)
    st.progress(result.ats_score / 100)

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Summary",
        "Strengths",
        "Weaknesses",
        "Improvement",
        "Report"
    ])

    with tab1:
        st.markdown('<div class="card blue-card">', unsafe_allow_html=True)
        st.write(result.short_summary)
        st.write(result.final_recommendation)
        st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown('<div class="card green-card">', unsafe_allow_html=True)
        for item in result.strengths:
            st.write(f"✅ {item}")
        st.write("### Matched Skills")
        for item in result.matched_skills:
            st.write(f"🟢 {item}")
        st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown('<div class="card red-card">', unsafe_allow_html=True)
        for item in result.weaknesses:
            st.write(f"⚠️ {item}")
        st.write("### Missing Skills")
        for item in result.missing_skills:
            st.write(f"🔴 {item}")
        st.markdown('</div>', unsafe_allow_html=True)

    with tab4:
        st.markdown('<div class="card yellow-card">', unsafe_allow_html=True)
        st.write("### Improvement Plan")
        for item in result.improvement_plan:
            st.write(f"📌 {item}")

        st.write("### Suggested Courses")
        for item in result.suggested_courses:
            st.write(f"📚 {item}")

        st.write("### Interview Questions")
        for item in result.interview_questions:
            st.write(f"❓ {item}")

        st.write("### Improved Resume Points")
        for item in result.improved_resume_points:
            st.write(f"⭐ {item}")

        st.write("### Cover Letter")
        st.info(result.cover_letter)
        st.markdown('</div>', unsafe_allow_html=True)

    with tab5:
        report_text = create_report_text(result, job_position)

        save_analysis(
            user_email=user_email,
            candidate_name=result.candidate_name,
            job_position=job_position,
            eligibility_score=result.eligibility_score,
            ats_score=result.ats_score,
            status=result.eligibility_status,
            report_text=report_text
        )

        pdf_path = generate_pdf_report(
            report_text,
            f"{result.candidate_name.replace(' ', '_')}_resume_report.pdf"
        )

        st.download_button(
            "Download Text Report",
            data=report_text,
            file_name="resume_analysis_report.txt"
        )

        with open(pdf_path, "rb") as file:
            st.download_button(
                "Download PDF Report",
                data=file,
                file_name="resume_analysis_report.pdf",
                mime="application/pdf"
            )


# =========================================================
# CREATE REPORT TEXT
# =========================================================
def create_report_text(result, job_position):
    return f"""
AI RESUME ANALYSIS REPORT

Candidate Name:
{result.candidate_name}

Job Position:
{job_position}

Eligibility Status:
{result.eligibility_status}

Eligibility Score:
{result.eligibility_score}/100

ATS Score:
{result.ats_score}/100

Summary:
{result.short_summary}

Strengths:
{chr(10).join(result.strengths)}

Weaknesses:
{chr(10).join(result.weaknesses)}

Matched Skills:
{chr(10).join(result.matched_skills)}

Missing Skills:
{chr(10).join(result.missing_skills)}

Improvement Plan:
{chr(10).join(result.improvement_plan)}

Suggested Courses:
{chr(10).join(result.suggested_courses)}

Interview Questions:
{chr(10).join(result.interview_questions)}

Improved Resume Points:
{chr(10).join(result.improved_resume_points)}

Cover Letter:
{result.cover_letter}

Final Recommendation:
{result.final_recommendation}
"""


# =========================================================
# RESUME BUILDER
# =========================================================
def resume_builder():
    st.subheader("🧾 ATS-Friendly Resume Builder")

    name = st.text_input("Full Name")
    email = st.text_input("Email Address")
    phone = st.text_input("Phone Number")
    summary = st.text_area("Professional Summary")
    skills = st.text_area("Skills")
    education = st.text_area("Education")
    projects = st.text_area("Projects")
    experience = st.text_area("Experience")

    if st.button("Generate Resume PDF"):
        resume_text = f"""
{name}

Email: {email}
Phone: {phone}

Professional Summary:
{summary}

Skills:
{skills}

Education:
{education}

Projects:
{projects}

Experience:
{experience}
"""

        pdf_path = generate_pdf_report(
            resume_text,
            f"{name.replace(' ', '_')}_resume.pdf"
        )

        with open(pdf_path, "rb") as file:
            st.download_button(
                "Download Resume PDF",
                data=file,
                file_name="ats_resume.pdf",
                mime="application/pdf"
            )


# =========================================================
# HISTORY
# =========================================================
def show_history(email):
    st.subheader("📊 Analysis History")

    data = get_user_history(email)

    if not data:
        st.info("No history found.")
        return

    df = pd.DataFrame(data, columns=[
        "Candidate Name",
        "Job Position",
        "Eligibility Score",
        "ATS Score",
        "Status",
        "Created At"
    ])

    st.dataframe(df, use_container_width=True)

    fig = px.line(df, x="Created At", y="ATS Score", title="ATS Score History")
    st.plotly_chart(fig, use_container_width=True)


# =========================================================
# ROUTING BY ROLE
# =========================================================
if user["role"] == "Student":
    student_dashboard()

elif user["role"] == "HR":
    hr_dashboard()

elif user["role"] == "Admin":
    admin_dashboard()


st.write("---")
st.caption("Made using Streamlit, LangChain, Gemini API, SQLite, Plotly and ReportLab.")
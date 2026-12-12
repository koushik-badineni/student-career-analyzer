
import streamlit as st
from pypdf import PdfReader

from career_logic import (
    generate_complete_assessment,
    generate_pdf_report
)


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Career Readiness Analyzer",
    page_icon="🎓",
    layout="wide"
)


# ==================================================
# 2. SESSION STATE
# ==================================================

if "assessment_result" not in st.session_state:
    st.session_state.assessment_result = None

if "candidate_name" not in st.session_state:
    st.session_state.candidate_name = ""


# ==================================================
# 3. SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("🎓 Career Analyzer")

st.sidebar.write(
    "Student Career & Placement Readiness"
)

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    ["Home", "Career Assessment", "About"]
)


# ==================================================
# 4. HOME PAGE
# ==================================================

if page == "Home":

    st.title(
        "🎓 Student Career & Placement Readiness Analyzer"
    )

    st.write(
        "Understand your skills, identify gaps, "
        "and prepare for your preferred career."
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric("AI Powered", "LangChain + Groq")
    col2.metric("Structured Output", "Pydantic")
    col3.metric("Interface", "Streamlit")

    st.divider()

    st.subheader("How It Works")

    st.write("""
    1. Enter your academic background.
    2. Provide your technical skills.
    3. Describe your projects.
    4. Upload your resume (PDF).
    5. Select your preferred career.
    6. Generate your personalized career assessment.
    7. Review your skill gaps and learning roadmap.
    8. Prepare for interviews.
    9. Download your career assessment report.
    """)

    st.info(
        "Go to Career Assessment from the sidebar to begin."
    )


# ==================================================
# 5. CAREER ASSESSMENT PAGE
# ==================================================

elif page == "Career Assessment":

    st.title("📊 Career Assessment")

    st.write(
        "Enter your details to generate a personalized assessment."
    )

    st.divider()

    with st.form("student_form"):

        st.subheader("Student Profile")

        candidate_name = st.text_input(
            "Candidate Name",
            placeholder="Enter your name"
        )

        academic_details = st.text_area(
            "Academic Details",
            placeholder="Degree, branch, college, CGPA..."
        )

        technical_skills = st.text_area(
            "Technical Skills",
            placeholder="Python, SQL, Machine Learning, Power BI..."
        )

        projects = st.text_area(
            "Projects",
            placeholder="Enter your project names and descriptions..."
        )

        resume_file = st.file_uploader(
            "Upload Your Resume (PDF)",
            type=["pdf"]
        )

        career = st.selectbox(
            "Preferred Career",
            [
                "Data Scientist",
                "Data Analyst",
                "Machine Learning Engineer",
                "AI Engineer",
                "Business Analyst"
            ]
        )

        submitted = st.form_submit_button(
            "🚀 Generate Career Assessment",
            use_container_width=True
        )


    # ==================================================
    # 6. GENERATE COMPLETE ASSESSMENT
    # ==================================================

    if submitted:

        st.session_state.assessment_result = None
        st.session_state.candidate_name = ""

        if not all([
            candidate_name.strip(),
            academic_details.strip(),
            technical_skills.strip(),
            projects.strip()
        ]):

            st.warning(
                "Please fill in all required fields."
            )

        else:

            with st.spinner(
                "Analyzing your profile using AI... Please wait."
            ):

                try:

                    # ----------------------------------
                    # EXTRACT RESUME TEXT
                    # ----------------------------------

                    resume_text = resume_text[:10000]

                    if resume_file:

                        pdf = PdfReader(resume_file)

                        resume_text = "\n".join(
                            page.extract_text() or ""
                            for page in pdf.pages
                        )

                        if not resume_text.strip():

                            st.error(
                                "Could not extract text. "
                                "Please upload a text-based PDF."
                            )

                            st.stop()

                        resume_text = resume_text[:10000]

                        technical_skills += (
                            "\n\nResume Evidence:\n"
                            + resume_text
                        )

                        projects += (
                            "\n\nResume Evidence:\n"
                            + resume_text
                        )

                    # ----------------------------------
                    # STUDENT INPUT DATA
                    # ----------------------------------

                    student_data = {

                        "candidate_name": candidate_name.strip(),

                        "academic_details": academic_details.strip(),

                        "technical_skills": technical_skills.strip(),

                        "projects": projects.strip(),

                        "career": career
                    }

                    # ----------------------------------
                    # GENERATE AI ASSESSMENT
                    # ----------------------------------

                    result = generate_complete_assessment(
                        student_data
                    )

                    # ----------------------------------
                    # VALIDATE CANDIDATE NAME
                    # ----------------------------------

                    if (
                        result.candidate.strip().lower()
                        != candidate_name.strip().lower()
                    ):

                        raise ValueError(
                            "The AI returned a different candidate name."
                        )

                    # ----------------------------------
                    # VALIDATE CAREER ROLE
                    # ----------------------------------

                    if (
                        result.career_role.strip().lower()
                        != career.strip().lower()
                    ):

                        raise ValueError(
                            "The AI returned a different career role."
                        )

                    # ----------------------------------
                    # DIAGNOSTIC OUTPUT
                    # ----------------------------------

                    print(
                        "\n========== ASSESSMENT COUNTS =========="
                    )

                    print(
                        "STRENGTHS:",
                        len(result.strengths)
                    )

                    print(
                        "SKILL GAPS:",
                        len(result.skill_gaps)
                    )

                    print(
                        "ROADMAP:",
                        len(result.learning_roadmap)
                    )

                    print(
                        "INTERVIEW QUESTIONS:",
                        len(result.interview_questions)
                    )

                    print(
                        "RECOMMENDED ROLES:",
                        len(result.recommended_roles)
                    )

                    print(
                        "========================================\n"
                    )

                    # ----------------------------------
                    # SAVE ASSESSMENT
                    # ----------------------------------

                    st.session_state.assessment_result = result

                    st.session_state.candidate_name = (
                        candidate_name.strip()
                    )

                    st.success(
                        "Career assessment generated successfully!"
                    )

                except Exception as e:

                    st.error(
                        f"Assessment generation failed: {str(e)}"
                    )


    # ==================================================
    # 7. DISPLAY ASSESSMENT
    # ==================================================

    result = st.session_state.assessment_result

    if result is not None:

        st.divider()

        # ----------------------------------
        # STUDENT SUMMARY
        # ----------------------------------

        st.subheader("👤 Student Profile Summary")

        st.write(result.student_summary)

        st.divider()

        # ----------------------------------
        # READINESS SCORE
        # ----------------------------------

        st.subheader("📊 Placement Readiness")

        col1, col2 = st.columns([1, 2])

        with col1:

            if result.score_coverage == 0:

                st.metric(
                    "Placement Readiness",
                    "Not assessed"
                )

            else:

                st.metric(
                    "Provisional Readiness Score",
                    f"{result.readiness_score}/100"
                )

                st.caption(
                    f"Evidence coverage: {result.score_coverage}%"
                )

        with col2:

            if result.score_coverage > 0:

                st.progress(
                    result.readiness_score / 100
                )

                st.caption(
                    result.score_explanation
                )

            st.info(
                "This is an educational assessment, "
                "not a prediction or guarantee of employment."
            )

        # ----------------------------------
        # READINESS CATEGORY BREAKDOWN
        # ----------------------------------

        st.divider()

        st.subheader(
            "Readiness Category Breakdown"
        )

        for category in result.readiness_categories:

            st.write(
                f"**{category.category}** "
                f"({category.weight}% weight)"
            )

            if category.score is None:

                st.warning(
                    "Insufficient evidence to assess this category."
                )

            else:

                st.progress(
                    category.score / 100
                )

                st.write(
                    f"Score: {category.score}/100"
                )

            st.caption(category.evidence)

            st.divider()

        # ----------------------------------
        # DETAILED ASSESSMENT
        # ----------------------------------

        st.subheader("Detailed Assessment")

        tab1, tab2, tab3, tab4 = st.tabs([
            "💪 Strengths",
            "⚠️ Skill Gaps",
            "📚 Learning Roadmap",
            "🎯 Interview Preparation"
        ])

        # ----------------------------------
        # STRENGTHS
        # ----------------------------------

        with tab1:

            if result.strengths:

                for item in result.strengths:

                    st.write(
                        f"✅ {item}"
                    )

            else:

                st.info(
                    "No strengths were identified."
                )

        # ----------------------------------
        # SKILL GAPS
        # ----------------------------------

        with tab2:

            if result.skill_gaps:

                for item in result.skill_gaps:

                    st.markdown(
                        f"### {item.skill}"
                    )

                    st.write(
                        f"**Importance:** {item.importance}"
                    )

                    st.write(
                        f"**Reason:** {item.reason}"
                    )

                    st.write(
                        f"**Recommendation:** {item.recommendation}"
                    )

                    st.divider()

            else:

                st.info(
                    "No skill gaps were generated."
                )

        # ----------------------------------
        # LEARNING ROADMAP
        # ----------------------------------

        with tab3:

            if result.learning_roadmap:

                for i, item in enumerate(
                    result.learning_roadmap, 1
                ):

                    st.markdown(
                        f"### {i}. {item.skill}"
                    )

                    st.write(
                        f"**Why important:** {item.why_important}"
                    )

                    st.write(
                        f"**Learning activity:** {item.learning_activity}"
                    )

                    st.write(
                        f"**Expected outcome:** {item.expected_outcome}"
                    )

                    st.write(
                        f"**Priority:** {item.priority}"
                    )

                    st.write(
                        f"**Suggested duration:** {item.suggested_duration}"
                    )

                    st.divider()

            else:

                st.info(
                    "No roadmap items were generated."
                )

        # ----------------------------------
        # INTERVIEW PREPARATION
        # ----------------------------------

        with tab4:

            if result.interview_questions:

                for i, item in enumerate(
                    result.interview_questions, 1
                ):

                    st.markdown(
                        f"**Q{i}. {item.question}**"
                    )

                    st.caption(
                        f"Category: {item.category} | "
                        f"Difficulty: {item.difficulty}"
                    )

                    st.divider()

            else:

                st.info(
                    "No interview questions were generated."
                )

        # ----------------------------------
        # RECOMMENDED JOB ROLES
        # ----------------------------------

        st.divider()

        st.subheader(
            "🎯 Recommended Job Roles"
        )

        if result.recommended_roles:

            for item in result.recommended_roles:

                st.markdown(
                    f"### {item.role}"
                )

                st.write(
                    f"**Reason:** {item.reason}"
                )

                st.write(
                    "**Existing skills:** "
                    + ", ".join(item.existing_skills)
                )

                st.write(
                    "**Skills to develop:** "
                    + ", ".join(item.missing_skills)
                )

                st.divider()

        else:

            st.info(
                "No job roles were recommended."
            )

        # ----------------------------------
        # LIMITATIONS
        # ----------------------------------

        st.subheader(
            "ℹ️ Assessment Limitations"
        )

        if result.limitations:

            for item in result.limitations:

                st.write(
                    f"• {item}"
                )

        else:

            st.write(
                "No limitations were reported."
            )

        # ----------------------------------
        # PDF DOWNLOAD
        # ----------------------------------

        st.divider()

        st.subheader(
            "📄 Download Your Career Report"
        )

        try:

            pdf_file = generate_pdf_report(
                result,
                st.session_state.candidate_name
            )

            st.download_button(
                label="📥 Download Career Assessment PDF",
                data=pdf_file,
                file_name=(
                    f"{st.session_state.candidate_name}"
                    "_Career_Assessment.pdf"
                ),
                mime="application/pdf",
                use_container_width=True
            )

        except Exception as e:

            st.error(
                f"PDF generation failed: {str(e)}"
            )


# ==================================================
# 8. ABOUT PAGE
# ==================================================

elif page == "About":

    st.title("About This Project")

    st.write("""
    ### AI-Powered Student Career & Placement Readiness Analyzer

    This application analyzes student academic backgrounds,
    technical skills, projects, resumes and career preferences.

    It generates personalized career assessments, identifies
    skill gaps, recommends suitable job roles and provides
    learning roadmaps and interview preparation guidance.

    ### Technologies Used

    - Python
    - LangChain
    - Groq LLM
    - Pydantic
    - Streamlit
    - ReportLab
    - PyPDF

    """)

    st.divider()

    st.caption(
        "AI-powered educational guidance tool. "
        "Assessment results are informational and do not guarantee placement."
    )

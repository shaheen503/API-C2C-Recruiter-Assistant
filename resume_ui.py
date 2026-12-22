
import streamlit as st
from resume_matcher import (
    extract_pdf_text,
    analyze_resume_match,
    build_resume_customization_suggestions,
)


def render_resume_matcher():
    st.divider()
    st.header("📄 Resume Matching & Customization Assistant")
    st.caption(
        "Compare a resume with a job description and prepare truthful, "
        "reviewable customization suggestions."
    )

    resume_file = st.file_uploader(
        "Upload your Resume (PDF)",
        type=["pdf"],
        key="resume_match_upload"
    )

    job_description = st.text_area(
        "Paste Job Description",
        height=200,
        placeholder="Paste the complete job description here..."
    )

    if st.button("Analyze & Customize Resume", type="primary"):
        if resume_file is None:
            st.warning("Please upload your resume PDF.")
        elif not job_description.strip():
            st.warning("Please enter a job description.")
        else:
            try:
                with st.spinner(
                    "Analyzing your resume and preparing suggestions..."
                ):
                    resume_text = extract_pdf_text(resume_file)
                    result = analyze_resume_match(
                        resume_text, job_description
                    )
                    suggestions = build_resume_customization_suggestions(
                        resume_text, job_description, result
                    )

                st.session_state["resume_match_result"] = result
                st.session_state[
                    "resume_customization_suggestions"
                ] = suggestions

            except Exception as error:
                st.error(f"Resume analysis failed: {error}")

    result = st.session_state.get("resume_match_result")
    suggestions = st.session_state.get(
        "resume_customization_suggestions"
    )

    if result:
        st.subheader("Resume Match Results")

        st.metric(
            "Text Similarity Score",
            f"{result['match_percentage']}%"
        )

        st.progress(
            min(result["match_percentage"] / 100, 1.0)
        )

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**✅ Matched Skills**")
            if result["matched_skills"]:
                st.write(", ".join(result["matched_skills"]))
            else:
                st.info("No matching skills identified.")

        with col2:
            st.markdown("**📌 Missing Job Skills**")
            if result["missing_skills"]:
                st.write(", ".join(result["missing_skills"]))
            else:
                st.success(
                    "No missing skills identified by the current skill dictionary."
                )

        with st.expander("View all extracted resume skills"):
            st.write(result["resume_skills"])

        with st.expander("View job description skills"):
            st.write(result["job_skills"])

        st.caption(
            "The similarity score is a TF-IDF text similarity measure, "
            "not an ATS score or a prediction of hiring success."
        )

    if suggestions:
        st.divider()
        st.subheader("🛠️ Resume Customization Suggestions")

        st.info(
            "These suggestions use skills detected in your resume and "
            "job description. They do not add unverified experience, "
            "qualifications or achievements."
        )

        edited_suggestions = st.text_area(
            "Review and edit your suggestions",
            value=suggestions,
            height=360,
            key="editable_resume_suggestions"
        )

        st.download_button(
            "📥 Download Resume Customization Notes",
            data=edited_suggestions.encode("utf-8"),
            file_name="resume_customization_notes.txt",
            mime="text/plain",
        )

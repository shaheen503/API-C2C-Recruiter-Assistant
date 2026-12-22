import os

import streamlit as st
from resume_matcher import (
    extract_pdf_text,
    analyze_resume_match,
    build_resume_customization_suggestions,
)
from ai_resume_customizer import (
    generate_customization_draft,
    customization_to_text,
    build_customization_docx,
)


def render_resume_matcher():
    st.divider()
    st.header("📄 Resume Matching & AI Customization Assistant")
    st.caption(
        "Compare a resume with a job description, then optionally use Gemini "
        "to create evidence-grounded, reviewable wording suggestions."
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

    st.markdown("#### 1. Basic Resume Analysis")
    if st.button("Analyze Resume & Match Skills", type="secondary"):
        if resume_file is None:
            st.warning("Please upload your resume PDF.")
        elif not job_description.strip():
            st.warning("Please enter a job description.")
        else:
            try:
                resume_file.seek(0)
                with st.spinner("Extracting resume text and comparing skills..."):
                    resume_text = extract_pdf_text(resume_file)
                    result = analyze_resume_match(resume_text, job_description)
                    suggestions = build_resume_customization_suggestions(
                        resume_text, job_description, result
                    )
                st.session_state["resume_match_result"] = result
                st.session_state["resume_customization_suggestions"] = suggestions
            except Exception as error:
                st.error(f"Resume analysis failed: {error}")

    result = st.session_state.get("resume_match_result")
    suggestions = st.session_state.get("resume_customization_suggestions")

    if result:
        st.subheader("Resume Match Results")
        st.metric("Text Similarity Score", f"{result['match_percentage']}%")
        st.progress(min(result["match_percentage"] / 100, 1.0))
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**✅ Matched Skills**")
            st.write(", ".join(result["matched_skills"]) or "No matching skills identified.")
        with col2:
            st.markdown("**📌 Missing Job Skills**")
            st.write(", ".join(result["missing_skills"]) or "No missing skills identified by the current dictionary.")
        with st.expander("View all extracted resume skills"):
            st.write(result["resume_skills"])
        with st.expander("View job description skills"):
            st.write(result["job_skills"])
        st.caption(
            "The similarity score is TF-IDF text similarity, not an ATS score "
            "or a prediction of hiring success."
        )

    if suggestions:
        with st.expander("Rule-based customization checklist"):
            edited_suggestions = st.text_area(
                "Review and edit the checklist",
                value=suggestions,
                height=300,
                key="editable_resume_suggestions"
            )
            st.download_button(
                "📥 Download Rule-based Notes",
                data=edited_suggestions.encode("utf-8"),
                file_name="resume_customization_notes.txt",
                mime="text/plain",
            )

    st.divider()
    st.markdown("#### 2. AI Resume Customizer (Gemini)")
    st.caption(
        "Your resume text and job description are sent to Google's Gemini API "
        "only when you click the AI generation button. Do not use this with "
        "documents you are not authorized to share."
    )
    default_key = os.getenv("GEMINI_API_KEY", "")
    api_key = st.text_input(
        "Gemini API key (not saved by this app)",
        value=default_key,
        type="password",
        help="You can set GEMINI_API_KEY in your local environment instead of entering it here. The key is not stored by this app."
    )
    model = st.text_input(
        "Gemini model",
        value=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    )

    if st.button("✨ Generate AI Resume Customization Draft", type="primary"):
        if resume_file is None:
            st.warning("Please upload your resume PDF.")
        elif not job_description.strip():
            st.warning("Please paste the target job description.")
        elif not api_key.strip():
            st.warning("Enter a Gemini API key or configure GEMINI_API_KEY first.")
        else:
            try:
                resume_file.seek(0)
                with st.spinner("Gemini is preparing evidence-based resume suggestions..."):
                    resume_text = extract_pdf_text(resume_file)
                    ai_result = generate_customization_draft(
                        resume_text, job_description, api_key, model.strip()
                    )
                st.session_state["ai_resume_customization"] = ai_result
                st.success("AI customization draft generated. Review every line before use.")
            except Exception as error:
                st.error(f"AI customization failed: {error}")

    ai_result = st.session_state.get("ai_resume_customization")
    if ai_result:
        st.subheader("AI Customization Draft")
        st.markdown("**Tailored Professional Summary**")
        st.write(ai_result["tailored_summary"])

        st.markdown("**Skills to Prioritize**")
        st.write(ai_result["skills_to_prioritize"] or "No supported skills returned.")

        st.markdown("**Evidence-Based Project Bullet Rewrites**")
        if ai_result["rewritten_project_bullets"]:
            for bullet in ai_result["rewritten_project_bullets"]:
                st.markdown(f"- {bullet}")
        else:
            st.info("No project bullet rewrites were returned.")

        st.markdown("**Job Keywords to Verify**")
        st.write(ai_result["keywords_to_verify"] or "No additional keywords returned.")

        st.markdown("**Review Notes**")
        for note in ai_result["review_notes"]:
            st.markdown(f"- {note}")

        draft_text = customization_to_text(ai_result)
        st.download_button(
            "📥 Download AI Customization Notes (TXT)",
            data=draft_text.encode("utf-8"),
            file_name="ai_resume_customization_draft.txt",
            mime="text/plain",
        )
        st.download_button(
            "📄 Download AI Customization Draft (DOCX)",
            data=build_customization_docx(ai_result),
            file_name="ai_resume_customization_draft.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
        st.warning(
            "This creates a separate customization draft, not a replacement "
            "for your original resume. It does not preserve the original PDF "
            "layout. Verify all claims and manually transfer only accurate edits."
        )

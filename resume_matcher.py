
import re
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


SKILLS = [
    "python", "java", "javascript", "react", "django",
    "flask", "sql", "mysql", "postgresql", "html",
    "css", "bootstrap", "rest api", "fastapi",
    "pandas", "numpy", "power bi", "tableau",
    "excel", "machine learning", "deep learning",
    "data analysis", "git", "github", "docker",
    "aws", "azure", "communication", "testing"
]


def extract_pdf_text(uploaded_file):
    reader = PdfReader(uploaded_file)
    pages = []

    for page in reader.pages:
        pages.append(page.extract_text() or "")

    return "\n".join(pages).strip()


def extract_skills(text):
    text = text.lower()
    found = []

    for skill in SKILLS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"

        if re.search(pattern, text):
            found.append(skill)

    return found


def analyze_resume_match(resume_text, job_description):
    if not resume_text.strip():
        raise ValueError("Resume PDF contains no readable text.")

    if not job_description.strip():
        raise ValueError("Please enter a job description.")

    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform([resume_text, job_description])
    similarity = cosine_similarity(
        vectors[0:1], vectors[1:2]
    )[0][0]

    match_percentage = round(float(similarity) * 100, 2)

    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_description)

    matched_skills = sorted(set(resume_skills) & set(job_skills))
    missing_skills = sorted(set(job_skills) - set(resume_skills))

    return {
        "match_percentage": match_percentage,
        "resume_skills": sorted(resume_skills),
        "job_skills": sorted(job_skills),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills
    }


def build_resume_customization_suggestions(
    resume_text, job_description, result
):
    """Create reviewable suggestions without inventing experience."""

    matched = result["matched_skills"]
    missing = result["missing_skills"]

    job_lines = [
        line.strip()
        for line in job_description.splitlines()
        if line.strip()
    ]

    target_role = job_lines[0][:100] if job_lines else "the target role"

    if matched:
        skill_phrase = ", ".join(matched[:8])

        summary = (
            f"Entry-level candidate targeting {target_role}, with "
            f"resume-listed knowledge of {skill_phrase}. Interested "
            "in applying these skills to develop and support "
            "practical software solutions."
        )
    else:
        summary = (
            f"Entry-level candidate interested in {target_role}. "
            "Add a concise summary using only the skills, education "
            "and project experience already demonstrated in your resume."
        )

    suggestions = [
        "PROFESSIONAL SUMMARY – REVIEWABLE DRAFT",
        summary,
        "",
        "SKILLS TO EMPHASIZE",
        (
            ", ".join(matched)
            if matched
            else "No matching skills were detected by the current skill dictionary."
        ),
        "",
        "JOB SKILLS TO VERIFY BEFORE ADDING",
        (
            ", ".join(missing)
            if missing
            else "No missing skills were detected by the current skill dictionary."
        ),
        "Only add a missing skill if you genuinely have that skill and can explain or demonstrate it.",
        "",
        "CUSTOMIZATION CHECKLIST",
        "1. Move the most relevant, genuinely held skills nearer to the top of your skills section.",
        "2. Put the most relevant existing project first; retain its real tools and outcomes.",
        "3. Rewrite existing bullets to clarify your action, tools and verifiable result.",
        "4. Use exact job-description keywords only where they truthfully describe your background.",
        "5. Keep education, dates, employers, project results and metrics unchanged unless you verify a correction.",
        "",
        "IMPORTANT: These are rule-based suggestions, not AI-generated claims or an ATS score. Review and edit before using."
    ]

    return "\n".join(suggestions)

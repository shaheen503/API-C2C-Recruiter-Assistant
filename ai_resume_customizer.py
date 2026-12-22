"""Gemini-powered, evidence-grounded resume customization.

The module returns reviewable content only. It never invents employers,
dates, degrees, certifications, metrics, or project outcomes.
"""
import json
import os
import re
from io import BytesIO

import requests
from docx import Document
from docx.shared import Inches, Pt


def _clean_json_response(raw_text):
    text = (raw_text or "").strip()
    text = re.sub(r"^\`\`\`(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*\`\`\`$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("The AI provider did not return a valid JSON object.")
    return json.loads(text[start:end + 1])


def generate_customization_draft(resume_text, job_description, api_key, model="gemini-2.5-flash"):
    if not resume_text or not resume_text.strip():
        raise ValueError("The uploaded resume has no readable text.")
    if not job_description or not job_description.strip():
        raise ValueError("Paste the complete job description first.")
    if not api_key or not api_key.strip():
        raise ValueError("Enter a Gemini API key or configure GEMINI_API_KEY.")

    # Keep requests bounded and avoid sending an unnecessarily large document.
    resume_excerpt = resume_text[:24000]
    jd_excerpt = job_description[:16000]
    prompt = f"""
You are a careful resume editor. Use ONLY facts explicitly supported by the
SOURCE RESUME. Tailor wording to the TARGET JOB DESCRIPTION without fabricating
or implying unverified experience.

Rules:
- Never invent or change names, employers, dates, education, grades, years of
  experience, certifications, tools used, metrics, achievements, or project results.
- Do not turn a missing job skill into a claimed skill.
- Rewrite a project bullet only when the source resume provides evidence.
- If evidence is insufficient, leave the item out and explain what the user
  should verify.
- Preserve entry-level/seniority accurately.
- Return JSON only, using exactly these keys:
  tailored_summary (string),
  skills_to_prioritize (array of strings; only skills already evidenced),
  rewritten_project_bullets (array of strings; only evidence-based rewrites),
  keywords_to_verify (array of strings; job keywords not evidenced in resume),
  review_notes (array of strings).

SOURCE RESUME:
{resume_excerpt}

TARGET JOB DESCRIPTION:
{jd_excerpt}
"""
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent"
    )
    response = requests.post(
        url,
        params={"key": api_key.strip()},
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json",
            },
        },
        timeout=60,
    )
    if response.status_code >= 400:
        detail = ""
        try:
            detail = response.json().get("error", {}).get("message", "")
        except Exception:
            detail = response.text[:500]
        raise RuntimeError(
            f"Gemini API request failed ({response.status_code}): {detail}"
        )

    payload = response.json()
    try:
        raw = payload["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError):
        raise RuntimeError("Gemini returned an empty or unexpected response.")

    result = _clean_json_response(raw)
    expected = {
        "tailored_summary": str,
        "skills_to_prioritize": list,
        "rewritten_project_bullets": list,
        "keywords_to_verify": list,
        "review_notes": list,
    }
    for key, expected_type in expected.items():
        if key not in result or not isinstance(result[key], expected_type):
            raise ValueError(f"AI response is missing a valid '{key}' field.")
    return result


def customization_to_text(result):
    sections = [
        ("TAILORED SUMMARY — REVIEW BEFORE USE", [result["tailored_summary"]]),
        ("SKILLS TO PRIORITIZE", result["skills_to_prioritize"]),
        ("EVIDENCE-BASED PROJECT BULLET REWRITES", result["rewritten_project_bullets"]),
        ("JOB KEYWORDS TO VERIFY", result["keywords_to_verify"]),
        ("REVIEW NOTES", result["review_notes"]),
    ]
    lines = []
    for heading, items in sections:
        lines.extend([heading, "-" * len(heading)])
        if items:
            lines.extend(str(item) for item in items)
        else:
            lines.append("No items returned.")
        lines.append("")
    lines.append(
        "IMPORTANT: AI-generated suggestions must be checked against your real "
        "experience. Do not include any statement you cannot prove or explain."
    )
    return "\n".join(lines)


def build_customization_docx(result):
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    styles = document.styles
    styles["Normal"].font.name = "Aptos"
    styles["Normal"].font.size = Pt(10)

    document.add_heading("AI Resume Customization Draft", 0)
    document.add_paragraph(
        "Review-only working document. Verify every statement before using it."
    )
    sections = [
        ("Tailored Professional Summary", [result["tailored_summary"]]),
        ("Skills to Prioritize", result["skills_to_prioritize"]),
        ("Evidence-Based Project Bullet Rewrites", result["rewritten_project_bullets"]),
        ("Job Keywords to Verify", result["keywords_to_verify"]),
        ("Review Notes", result["review_notes"]),
    ]
    for heading, items in sections:
        document.add_heading(heading, level=1)
        if items:
            for item in items:
                document.add_paragraph(str(item), style="List Bullet")
        else:
            document.add_paragraph("No items returned.")
    document.add_paragraph(
        "Safety check: Do not add skills, achievements, dates, qualifications, "
        "or results unless they are accurate and supported by your actual history."
    )
    output = BytesIO()
    document.save(output)
    return output.getvalue()

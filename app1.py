
from flask import Flask, render_template, request
import fitz
import re

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

# Skills database
SKILLS = [
    "python", "java", "c", "c++", "html", "css",
    "javascript", "sql", "flask", "django",
    "machine learning", "data analysis",
    "communication", "excel", "react"
]

# Job database
JOBS = [
    {
        "title": "Python Developer",
        "company": "ABC Technologies",
        "skills": ["python", "flask", "sql", "html"]
    },
    {
        "title": "Web Developer",
        "company": "Tech Solutions",
        "skills": ["html", "css", "javascript", "react"]
    },
    {
        "title": "Data Analyst",
        "company": "Data World",
        "skills": ["python", "sql", "excel", "data analysis"]
    },
    {
        "title": "Java Developer",
        "company": "Global Systems",
        "skills": ["java", "sql", "javascript"]
    },
    {
        "title": "Machine Learning Engineer",
        "company": "AI Innovations",
        "skills": ["python", "machine learning", "data analysis", "sql"]
    }
]


def extract_text(pdf_file):
    document = fitz.open(
        stream=pdf_file.read(),
        filetype="pdf"
    )

    text = ""
    for page in document:
        text += page.get_text() + " "

    document.close()
    return text.lower()


def analyze_resume(text):
    found_skills = []

    for skill in SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text):
            found_skills.append(skill)

    return found_skills


def recommend_jobs(found_skills):
    recommendations = []

    for job in JOBS:
        required = job["skills"]
        matched = [
            skill for skill in required
            if skill in found_skills
        ]

        percentage = round(
            len(matched) / len(required) * 100
        )

        recommendations.append({
            "title": job["title"],
            "company": job["company"],
            "percentage": percentage,
            "matched": matched,
            "missing": [
                skill for skill in required
                if skill not in found_skills
            ]
        })

    return sorted(
        recommendations,
        key=lambda x: x["percentage"],
        reverse=True
    )


@app.route("/")
def home():
    return render_template("index1.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    file = request.files.get("resume")

    if not file or not file.filename:
        return "Please upload a resume PDF."

    if not file.filename.lower().endswith(".pdf"):
        return "Only PDF files are allowed."

    try:
        text = extract_text(file)

        if not text.strip():
            return "No readable text found in this PDF."

        found_skills = analyze_resume(text)
        recommendations = recommend_jobs(found_skills)

        return render_template(
            "result.html",
            skills=found_skills,
            jobs=recommendations
        )

    except Exception:
        return "Unable to read this PDF. Please upload another PDF."


@app.errorhandler(413)
def file_too_large(error):
    return "File too large. Maximum size is 5 MB."


if __name__ == "__main__":
    app.run(debug=True)

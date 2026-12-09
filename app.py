
import os

from flask import Flask, render_template, request, session, Response
from werkzeug.utils import secure_filename
from pypdf import PdfReader

app = Flask(__name__)
app.secret_key = "skillsync-demo-secret-key"

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

SKILLS = [
    "Python", "Java", "C", "C++", "HTML", "CSS",
    "JavaScript", "SQL", "MySQL", "MongoDB",
    "Flask", "Django", "React", "Node.js",
    "Machine Learning", "Data Analysis",
    "Cybersecurity", "Git", "GitHub"
]

CAREERS = {
    "Python Developer": ["Python", "Flask", "Django"],
    "Web Developer": ["HTML", "CSS", "JavaScript", "React"],
    "Java Developer": ["Java", "SQL", "MySQL"],
    "Data Analyst": ["Python", "SQL", "Data Analysis"],
    "Cybersecurity Analyst": ["Cybersecurity", "Python"],
    "AI/ML Engineer": ["Python", "Machine Learning"]
}

ROADMAPS = {
    "Python Developer": [
        "Revise Python basics and functions",
        "Learn OOP and data structures",
        "Practice Flask and database integration",
        "Build a Python web application"
    ],
    "Web Developer": [
        "Learn HTML and CSS",
        "Practice JavaScript",
        "Learn React and responsive design",
        "Build a complete website"
    ],
    "Java Developer": [
        "Revise Java fundamentals",
        "Learn OOP and collections",
        "Practice SQL and JDBC",
        "Build a Java database project"
    ],
    "Data Analyst": [
        "Learn Python and Pandas",
        "Practice SQL queries",
        "Learn data visualization",
        "Build a data analysis project"
    ],
    "Cybersecurity Analyst": [
        "Learn networking fundamentals",
        "Study Linux and security basics",
        "Practice ethical hacking concepts",
        "Build a security analysis project"
    ],
    "AI/ML Engineer": [
        "Learn Python and mathematics basics",
        "Study machine learning concepts",
        "Practice data preprocessing",
        "Build a machine learning project"
    ]
}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        session["student_name"] = request.form.get(
            "student_name", "Student"
        )

        session["email"] = request.form.get("email", "")

        return render_template(
            "dashboard.html",
            student_name=session["student_name"],
            career_match=session.get("career_match", "--"),
            detected_skills=session.get("detected_skills", []),
            missing_skills=session.get("missing_skills", []),
            readiness_score=session.get("readiness_score", 0)
        )

    return render_template("login.html")



@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    if request.method == "POST":
        session["student_name"] = request.form.get(
            "student_name", "Student"
        )

        session["email"] = request.form.get(
            "email", "Not provided"
        )

    return render_template(
        "dashboard.html",
        student_name=session.get("student_name", "Student"),
        career_match=session.get("career_match", "--"),
        detected_skills=session.get("detected_skills", []),
        missing_skills=session.get("missing_skills", []),
        readiness_score=session.get("readiness_score", 0)
    )


@app.route("/profile")
def profile():
    return render_template(
        "profile.html",
        student_name=session.get("student_name", "Student"),
        email=session.get("email", "Not provided"),
        career_match=session.get("career_match", "--"),
        readiness_score=session.get("readiness_score", 0),
        detected_skills=session.get("detected_skills", [])
    )


@app.route("/analyzer")
def analyzer():
    return render_template("analyzer.html")


@app.route("/career")
def career():
    return render_template("career.html")


@app.route("/roadmap")
def roadmap():
    career_name = request.args.get("career", "")
    roadmap_items = ROADMAPS.get(career_name, [])

    return render_template(
        "roadmap.html",
        career_name=career_name,
        roadmap_items=roadmap_items
    )


@app.route("/analyze", methods=["POST"])
def analyze():

    file = request.files.get("resume")

    if not file or file.filename == "":
        return "Please select a PDF resume."

    if not file.filename.lower().endswith(".pdf"):
        return "Only PDF files are allowed."

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)

    try:
        reader = PdfReader(filepath)
        resume_text = ""

        for page in reader.pages:
            resume_text += page.extract_text() or ""

    except Exception:
        return "Unable to read this PDF. Please upload a valid PDF resume."

    detected_skills = [
        skill for skill in SKILLS
        if skill.lower() in resume_text.lower()
    ]

    missing_skills = [
        skill for skill in SKILLS
        if skill not in detected_skills
    ]

    session["detected_skills"] = detected_skills
    session["missing_skills"] = missing_skills

    recommendations = []

    for career_name, required_skills in CAREERS.items():

        matched = [
            skill for skill in required_skills
            if skill in detected_skills
        ]

        if matched:
            recommendations.append({
                "name": career_name,
                "matched": matched,
                "percentage": round(
                    len(matched) / len(required_skills) * 100
                )
            })

    recommendations.sort(
        key=lambda item: item["percentage"],
        reverse=True
    )

    if recommendations:
        best_career = recommendations[0]["name"]
        career_match = recommendations[0]["percentage"]
    else:
        best_career = "Python Developer"
        career_match = 0

    session["career_match"] = career_match

    readiness_score = round(
        len(detected_skills) / len(SKILLS) * 100
    )

    session["readiness_score"] = readiness_score

    return render_template(
        "analyzer.html",
        detected_skills=detected_skills,
        missing_skills=missing_skills,
        recommendations=recommendations,
        analyzed=True
    )


@app.route("/download-report")
def download_report():

    detected_skills = session.get("detected_skills", [])
    missing_skills = session.get("missing_skills", [])

    report = f"""
========================================
             SKILLSYNC AI
          SKILL ANALYSIS REPORT
========================================

Student Name: {session.get("student_name", "Student")}
Email: {session.get("email", "Not provided")}

Career Match: {session.get("career_match", "--")}%
Career Readiness Score: {session.get("readiness_score", 0)}%

DETECTED SKILLS
"""

    for skill in detected_skills:
        report += "- " + skill + "\n"

    report += "\nSKILLS TO IMPROVE\n"

    for skill in missing_skills:
        report += "- " + skill + "\n"

    report += "\nKeep Learning. Keep Growing!\nGenerated by SkillSync AI"

    return Response(
        report,
        mimetype="text/plain",
        headers={
            "Content-Disposition":
            "attachment; filename=SkillSync_Report.txt"
        }
    )


if __name__ == "__main__":
    app.run(debug=True)

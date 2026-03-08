import os
from flask import Flask, render_template, request, send_file
from groq import Groq
import pdfplumber

app = Flask(__name__)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

improved_resume_text = ""

@app.route("/", methods=["GET", "POST"])
def index():
    global improved_resume_text

    if request.method == "POST":

        file = request.files.get("resume")

        if not file:
            return "Please upload a PDF resume."

        text = ""

        try:
            with pdfplumber.open(file) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text
        except Exception:
            return "Invalid PDF file."

        prompt = f"""
Analyze this resume and provide:

1. ATS Score
2. Skills extracted
3. Suggested job roles
4. Improvements
5. Improved resume

Resume:
{text}
"""

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}]
        )

        improved_resume_text = response.choices[0].message.content

    return render_template("index.html", result=improved_resume_text)


@app.route("/download")
def download():
    with open("improved_resume.txt", "w") as f:
        f.write(improved_resume_text)

    return send_file("improved_resume.txt", as_attachment=True)
from flask import Flask, render_template, request, redirect, url_for, jsonify
from werkzeug.utils import secure_filename
from pathlib import Path
from datetime import datetime
import json
import re
import difflib
import uuid


app = Flask(__name__)

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_FOLDER = BASE_DIR / "uploads"
DATA_FILE = UPLOAD_FOLDER / "evaluations.json"

UPLOAD_FOLDER.mkdir(exist_ok=True)

app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20 MB


ALLOWED_EXTENSIONS = {
    "png",
    "jpg",
    "jpeg",
    "webp",
    "pdf"
}


# --------------------------------------------------
# FILE HELPERS
# --------------------------------------------------

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def load_evaluations():
    if not DATA_FILE.exists():
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception:
        return []


def save_evaluations(data):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


# --------------------------------------------------
# TEXT PROCESSING
# --------------------------------------------------

STOP_WORDS = {
    "the", "is", "a", "an", "and", "or", "of",
    "to", "in", "on", "for", "with", "as",
    "by", "are", "was", "were", "this", "that",
    "it", "from", "be", "can", "which", "has",
    "have", "their", "its", "into", "than",
    "also", "such", "using", "used"
}


def clean_words(text):
    text = text.lower()

    words = re.findall(r"[a-zA-Z0-9]+", text)

    return [
        word for word in words
        if word not in STOP_WORDS and len(word) > 2
    ]


def extract_keywords(text):
    words = clean_words(text)

    frequency = {}

    for word in words:
        frequency[word] = frequency.get(word, 0) + 1

    sorted_words = sorted(
        frequency.items(),
        key=lambda item: item[1],
        reverse=True
    )

    return [word for word, count in sorted_words[:20]]


def keyword_analysis(student_answer, model_answer):
    student_words = set(clean_words(student_answer))
    model_words = set(clean_words(model_answer))

    if not model_words:
        return 0, [], []

    matched = sorted(student_words.intersection(model_words))
    missing = sorted(model_words - student_words)

    score = (len(matched) / len(model_words)) * 100

    return round(score, 2), matched, missing


def text_similarity(student_answer, model_answer):
    if not student_answer.strip() or not model_answer.strip():
        return 0

    similarity = difflib.SequenceMatcher(
        None,
        student_answer.lower(),
        model_answer.lower()
    ).ratio()

    return round(similarity * 100, 2)


# --------------------------------------------------
# AI-STYLE EVALUATION
# --------------------------------------------------

def evaluate_answer(student_answer, model_answer, max_marks):
    keyword_score, matched, missing = keyword_analysis(
        student_answer,
        model_answer
    )

    similarity_score = text_similarity(
        student_answer,
        model_answer
    )

    # Weighted evaluation
    final_score = (
        (keyword_score * 0.60) +
        (similarity_score * 0.40)
    )

    final_score = round(final_score, 2)

    suggested_marks = round(
        (final_score / 100) * max_marks,
        1
    )

    if final_score >= 80:
        status = "Excellent"
        feedback = (
            "The answer covers most important concepts "
            "and is closely aligned with the expected answer."
        )

    elif final_score >= 60:
        status = "Good"
        feedback = (
            "The answer covers several important concepts, "
            "but some points could be explained more clearly."
        )

    elif final_score >= 40:
        status = "Needs Improvement"
        feedback = (
            "The answer contains some relevant concepts, "
            "but several important points are missing."
        )

    else:
        status = "Weak"
        feedback = (
            "The answer has limited alignment with the expected "
            "answer. Important concepts need to be added."
        )

    return {
        "percentage": final_score,
        "suggested_marks": suggested_marks,
        "status": status,
        "feedback": feedback,
        "matched_keywords": matched,
        "missing_keywords": missing,
        "keyword_score": keyword_score,
        "similarity_score": similarity_score
    }


# --------------------------------------------------
# ROUTES
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():

    evaluations = load_evaluations()

    total = len(evaluations)

    if total:
        average = round(
            sum(item["percentage"] for item in evaluations) / total,
            1
        )

        high_scores = len([
            item for item in evaluations
            if item["percentage"] >= 80
        ])

    else:
        average = 0
        high_scores = 0

    stats = {
        "total": total,
        "average": average,
        "high_scores": high_scores,
        "pending": len([
            item for item in evaluations
            if not item.get("teacher_verified", False)
        ])
    }

    evaluations = list(reversed(evaluations))

    return render_template(
        "dashboard.html",
        evaluations=evaluations,
        stats=stats
    )


@app.route("/upload", methods=["GET", "POST"])
def upload():

    if request.method == "GET":
        return render_template("upload.html")

    student_name = request.form.get(
        "student_name",
        "Demo Student"
    ).strip()

    subject = request.form.get(
        "subject",
        "Computer Science"
    ).strip()

    exam = request.form.get(
        "exam",
        "Internal Examination"
    ).strip()

    model_answer = request.form.get(
        "model_answer",
        ""
    ).strip()

    student_answer = request.form.get(
        "student_answer",
        ""
    ).strip()

    marking_scheme = request.form.get(
        "marking_scheme",
        ""
    ).strip()

    try:
        max_marks = float(
            request.form.get("max_marks", 10)
        )
    except ValueError:
        max_marks = 10

    # --------------------------------------------------
    # FILE UPLOAD
    # --------------------------------------------------

    uploaded_file = request.files.get("answer_sheet")

    saved_filename = None

    if uploaded_file and uploaded_file.filename:

        if not allowed_file(uploaded_file.filename):
            return render_template(
                "upload.html",
                error="Unsupported file type."
            )

        original_name = secure_filename(
            uploaded_file.filename
        )

        unique_name = (
            datetime.now().strftime("%Y%m%d_%H%M%S")
            + "_"
            + str(uuid.uuid4())[:8]
            + "_"
            + original_name
        )

        save_path = UPLOAD_FOLDER / unique_name

        uploaded_file.save(save_path)

        saved_filename = unique_name

    # --------------------------------------------------
    # DEMO ANSWER
    # --------------------------------------------------

    if not student_answer:

        student_answer = (
            "A data structure is a way of organizing and "
            "storing data so that it can be accessed and "
            "modified efficiently. Different data structures "
            "include arrays, linked lists, stacks and queues."
        )

    if not model_answer:

        model_answer = (
            "A data structure is a method of organizing and "
            "storing data efficiently. It allows operations "
            "such as insertion, deletion, searching and "
            "accessing to be performed efficiently. Examples "
            "include arrays, linked lists, stacks and queues."
        )

    # --------------------------------------------------
    # EVALUATE
    # --------------------------------------------------

    evaluation = evaluate_answer(
        student_answer,
        model_answer,
        max_marks
    )

    evaluation_id = str(uuid.uuid4())[:8]

    record = {
        "id": evaluation_id,
        "student_name": student_name,
        "subject": subject,
        "exam": exam,
        "max_marks": max_marks,
        "student_answer": student_answer,
        "model_answer": model_answer,
        "marking_scheme": marking_scheme,
        "uploaded_file": saved_filename,
        "created_at": datetime.now().strftime(
            "%d %b %Y, %I:%M %p"
        ),
        "teacher_verified": False,
        "final_marks": evaluation["suggested_marks"],
        "final_feedback": evaluation["feedback"],
        **evaluation
    }

    evaluations = load_evaluations()

    evaluations.append(record)

    save_evaluations(evaluations)

    return redirect(
        url_for(
            "results",
            evaluation_id=evaluation_id
        )
    )


@app.route("/results/<evaluation_id>")
def results(evaluation_id):

    evaluations = load_evaluations()

    evaluation = next(
        (
            item for item in evaluations
            if item["id"] == evaluation_id
        ),
        None
    )

    if evaluation is None:
        return "Evaluation not found", 404

    return render_template(
        "results.html",
        evaluation=evaluation
    )


# --------------------------------------------------
# TEACHER REVIEW
# --------------------------------------------------

@app.route("/api/review/<evaluation_id>", methods=["POST"])
def teacher_review(evaluation_id):

    data = request.get_json()

    evaluations = load_evaluations()

    evaluation = next(
        (
            item for item in evaluations
            if item["id"] == evaluation_id
        ),
        None
    )

    if evaluation is None:
        return jsonify({
            "success": False,
            "message": "Evaluation not found."
        }), 404

    try:
        final_marks = float(
            data.get(
                "final_marks",
                evaluation["suggested_marks"]
            )
        )
    except (ValueError, TypeError):
        final_marks = evaluation["suggested_marks"]

    final_feedback = data.get(
        "final_feedback",
        evaluation["feedback"]
    )

    evaluation["final_marks"] = final_marks
    evaluation["final_feedback"] = final_feedback
    evaluation["teacher_verified"] = True
    evaluation["verified_at"] = datetime.now().strftime(
        "%d %b %Y, %I:%M %p"
    )

    save_evaluations(evaluations)

    return jsonify({
        "success": True,
        "message": "Teacher review saved successfully.",
        "final_marks": final_marks,
        "final_feedback": final_feedback
    })


# --------------------------------------------------
# API STATISTICS
# --------------------------------------------------

@app.route("/api/stats")
def api_stats():

    evaluations = load_evaluations()

    total = len(evaluations)

    if total:
        average = round(
            sum(
                item["percentage"]
                for item in evaluations
            ) / total,
            1
        )
    else:
        average = 0

    return jsonify({
        "total_evaluations": total,
        "average_percentage": average
    })


# --------------------------------------------------
# RUN SERVER
# --------------------------------------------------

if __name__ == "__main__":

    print("=" * 60)
    print("AI HANDWRITTEN ANSWER EVALUATION SYSTEM")
    print("=" * 60)
    print()
    print("✓ Tesseract OCR is NOT required")
    print("✓ Prototype evaluation engine ready")
    print("✓ Teacher verification enabled")
    print()
    print("Open in browser:")
    print("http://127.0.0.1:5000")
    print()
    print("=" * 60)

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
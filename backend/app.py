from flask import Flask, request, jsonify
from flask_cors import CORS
from evaluator_gemini import evaluate_answer_sheet
import os

app = Flask(__name__)
CORS(app)

MODEL_ANSWER_PATH = os.path.join("model_answers", "ca_law_ch1.txt")
STUDENT_COPY_PATH = os.path.join("student_copies", "last_student_copy.txt")


def load_model_answer():
    if not os.path.exists(MODEL_ANSWER_PATH):
        raise FileNotFoundError("Model answer file not found")
    with open(MODEL_ANSWER_PATH, "r", encoding="utf-8") as f:
        return f.read()


def save_student_copy(text: str):
    os.makedirs("student_copies", exist_ok=True)
    with open(STUDENT_COPY_PATH, "w", encoding="utf-8") as f:
        f.write(text)


@app.route("/evaluate", methods=["POST"])
def evaluate():
    try:
        data = request.get_json(force=True)
        student_text = data.get("student_text", "").strip()

        if not student_text:
            return jsonify({"error": "Empty answer sheet"}), 400

        # Save student copy for audit/debug
        save_student_copy(student_text)

        model_answer_text = load_model_answer()

        result = evaluate_answer_sheet(
            student_text=student_text,
            model_answer_text=model_answer_text
        )

        return jsonify(result), 200

    except Exception as e:
        print("❌ Backend Error:", e)
        return jsonify({"error": "Evaluation failed"}), 500


if __name__ == "__main__":
    app.run(debug=True)

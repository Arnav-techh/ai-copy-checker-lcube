import os
from google import genai
from utils.json_sanitizer import extract_json_safe

# Gemini client (new SDK)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL_NAME = "models/gemini-2.5-flash-lite"  # free + stable


def evaluate_answer_sheet(student_text: str, model_answer_text: str) -> dict:

    prompt = f"""
You are a senior CA Foundation examiner.

SUBJECT:
Business Law – Chapter 1 & 2

EXAM PATTERN:
• Total Questions: 6
• Each Question: 5 Marks
• Total Marks: 30

EVALUATION RULES:
• Perform conceptual & legal understanding based evaluation
• DO NOT do keyword matching
• Student may:
  - Skip questions
  - Not mention question numbers
  - Write answers in any order
• Judge based on:
  - Legal provisions
  - Case law reference
  - Logical reasoning
  - Accuracy of concept

MARKING SCHEME:
• Completely wrong / missing → 0
• Very weak → 1
• Partial understanding → 2–3
• Mostly correct → 4
• Fully correct → 5

IMPORTANT:
Return ONLY valid JSON.
No explanation outside JSON.

JSON FORMAT (STRICT):

{{
  "questions": {{
    "Q1": {{ "marks": 0, "remarks": "short reason" }},
    "Q2": {{ "marks": 0, "remarks": "short reason" }},
    "Q3": {{ "marks": 0, "remarks": "short reason" }},
    "Q4": {{ "marks": 0, "remarks": "short reason" }},
    "Q5": {{ "marks": 0, "remarks": "short reason" }},
    "Q6": {{ "marks": 0, "remarks": "short reason" }}
  }},
  "total": 0
}}

MODEL ANSWER (Institute Verified):
---------------------------------
{model_answer_text}

STUDENT ANSWER:
---------------------------------
{student_text}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    parsed = extract_json_safe(response.text)

    # Safety recalculation
    questions = parsed.get("questions", {})
    total = sum(q.get("marks", 0) for q in questions.values())

    return {
        "questions": questions,
        "total": total
    }

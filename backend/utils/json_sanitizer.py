import json
import re


def extract_json_safe(text: str) -> dict:
    """
    Extracts valid JSON even if Gemini adds extra text.
    """

    if not text:
        return {"questions": {}, "total": 0}

    try:
        # Find first JSON object
        match = re.search(r"\{[\s\S]*\}", text)
        if not match:
            raise ValueError("No JSON found")

        json_str = match.group()
        return json.loads(json_str)

    except Exception as e:
        print("❌ JSON Extract Error:", e)
        return {"questions": {}, "total": 0}

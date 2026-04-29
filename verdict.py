import os
import re
import requests
import json
from prompts import SYSTEM_PROMPT
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")

API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL   = "meta-llama/llama-3.3-70b-instruct"


def _strip_uninferred_ratings(data: dict, reviews: str) -> dict:
    """
    Ratings sirf tab rakho jab reviews mein explicit number likha ho.
    Prompt alone kafi nahi — yeh code-level enforcement hai.
    """
    has_numeric = bool(re.search(
        r'\b\d(\.\d)?\s*/\s*5\b'       # 4/5, 4.5/5
        r'|\b\d(\.\d)?\s*stars?\b'      # 4 stars
        r'|rated\s+\d(\.\d)?'           # rated 4.5
        r'|★{1,5}',                     # ★★★★
        reviews, re.IGNORECASE
    ))

    if not has_numeric:
        en = data.get("english", {})
        en["overall_rating"]    = None
        en["value_for_money"]   = None
        en["safety_perception"] = None

    return data


def _clean_arabic_text(data: dict) -> dict:
    """
    Arabic fields mein non-Arabic characters remove karo.
    Llama kabhi kabhi Vietnamese/Chinese tokens inject karta hai — yeh strip karta hai.
    Arabic Unicode block + spaces + numbers + common punctuation allow hai.
    """
    arabic_safe = re.compile(
        r'[^\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF'
        r'\s\d\.,،؟!؛:\-\(\)\/]'
    )

    ar = data.get("arabic", {})

    # String fields clean karo
    for key in ["summary", "information_gaps"]:
        if isinstance(ar.get(key), str):
            ar[key] = arabic_safe.sub("", ar[key]).strip()

    # List fields clean karo
    for key in ["pros", "cons", "age_suitability"]:
        if isinstance(ar.get(key), list):
            ar[key] = [arabic_safe.sub("", item).strip() for item in ar[key] if item]

    return data


def get_verdict(product: str, reviews: str) -> dict:
    """
    Calls OpenRouter and returns validated JSON verdict.

    Returns: dict with english, arabic, confidence_score
    Raises:  ValueError on schema fail
             requests.HTTPError on API fail
             json.JSONDecodeError on malformed response
    """
    # Count reviews here — single source of truth
    review_lines = [r for r in reviews.strip().split("\n") if r.strip()]
    review_count = len(review_lines)

    resp = requests.post(
        url=API_URL,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": MODEL,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Product: {product or 'Unknown'}\n"
                        f"Review count: {review_count}\n\n"
                        f"Reviews:\n{reviews.strip()}"
                    )
                }
            ]
        },
        timeout=60
    )

    resp.raise_for_status()

    raw   = resp.json()["choices"][0]["message"]["content"]
    clean = raw.replace("```json", "").replace("```", "").strip()
    data  = json.loads(clean)

    # Schema validation — explicit, never silent
    for field in ["english", "arabic", "confidence_score"]:
        if field not in data:
            raise ValueError(f"Missing required field: {field}")

    # Confidence enforcement — model kabhi kabhi rules ignore karta hai
    if review_count < 3 and data["confidence_score"] >= 0.35:
        data["confidence_score"] = 0.25
    elif review_count < 6 and data["confidence_score"] >= 0.55:
        data["confidence_score"] = 0.45

    # Rating enforcement — prompt alone kafi nahi, code mein strip karo
    data = _strip_uninferred_ratings(data, reviews)

    # Arabic cleaner — non-Arabic tokens (Vietnamese, Chinese, English) strip karo
    data = _clean_arabic_text(data)

    return data
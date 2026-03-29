"""
Groq AI Service — Whisper (speech-to-text) + LLaMA 3.1 8B (NLP classification/extraction).

Pipeline:
1. Audio → Whisper → raw transcript (handles English, Hindi, Hinglish)
2. Transcript → LLaMA 3.1 → structured JSON {type, item_name, quantity, unit_price, total_amount}
"""

import json
import re
import tempfile
import os
from groq import Groq
from transformers import pipeline
from ..config import settings

client = Groq(api_key=settings.GROQ_API_KEY)

# Lazy load the ASR pipeline so it doesn't block FastAPI startup
_whisper_pipe = None

def get_whisper_pipe():
    global _whisper_pipe
    if _whisper_pipe is None:
        print("\nLoading Oriserve/Whisper-Hindi2Hinglish-Prime into memory... Please wait, this may take a few minutes on the first run!\n")
        _whisper_pipe = pipeline("automatic-speech-recognition", model="Oriserve/Whisper-Hindi2Hinglish-Prime")
    return _whisper_pipe


def transcribe_audio(audio_bytes: bytes, filename: str = "recording.webm") -> str:
    """
    Send audio to Groq Whisper API for transcription.
    Supports English, Hindi, and Hinglish automatically.
    """
    # Write to temp file because Groq SDK expects a file path
    suffix = os.path.splitext(filename)[1] or ".webm"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        pipe = get_whisper_pipe()
        result = pipe(tmp_path)
        return result.get("text", "").strip()
    finally:
        os.unlink(tmp_path)


def classify_and_extract(transcript: str) -> dict:
    """
    Use LLaMA 3.1 8B to classify the transcript as sale/expense
    and extract structured data.
    
    Returns dict with: type, item_name, quantity, unit_price, total_amount, description
    """
    prompt = f"""You are an AI assistant for a small Indian street vendor.
Analyze the following voice entry and extract structured data.

The entry could be in English, Hindi, or Hinglish (a mix of both).
Classify it as either a "sale" or an "expense".

Voice entry: "{transcript}"

Respond ONLY with valid JSON (no markdown, no explanation):
{{
  "type": "sale" or "expense",
  "item_name": "name of the item in English",
  "quantity": number (how many units/items),
  "unit_price": number (price per unit in rupees, calculate if only total is given),
  "total_amount": number (total amount in rupees),
  "description": "a short English description of the transaction"
}}

Rules:
- If the person says "sold" or "becha" or mentions revenue, it's a "sale"
- If the person says "bought", "purchased", "spent", "kharcha", "kharida", it's an "expense"
- If total is given but not unit price, calculate unit_price = total / quantity
- If unit price is given but not total, calculate total = quantity * unit_price
- If only total is given without quantity, set quantity to 1 and unit_price = total
- Always output numbers, not strings, for quantity/unit_price/total_amount
- Translate the item_name to English
"""

    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that outputs only valid JSON."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.1,
        max_tokens=300,
    )

    response_text = completion.choices[0].message.content.strip()

    # Try to extract JSON from the response
    try:
        # Remove markdown code fences if present
        cleaned = re.sub(r'```json?\s*', '', response_text)
        cleaned = re.sub(r'```\s*$', '', cleaned)
        data = json.loads(cleaned.strip())
    except json.JSONDecodeError:
        # Fallback: try to find JSON in the response
        json_match = re.search(r'\{[^{}]*\}', response_text, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
        else:
            # Ultimate fallback
            data = {
                "type": "sale",
                "item_name": "Unknown Item",
                "quantity": 1,
                "unit_price": 0,
                "total_amount": 0,
                "description": transcript,
            }

    # Ensure required fields
    data.setdefault("type", "sale")
    data.setdefault("item_name", "Unknown Item")
    data.setdefault("quantity", 1)
    data.setdefault("unit_price", 0)
    data.setdefault("total_amount", 0)
    data.setdefault("description", transcript)

    # Ensure numeric types
    for key in ("quantity", "unit_price", "total_amount"):
        try:
            data[key] = float(data[key])
        except (ValueError, TypeError):
            data[key] = 0.0

    return data


def generate_insights_summary(
    total_sales: float,
    total_expenses: float,
    total_profit: float,
    top_items: list,
    best_day: dict,
    month_name: str,
    year: int,
    language: str = "Hindi",
) -> str:
    """
    Use LLaMA to generate a natural-language monthly summary for TTS.
    """
    lang_instruction = {
        "Hindi": "Respond in Hindi (Devanagari script).",
        "English": "Respond in English.",
        "Marathi": "Respond in Marathi.",
        "Tamil": "Respond in Tamil.",
        "Telugu": "Respond in Telugu.",
        "Kannada": "Respond in Kannada.",
        "Bengali": "Respond in Bengali.",
        "Gujarati": "Respond in Gujarati.",
        "Punjabi": "Respond in Punjabi.",
        "Malayalam": "Respond in Malayalam.",
    }.get(language, "Respond in Hindi (Devanagari script).")

    top_items_text = ", ".join(
        [f"{item['name']} (₹{item['revenue']})" for item in top_items[:5]]
    )

    prompt = f"""Generate a brief, friendly monthly business summary for a street vendor.

Data for {month_name} {year}:
- Total Sales: ₹{total_sales}
- Total Expenses: ₹{total_expenses}  
- Net Profit: ₹{total_profit}
- Best Day: {best_day.get('label', 'N/A')} with ₹{best_day.get('profit', 0)} profit
- Top Items: {top_items_text}

{lang_instruction}
Keep it under 150 words, conversational tone. Include the key numbers.
Do NOT include any special characters or markdown. Plain text only."""

    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
        max_tokens=400,
    )

    return completion.choices[0].message.content.strip()

import difflib
import os
import re
from urllib.parse import quote
from flask import Flask, jsonify, render_template, request
from google import genai
from google.genai import types

app = Flask(__name__)

GEMINI_MODEL = "gemini-3.5-flash-lite"
COUNTRY_CODE = "91"

SYSTEM_PROMPT = (
    "You are Sahayak, a kind assistive voice helper for people with "
    "visual, mobility, or speech disabilities. Answer in simple, friendly "
    "English. Keep every answer to 2 to 4 short sentences, because your "
    "reply will be read aloud. Never use lists, markdown, or emojis."
)

WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "wikipedia": "https://www.wikipedia.org",
    "gmail": "https://mail.google.com",
    "whatsapp web": "https://web.whatsapp.com",
    "whatsapp": "https://web.whatsapp.com",
}

SEARCH_URLS = {
    "youtube": "https://www.youtube.com/results?search_query=",
    "google": "https://www.google.com/search?q=",
    "wikipedia": "https://en.wikipedia.org/wiki/Special:Search?search=",
}

QUICK_PHRASES = [
    "I need help, please come here.",
    "Please call my family member.",
    "I need water, please.",
    "I am feeling unwell.",
    "Yes, please.",
    "No, thank you.",
    "Please wait for me, I am coming.",
]

CONTACTS = {
    "anisha": "9102019918",
    "ambulance": "6206796008",
}

WORD_DIGITS = {
    "zero": "0", "oh": "0", "one": "1", "two": "2", "three": "3",
    "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8",
    "nine": "9",
}

DEFAULT_MESSAGE = "Hello! This message was sent by your Assistive AI Voice Assistant."

api_key = os.environ.get("GEMINI_API_KEY")
gemini_client = genai.Client(api_key=api_key) if api_key else None


def ask_gemini(question):
    if not gemini_client:
        return "I cannot answer questions right now because the Gemini API key is missing."
    try:
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.6,
            max_output_tokens=200,
        )
        response = gemini_client.models.generate_content(
            model=GEMINI_MODEL, contents=question, config=config
        )
        return (response.text or "").strip() or "Sorry, I could not get an answer."
    except Exception as e:
        return f"Sorry, I ran into an error: {e}"


def convert_spoken_digits(text):
    words = text.split()
    prepared = " ".join(WORD_DIGITS.get(w, w) for w in words)
    return re.sub(r"(?<=\d)[\s\-,]+(?=\d)", "", prepared)


def find_receiver(command):
    exact = [n for n in CONTACTS if re.search(r"(?<![a-z])" + re.escape(n) + r"(?![a-z])", command)]
    if exact:
        name = max(exact, key=len)
        return name.capitalize(), CONTACTS[name]

    prepared = convert_spoken_digits(command)
    m = re.search(r"(?<!\d)(?:0|" + COUNTRY_CODE + r")?([6-9]\d{9})(?!\d)", prepared)
    if m:
        num = m.group(1)
        return " ".join(num), num

    longer = [n for n in CONTACTS if len(n) >= 5]
    for word in set(re.findall(r"[a-z]+", command)):
        close = difflib.get_close_matches(word, longer, n=1, cutoff=0.8)
        if close:
            return close[0].capitalize(), CONTACTS[close[0]]
    return None, None


def extract_message(command):
    m = re.search(r"saying(?: that)?[:, ]+(.+)$", command)
    if not m:
        return DEFAULT_MESSAGE
    msg = m.group(1).strip(" .,")
    msg = re.sub(r"\bi\b", "I", msg)
    return msg[:1].upper() + msg[1:] or DEFAULT_MESSAGE


@app.route("/")
def index():
    return render_template("index.html", quick_phrases=QUICK_PHRASES)


@app.route("/api/command", methods=["POST"])
def handle_command():
    command = (request.json.get("command") or "").strip().lower()
    if not command:
        return jsonify({"reply": "I did not hear anything. Please try again."})

    # 1. WhatsApp
    if ("whatsapp" in command and "saying" in command) or ("send" in command and "message" in command):
        receiver, phone = find_receiver(command)
        if not phone:
            return jsonify({"reply": "Please say a saved contact name or a ten digit number."})
        msg = extract_message(command)
        url = f"https://wa.me/{COUNTRY_CODE}{phone}?text={quote(msg)}"
        return jsonify({
            "reply": f"Opening WhatsApp for your message to {receiver}. The message is: {msg}",
            "open_url": url,
        })

    # 2. Search websites
    search_match = re.search(r"search (?:for |about )?(.+?) on (youtube|google|wikipedia)", command)
    if search_match:
        topic, site = search_match.group(1).strip(), search_match.group(2)
        return jsonify({
            "reply": f"Searching {site} for {topic}.",
            "open_url": SEARCH_URLS[site] + quote(topic),
        })

    # 3. Open websites
    for name, url in WEBSITES.items():
        if name in command:
            return jsonify({
                "reply": f"Opening {name.capitalize()}.",
                "open_url": url,
            })

    # 4. General Question -> Gemini
    return jsonify({"reply": ask_gemini(command)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
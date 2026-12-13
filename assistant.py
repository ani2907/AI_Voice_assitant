"""
=====================================================================
 AI Voice Assistant for People with Disabilities
 CBSE Artificial Intelligence (Subject Code: 843)  -  Project 3
---------------------------------------------------------------------
 Pipeline (5 NLP components, as per the CBSE AI Projects Cookbook):
   1. Speech Recognition     -> speech_recognition + PyAudio
   2. Language Understanding -> Python intent routing + keyword matching
   3. Text Generation        -> Google Gemini API (concise spoken answers)
   4. Text Manipulation      -> Python re (phone numbers / message text)
   5. Text-to-Speech         -> win32com.client (Windows SAPI5)
=====================================================================
"""

import difflib
import os
import re
import webbrowser
from urllib.parse import quote

import speech_recognition as sr
import win32com.client

# ---------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------
GEMINI_MODEL = "gemini-3.5-flash-lite"   # fast model, works on the free tier
COUNTRY_CODE = "91"                 # wa.me links need the country code
PAUSE_THRESHOLD = 1.2               # seconds of silence = end of a phrase
                                    # (raised during testing so users can
                                    #  pause naturally while speaking)

GREETING = ("Hello, I am your Assistive AI Voice Assistant. "
            "How can I help you today?")

FAREWELL = "Goodbye. Stay safe and take care."

# Kept concise (2-4 sentences) because every reply is read aloud.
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

EXIT_WORDS = ("exit", "stop", "quit", "bye", "goodbye", "shut down")

# Quick-select phrases suggested by testers during Phase 9 testing.
QUICK_PHRASES = [
    "I need help, please come here.",
    "Please call my family member.",
    "I need water, please.",
    "I am feeling unwell.",
    "Yes, please.",
    "No, thank you.",
    "Please wait for me, I am coming.",
]

# Fallback: speech recognisers sometimes return spoken digits as words.
WORD_DIGITS = {
    "zero": "0", "oh": "0", "one": "1", "two": "2", "three": "3",
    "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8",
    "nine": "9",
}

# Saved contacts: say a NAME instead of 10 digits, e.g.
# "send WhatsApp message to Anisha saying I will be late today".
# Write each name in small letters -> 10-digit WhatsApp number.
# If the speech recogniser keeps hearing a name differently, add that
# spelling as a second key with the same number (see "maam" below).
CONTACTS = {
    "anisha": "9102019918",
    "ambulance": "6206796008",
    # "mom": "9123456780",
    # "maam": "9123456780",
}

# Sent when the user gives a contact but no message text.
DEFAULT_MESSAGE = ("Hello! This message was sent by your Assistive AI "
                   "Voice Assistant.")


# ---------------------------------------------------------------------
# Component 5: Text-to-Speech (Windows SAPI5)
# ---------------------------------------------------------------------
engine = win32com.client.Dispatch("SAPI.SpVoice")


def speak(text):
    """Print the text, then read it aloud so both hearing and seeing
    users can follow the conversation."""
    print(f"Assistant: {text}")
    engine.Speak(text)


# ---------------------------------------------------------------------
# Component 3: Text Generation (Google Gemini API)
# ---------------------------------------------------------------------
def build_gemini_client():
    """Read the API key from the environment variable - the key is never
    hard-coded into this shared file (privacy & safe API use)."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=api_key)
        return client, types
    except Exception as error:
        print(f"Gemini setup failed: {error}")
        return None


def ask_gemini(gemini, question):
    """Ask Gemini for a short, spoken-style answer."""
    client, types = gemini
    try:
        # thinking_level="low" keeps answers quick on Gemini 3 models;
        # older SDK versions without this option fall back to defaults
        try:
            config = types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.6,
                max_output_tokens=200,
                thinking_config=types.ThinkingConfig(thinking_level="low"),
            )
        except (TypeError, AttributeError):
            config = types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.6,
                max_output_tokens=200,
            )
        response = client.models.generate_content(
            model=GEMINI_MODEL, contents=question, config=config,
        )
        answer = (response.text or "").strip()
        return answer or None
    except Exception as error:
        print(f"Gemini error: {error}")
        return None


# ---------------------------------------------------------------------
# Component 1: Speech Recognition (microphone -> text)
# ---------------------------------------------------------------------
def listen_for_command(recognizer, microphone):
    """Listen once and return (text, error_code)."""
    with microphone as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.8)
        print("\nListening... (speak now)")
        try:
            audio = recognizer.listen(
                microphone, timeout=10, phrase_time_limit=20,
            )
        except sr.WaitTimeoutError:
            return None, "no_speech"
    try:
        text = recognizer.recognize_google(audio, language="en-IN")
        print(f"You said: {text}")
        return text.lower(), None
    except sr.UnknownValueError:
        return None, "not_understood"
    except sr.RequestError:
        return None, "service_error"


# ---------------------------------------------------------------------
# Component 4: Text Manipulation (regex) - WhatsApp details
# ---------------------------------------------------------------------
def convert_spoken_digits(text):
    """Replace spoken number words with digits and join spaced single
    digits (e.g. 'nine eight seven...' -> '9876543210') so the regex
    can match a full 10-digit phone number."""
    words = text.split()
    prepared = " ".join(WORD_DIGITS.get(word, word) for word in words)
    return re.sub(r"(?<=\d)[\s\-,]+(?=\d)", "", prepared)


def normalize_number(raw):
    """Keep only the digits and drop a leading 0 or country code, so the
    number is a plain 10-digit mobile number for the wa.me link."""
    digits = re.sub(r"\D", "", str(raw))
    if len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if len(digits) == 12 and digits.startswith(COUNTRY_CODE):
        digits = digits[len(COUNTRY_CODE):]
    return digits


def display_name(name):
    """'anisha' -> 'Anisha'; keeps any other capitalisation as typed."""
    return name[:1].upper() + name[1:] if name.islower() else name


def find_receiver(command):
    """Work out who the message is for and return (label, phone number).

    Order of trust: an exact saved-contact name, then a spoken 10-digit
    number, then a close spelling of a longer contact name. Short names
    are never fuzzy-matched because common words are too similar to them
    (for example 'David' would match a contact called 'dad')."""
    exact = [name for name in CONTACTS
             if re.search(r"(?<![a-z])" + re.escape(name.strip().lower())
                          + r"(?![a-z])", command)]
    if exact:
        name = max(exact, key=len)
        return display_name(name.strip()), normalize_number(CONTACTS[name])

    prepared = convert_spoken_digits(command)
    number_match = re.search(
        r"(?<!\d)(?:0|" + COUNTRY_CODE + r")?([6-9]\d{9})(?!\d)", prepared)
    if number_match:
        # Spoken digit by digit, otherwise the voice reads one huge number
        number = number_match.group(1)
        return " ".join(number), number

    longer_names = [name for name in CONTACTS if len(name.strip()) >= 5]
    for word in set(re.findall(r"[a-z]+", command)):
        close = difflib.get_close_matches(word, longer_names, n=1, cutoff=0.8)
        if close:
            return display_name(close[0].strip()), normalize_number(CONTACTS[close[0]])
    return None, None


def extract_message(command):
    """Return the text that follows 'saying', or a default greeting when
    the user gave no message."""
    match = re.search(r"saying(?: that)?[:, ]+(.+)$", command)
    if not match:
        return DEFAULT_MESSAGE
    message = match.group(1).strip(" .,")
    message = re.sub(r"\bi\b", "I", message)
    return message[:1].upper() + message[1:] or DEFAULT_MESSAGE


# ---------------------------------------------------------------------
# Component 2: Language Understanding (intent routing)
# ---------------------------------------------------------------------
def handle_open_website(command):
    """'open youtube' / 'search for cats on google' etc."""
    search_match = re.search(
        r"search (?:for |about )?(.+?) on (youtube|google|wikipedia)",
        command,
    )
    if search_match:
        topic, site = search_match.group(1).strip(), search_match.group(2)
        webbrowser.open(SEARCH_URLS[site] + quote(topic))
        speak(f"Searching {site} for {topic}.")
        return True

    for name, url in WEBSITES.items():
        if name in command:
            webbrowser.open(url)
            
            speak(f"On your order Anisha mam Opening {name.capitalize()}.")
            return True
    return False


def handle_whatsapp(command):
    """Work out the receiver (saved contact name or spoken 10-digit
    number) and the message body, then open a wa.me link with the text
    pre-filled. The user confirms the send inside WhatsApp."""
    receiver, phone = find_receiver(command)
    if not phone:
        if CONTACTS:
            saved = ", ".join(display_name(name.strip()) for name in CONTACTS)
            example = display_name(next(iter(CONTACTS)).strip())
            speak("I can send WhatsApp messages, but I need a contact name or "
                  f"a ten digit number. Your saved contacts are {saved}. Say, "
                  f"for example: send WhatsApp message to {example} saying I "
                  "will be late today.")
        else:
            speak("I can send WhatsApp messages, but no contacts are saved "
                  "yet. Say the ten digit number, for example: send WhatsApp "
                  "message to nine eight seven six five four three two one "
                  "zero saying I will be late today.")
        return

    message = extract_message(command)
    url = f"https://wa.me/{COUNTRY_CODE}{phone}?text={quote(message)}"
    webbrowser.open(url)
    speak(f"Opening WhatsApp for your message to {receiver}. The message is: "
          f"{message} Confirm in the browser to send it.")


def communication_mode():
    """Type-to-speak aid for users with speech impairments."""
    speak("Communication mode started. Type a number from one to seven for "
          "a quick phrase, or type your own words and press Enter. "
          "Type exit to go back.")
    while True:
        try:
            typed = input("You (type): ").strip()
        except (KeyboardInterrupt, EOFError):
            speak("Closing communication mode.")
            return
        if typed.lower() in ("exit", "quit", "back", "stop"):
            speak("Closing communication mode.")
            return
        if typed.isdigit() and 1 <= int(typed) <= len(QUICK_PHRASES):
            text = QUICK_PHRASES[int(typed) - 1]
        elif typed:
            text = typed
        else:
            continue
        speak(text)


def is_open_command(command):
    """True for 'open WhatsApp', 'show WhatsApp web' and similar."""
    return bool(re.match(
        r"(?:please )?(?:can you |could you )?(?:open|go to|show) ", command))


def is_exit_command(command):
    """True only when the user really wants to close the assistant. A
    sentence that starts with a question word ("how do I stop a
    nosebleed") is a question and must be answered, not exited."""
    if not re.search(r"\b(?:" + "|".join(EXIT_WORDS) + r")\b", command):
        return False
    if len(command.split()) <= 4:
        return True
    core = re.sub(
        r"^(?:(?:please|ok|okay|now|kindly|so)\s+|(?:can|could|would) you\s+)*",
        "", command)
    return not re.match(
        r"(?:how|what|why|when|where|who|which|should|is|are|do|does|did|"
        r"tell|explain|describe|define)\b", core)


def route_command(command, gemini):
    """Decide what the user wants and run the matching action."""
    if "communication mode" in command or "type to speak" in command:
        communication_mode()
        return True

    # Messaging is handled before the exit check, so a message such as
    # "...saying bye for now" is sent instead of closing the assistant.
    if ("whatsapp" in command and ("saying" in command
                                   or not is_open_command(command))) or (
            "send" in command and "message" in command):
        handle_whatsapp(command)
        return True

    if is_exit_command(command):
        speak(FAREWELL)
        return False

    if handle_open_website(command):
        return True

    # Anything else is a general question -> Gemini
    if gemini is None:
        speak("I cannot answer questions right now because the Gemini API "
              "key is missing. I can still open websites, send WhatsApp "
              "messages, and read your typed text.")
        return True
    speak("Let me think about that.")
    answer = ask_gemini(gemini, command)
    if answer:
        speak(answer)
    else:
        speak("Sorry, I could not get an answer for that. Please try again.")
    return True


# ---------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------
def main():
    print("=" * 60)
    print(" AI VOICE ASSISTANT FOR PEOPLE WITH DISABILITIES")
    print(" CBSE AI (843) Project 3  |  say 'exit' or 'stop' to quit")
    print("=" * 60)

    gemini = build_gemini_client()
    if gemini is None:
        print("WARNING: GEMINI_API_KEY not set - Q&A disabled. "
              "All other commands still work.")

    recognizer = sr.Recognizer()
    # Testing refinement: slower speakers can pause mid-sentence.
    recognizer.pause_threshold = PAUSE_THRESHOLD
    recognizer.dynamic_energy_threshold = True

    try:
        microphone = sr.Microphone()
    except Exception as error:
        print(f"Microphone error: {error}")
        print("Check that a mic is connected and Windows microphone "
              "privacy allows desktop apps.")
        return

    speak(GREETING)
    while True:
        command, error_code = listen_for_command(recognizer, microphone)
        if error_code == "no_speech":
            speak("Sorry, I did not hear anything. Please try again.")
            continue
        if error_code == "not_understood":
            speak("Sorry, I could not understand that. Please say it again.")
            continue
        if error_code == "service_error":
            speak("The speech service is not reachable. Please check your "
                  "internet connection.")
            continue
        try:
            if not route_command(command, gemini):
                break
        except KeyboardInterrupt:
            speak(FAREWELL)
            break


if __name__ == "__main__":
    main()

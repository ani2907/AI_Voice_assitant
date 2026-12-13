"""
Microphone + Speech Recognition sanity check (run this BEFORE assistant.py).
If this script prints what you said, the assistant will be able to hear you.
"""

import speech_recognition as sr


def main():
    print("Available microphones:")
    for index, name in enumerate(sr.Microphone.list_microphone_names()):
        print(f"  [{index}] {name}")

    recognizer = sr.Recognizer()
    recognizer.pause_threshold = 1.2
    with sr.Microphone() as source:
        print("\nAdjusting for ambient noise (stay quiet for a second)...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        print("Say something like: open Wikipedia")
        audio = recognizer.listen(source, timeout=10, phrase_time_limit=10)

    try:
        text = recognizer.recognize_google(audio, language="en-IN")
        print(f"\nSUCCESS - you said: {text}")
    except sr.UnknownValueError:
        print("\nMic captured audio but speech was not understood. "
              "Speak louder and closer to the mic.")
    except sr.RequestError as error:
        print(f"\nSpeech service error (internet needed): {error}")


if __name__ == "__main__":
    main()

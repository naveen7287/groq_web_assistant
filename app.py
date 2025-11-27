# app.py — Stable Groq Assistant (Final)
import os
import time
import webbrowser
import requests
from groq import Groq

# Optional audio libraries
try:
    import speech_recognition as sr
    HAVE_SR = True
except:
    HAVE_SR = False

try:
    import pyttsx3
    HAVE_TTS = True
except:
    HAVE_TTS = False


# ---------------------------
# 🔑 LOAD GROQ API KEY
# ---------------------------
API_KEY = os.environ.get("GROQ_API_KEY")
if not API_KEY:
    raise RuntimeError("❗ Please set GROQ_API_KEY before running.")


# ---------------------------
# 🌐 FETCH MODEL LIST
# ---------------------------
def get_available_models():
    try:
        resp = requests.get(
            "https://api.groq.com/openai/v1/models",
            headers={"Authorization": f"Bearer {API_KEY}"}
        )
        data = resp.json()
        models = [m["id"] for m in data["data"]]
        return models
    except:
        return []


# ---------------------------
# 🤖 PICK BEST MODEL
# ---------------------------
def auto_select_model():
    preferred_order = [
        "llama-3.3", "llama-3.2", "llama-3.1",
        "llama3", "llama", "gemma", "mixtral"
    ]

    models = get_available_models()

    for pref in preferred_order:
        for m in models:
            if pref in m.lower():
                print(f"Selected model: {m}")
                return m

    # fallback
    if models:
        print(f"Fallback model: {models[0]}")
        return models[0]

    return None


MODEL = auto_select_model()

client = Groq(api_key=API_KEY)


# ---------------------------
# 🔊 Text-To-Speech
# ---------------------------
def speak(text):
    if HAVE_TTS:
        try:
            engine = pyttsx3.init()
            engine.say(text)
            engine.runAndWait()
        except:
            print("[TTS ERROR] Could not speak.")
    else:
        print("[TTS DISABLED]", text)


# ---------------------------
# 🧠 Model Response
# ---------------------------
def reply(prompt):
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": prompt}
            ]
        )

        # NEW RESPONSE FORMAT (Groq)
        return response.choices[0].message.content

    except Exception as e:
        return f"Error: {e}"


# ---------------------------
# 🎤 LISTEN (VOICE)
# ---------------------------
def listen():
    if not HAVE_SR:
        return ""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=10)
            return r.recognize_google(audio)
        except:
            return ""


# ---------------------------
# 🏁 MAIN LOOP
# ---------------------------
def main():
    print("=== Groq Smart Assistant ===")
    mode = input("Mode [voice/text]: ").strip().lower()

    if mode == "voice" and not HAVE_SR:
        print("Microphone unavailable — switching to text mode.")
        mode = "text"

    while True:
        if mode == "voice":
            text = listen()
            print(f"You said: {text}")
        else:
            text = input("You: ")

        if not text:
            continue

        if text.lower() in ["bye", "exit", "quit"]:
            speak("Goodbye!")
            break

        if "open youtube" in text.lower():
            webbrowser.open("https://www.youtube.com")
            speak("Opening YouTube")
            continue

        if "open google" in text.lower():
            webbrowser.open("https://www.google.com")
            speak("Opening Google")
            continue

        answer = reply(text)
        print("Assistant:", answer)
        speak(answer)


if __name__ == "__main__":
    main()

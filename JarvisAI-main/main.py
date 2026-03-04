import datetime
import os
import platform
import subprocess
import webbrowser

import speech_recognition as sr
from openai import AuthenticationError, OpenAI

from config import get_api_key

chat_history = []
client = None


def read_api_key():
    return get_api_key()


def get_client():
    global client
    if client is not None:
        return client

    key = read_api_key()
    if not key:
        return None

    client = OpenAI(api_key=key)
    return client


def sanitize_filename(name):
    invalid = '<>:"/\\|?*'
    cleaned = "".join("_" if ch in invalid else ch for ch in name).strip()
    return cleaned[:80] or "prompt_output"


def chat(query):
    global chat_history
    chat_history.append({"role": "user", "content": query})
    active_client = get_client()
    if active_client is None:
        answer = "OPENAI_API_KEY is not set. Please set your API key and try again."
        say(answer)
        chat_history.append({"role": "assistant", "content": answer})
        return answer

    try:
        response = active_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=chat_history,
            temperature=0.7,
            max_tokens=256,
        )
        answer = response.choices[0].message.content
    except AuthenticationError:
        answer = (
            "OpenAI authentication failed. Check OPENAI_API_KEY, remove quotes/spaces, "
            "then restart Jarvis."
        )
    except Exception as e:
        answer = f"OpenAI error: {e}"

    say(answer)
    chat_history.append({"role": "assistant", "content": answer})
    return answer


def ai(prompt):
    text = f"OpenAI response for Prompt: {prompt}\n*************************\n\n"
    active_client = get_client()
    if active_client is None:
        text += "OPENAI_API_KEY is not set. Please set your API key and try again."
        if not os.path.exists("Openai"):
            os.mkdir("Openai")
        file_name = sanitize_filename(prompt) + ".txt"
        with open(os.path.join("Openai", file_name), "w", encoding="utf-8") as f:
            f.write(text)
        return

    try:
        response = active_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=256,
        )
        text += response.choices[0].message.content or ""
    except AuthenticationError:
        text += (
            "OpenAI authentication failed. Check OPENAI_API_KEY, remove quotes/spaces, "
            "then restart Jarvis."
        )
    except Exception as e:
        text += f"OpenAI error: {e}"

    if not os.path.exists("Openai"):
        os.mkdir("Openai")

    file_name = sanitize_filename(prompt) + ".txt"
    with open(os.path.join("Openai", file_name), "w", encoding="utf-8") as f:
        f.write(text)


def say(text):
    text = str(text).strip()
    if not text:
        return

    if platform.system() == "Windows":
        escaped = text.replace("'", "''")
        command = (
            "Add-Type -AssemblyName System.Speech; "
            "$speak = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            f"$speak.Speak('{escaped}')"
        )
        try:
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", command],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except Exception:
            print(text)
    elif platform.system() == "Darwin":
        os.system(f'say "{text}"')
    else:
        print(text)


def take_command():
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            # Short timeout prevents blocking forever when there is no input.
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
    except sr.WaitTimeoutError:
        return ""
    except KeyboardInterrupt:
        raise
    except Exception as e:
        print(f"Microphone error: {e}")
        return ""

    try:
        print("Recognizing...")
        query = recognizer.recognize_google(audio, language="en-in")
        print(f"User said: {query}")
        return query
    except KeyboardInterrupt:
        raise
    except Exception:
        return ""


if __name__ == "__main__":
    print("Welcome to Jarvis AI")
    say("Jarvis AI")
    try:
        while True:
            print("Listening...")
            query = take_command().strip()
            if not query:
                continue

            lower_query = query.lower()
            sites = [
                ["youtube", "https://www.youtube.com"],
                ["wikipedia", "https://www.wikipedia.com"],
                ["google", "https://www.google.com"],
            ]
            for site in sites:
                if f"open {site[0]}" in lower_query:
                    say(f"Opening {site[0]} sir...")
                    webbrowser.open(site[1])

            if "open music" in lower_query:
                say("Music path is not configured yet.")
            elif "the time" in lower_query:
                hour = datetime.datetime.now().strftime("%H")
                minute = datetime.datetime.now().strftime("%M")
                say(f"Sir time is {hour} bajke {minute} minutes")
            elif "open facetime" in lower_query:
                say("FaceTime is only available on macOS.")
            elif "open pass" in lower_query:
                say("Pass app shortcut is not configured on this system.")
            elif "using artificial intelligence" in lower_query:
                ai(prompt=query)
            elif "jarvis quit" in lower_query:
                raise SystemExit
            elif "reset chat" in lower_query:
                chat_history = []
            else:
                print("Chatting...")
                chat(query)
    except KeyboardInterrupt:
        print("\nJarvis stopped by user.")

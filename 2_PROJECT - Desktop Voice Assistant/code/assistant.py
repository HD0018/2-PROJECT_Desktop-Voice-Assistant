import tkinter as tk
from tkinter import scrolledtext
import pyttsx3
import datetime
import webbrowser
import wikipedia
import os
import pywhatkit
import openai
import sounddevice as sd
import speech_recognition as sr
import cv2

# 🔑 API key
openai.api_key = "Enter Your Api"

engine = pyttsx3.init()

def speak(text):
    engine.say(text)
    engine.runAndWait()

def update_text(text):
    text_area.insert(tk.END, text + "\n")
    text_area.yview(tk.END)

# 🎤 Voice
def take_voice():
    r = sr.Recognizer()
    duration = 5

    try:
        device_info = sd.query_devices(9, 'input')
        samplerate = int(device_info['default_samplerate'])

        recording = sd.rec(int(duration * samplerate),
                           samplerate=samplerate,
                           channels=1,
                           device=9)
        sd.wait()

        audio_data = sr.AudioData(recording.tobytes(), samplerate, 2)
        command = r.recognize_google(audio_data)

        update_text("You (Voice): " + command)
        return command.lower()

    except:
        update_text("Voice not recognized")
        return "None"

# ⌨️ Text
def take_text():
    command = entry_box.get()
    entry_box.delete(0, tk.END)

    if command == "":
        return "None"

    update_text("You (Text): " + command)
    return command.lower()

# 🤖 AI
def ask_ai(prompt):
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}]
        )
        return response['choices'][0]['message']['content']
    except:
        return "AI error"

# 🧠 Logic
def process(command):
    if command == "None":
        return

    if 'open youtube' in command:
        webbrowser.open("https://youtube.com")
        speak("Opening YouTube")

    elif 'open google' in command:
        webbrowser.open("https://google.com")
        speak("Opening Google")

    elif 'time' in command:
        t = datetime.datetime.now().strftime("%H:%M:%S")
        speak(t)
        update_text("Time: " + t)

    elif 'play song' in command:
        song = command.replace("play song", "")
        pywhatkit.playonyt(song)
        speak("Playing " + song)

    elif 'exit' in command:
        speak("Goodbye")
        root.destroy()

    else:
        response = ask_ai(command)
        speak(response)
        update_text("Assistant: " + response)

# ▶️ Buttons
def voice_btn():
    process(take_voice())

def text_btn():
    process(take_text())

# 🧑 Face Detection Login (OpenCV)
def face_login():
    cap = cv2.VideoCapture(0)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )

    while True:
        ret, frame = cap.read()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            cap.release()
            cv2.destroyAllWindows()
            speak("Face detected. Access granted")
            return True

        cv2.imshow("Face Login - Press Q to quit", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    return False

# 🖥️ GUI
def start_app():
    if not face_login():
        return

    global root, text_area, entry_box

    root = tk.Tk()
    root.title("Jarvis Assistant")
    root.geometry("550x600")
    root.configure(bg="#1e1e1e")

    label = tk.Label(root, text="JARVIS ASSISTANT", font=("Arial", 16),
                     bg="#1e1e1e", fg="white")
    label.pack(pady=10)

    text_area = scrolledtext.ScrolledText(root, width=60, height=20,
                                          bg="black", fg="lime")
    text_area.pack(pady=10)

    entry_box = tk.Entry(root, width=40, font=("Arial", 12))
    entry_box.pack(pady=5)

    tk.Button(root, text="🎤 Voice", command=voice_btn,
              bg="blue", fg="white").pack(pady=5)

    tk.Button(root, text="⌨️ Text", command=text_btn,
              bg="green", fg="white").pack(pady=5)

    root.mainloop()

# 🚀 Start
start_app()
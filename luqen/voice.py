"""Optional local voice helpers. Install extras and download speech models separately."""
def speak(text):
    try:
        import pyttsx3
    except ImportError as exc:
        raise RuntimeError("Install pyttsx3 to enable local text-to-speech.") from exc
    engine=pyttsx3.init(); engine.say(str(text)); engine.runAndWait()
def listen(seconds=6):
    try:
        import speech_recognition as sr
    except ImportError as exc:
        raise RuntimeError("Install SpeechRecognition and PyAudio to enable microphone input.") from exc
    recognizer=sr.Recognizer()
    with sr.Microphone() as source:
        audio=recognizer.listen(source,timeout=5,phrase_time_limit=seconds)
    try: return recognizer.recognize_google(audio)
    except sr.UnknownValueError: return ""

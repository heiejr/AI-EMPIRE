"""Optional offline voice I/O: pyttsx3 TTS and Vosk speech recognition."""
import os\nfrom .providers import load_env\nload_env()
def speak(text):
    try: import pyttsx3
    except ImportError as exc: raise RuntimeError("Install pyttsx3 for local text-to-speech.") from exc
    engine=pyttsx3.init(); engine.say(str(text)); engine.runAndWait()
def listen(seconds=8):
    model_path=os.getenv("LUQEN_VOSK_MODEL","")
    if not model_path: raise RuntimeError("Set LUQEN_VOSK_MODEL to a downloaded Vosk model directory.")
    try:
        import pyaudio,json
        from vosk import Model,KaldiRecognizer
    except ImportError as exc: raise RuntimeError("Install vosk and PyAudio for offline speech recognition.") from exc
    audio=pyaudio.PyAudio()
    stream=audio.open(format=pyaudio.paInt16,channels=1,rate=16000,input=True,frames_per_buffer=8000)
    recognizer=KaldiRecognizer(Model(model_path),16000)
    try:
        for _ in range(max(1,int(seconds)*2)):
            data=stream.read(4000,exception_on_overflow=False)
            if recognizer.AcceptWaveform(data):
                result=json.loads(recognizer.Result())
                if result.get("text"): return result["text"]
        return json.loads(recognizer.FinalResult()).get("text","")
    finally:
        stream.stop_stream(); stream.close(); audio.terminate()

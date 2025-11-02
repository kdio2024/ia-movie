import speech_recognition as sr
import pyttsx3
import time

class VoiceAssistant:
    def __init__(self, pause_threshold=5):
        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = pause_threshold  # segundos de silencio para terminar frase
        self.tts_engine = pyttsx3.init()
        self.active = False  # bandera controlada desde main/GUI

    def set_pause_threshold(self, seconds: float):
        self.recognizer.pause_threshold = seconds

    def speak(self, text: str):
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception:
            # no bloquear por fallos en TTS
            pass

    def listen_forever(self, on_result=None):
        """
        Escucha en bucle comprobando self.active con frecuencia.
        Usa timeout corto en listen() para poder salir rápido cuando active=False,
        y llama on_result(query) por cada transcripción.
        """
        try:
            with sr.Microphone() as source:
                try:
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                except Exception:
                    pass

                while self.active:
                    print("Listening... (esperando que hables)")
                    try:
                        # timeout=1 permite salir del bloque cuando self.active pasa a False
                        audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=None)
                    except sr.WaitTimeoutError:
                        # no llegó voz en 1s, revisar self.active y seguir
                        continue
                    except Exception:
                        time.sleep(0.2)
                        continue

                    try:
                        query = self.recognizer.recognize_google(audio)
                    except sr.UnknownValueError:
                        query = ""
                    except sr.RequestError:
                        query = ""

                    if query:
                        if on_result:
                            try:
                                on_result(query)
                            except Exception:
                                pass
                    else:
                        print("No se entendió nada.")
        except Exception:
            # fallo al abrir micrófono o portaudio: salir silenciosamente
            return

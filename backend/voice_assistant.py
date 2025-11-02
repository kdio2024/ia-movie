import os
import queue
import threading
import time
import json
from vosk import Model, KaldiRecognizer
import sounddevice as sd

class VoiceAssistant:
    def __init__(self, model_path="models/vosk-model-small-en-us-0.15", device=15):
        device_info = sd.query_devices(device)
        self.sample_rate = int(device_info['default_samplerate'])
        self.device = device
        self.active = False
        
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Vosk model not found at {model_path}")
        self.model = Model(model_path)

    def listen_forever(self, on_result=None, speaking_event=None, blocksize=4000):
        q = queue.Queue()

        def sd_callback(indata, frames, time_info, status):
            q.put(bytes(indata))

        try:
            with sd.RawInputStream(samplerate=self.sample_rate, blocksize=blocksize,
                                dtype='int16', channels=1, callback=sd_callback,
                                device=self.device):
                rec = KaldiRecognizer(self.model, self.sample_rate)
                rec.SetWords(False)

                while self.active:
                    # Esperar si TTS está hablando
                    if speaking_event is not None and speaking_event.is_set():
                        time.sleep(0.1)  # dar tiempo al TTS
                        try:
                            while True:
                                q.get_nowait()  # limpiar buffer
                        except queue.Empty:
                            pass
                        continue
                    
                    try:
                        data = q.get(timeout=1)
                    except queue.Empty:
                        continue

                    if rec.AcceptWaveform(data):
                        res = json.loads(rec.Result())
                        text = res.get("text", "").strip()
                        if text and on_result:
                            try:
                                on_result(text)
                                # Esperar explícitamente que termine de hablar
                                while speaking_event and speaking_event.is_set():
                                    time.sleep(0.1)
                            except Exception:
                                pass
        except Exception as e:
            print(f"Error en listen_forever: {e}")
            return

import vosk
import sounddevice as sd
import json
import queue

# Primero detectar tasas soportadas
device_info = sd.query_devices(15)  # 15 es tu Microphone Array WASAPI
print("Información del dispositivo:")
print(device_info)
SAMPLE_RATE = int(device_info['default_samplerate'])  # usar tasa por defecto del dispositivo
print(f"\nUsando sample rate: {SAMPLE_RATE}")

# Configuración
MODEL_PATH = "models/vosk-model-small-en-us-0.15"
DEVICE = 15  # Tu Microphone Array (Realtek) WASAPI

# Inicializar
print("\nCargando modelo Vosk...")
model = vosk.Model(MODEL_PATH)
q = queue.Queue()

def callback(indata, frames, time, status):
    q.put(bytes(indata))

print("\nPrueba de reconocimiento de voz:")
print("1. Habla algo")
print("2. Presiona Ctrl+C para terminar")

# Iniciar reconocimiento
with sd.RawInputStream(samplerate=SAMPLE_RATE, blocksize=8000, device=DEVICE,
                      dtype='int16', channels=1, callback=callback):
    rec = vosk.KaldiRecognizer(model, SAMPLE_RATE)
    
    while True:
        data = q.get()
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            text = result.get("text", "").strip()
            if text:
                print("\nReconocido:", text)
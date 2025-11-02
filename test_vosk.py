import vosk
import sounddevice as sd

print("Vosk importado correctamente")
print("\nDispositivos de audio disponibles:")
print(sd.query_devices())

# Verificar que podemos crear un recognizer (fallará si Vosk no está bien instalado)
try:
    dummy_model = vosk.Model.create()
    print("\nVosk funciona correctamente")
except Exception as e:
    print("\nError al crear modelo:", e)
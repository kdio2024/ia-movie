from backend.movie_player import MoviePlayer
from backend.voice_assistant import VoiceAssistant
from backend.subtitle_manager import SubtitleManager
import threading
import queue
import time
import traceback
import pyttsx3

# Rutas de recursos
movie_path = "resources/movie.mp4"
srt_path = "resources/movie.srt"

# Inicializar player, subtítulos y asistente
player = MoviePlayer(movie_path)
subs = SubtitleManager(srt_path)
voice = VoiceAssistant(model_path="models/vosk-model-small-en-us-0.15", device=15)  # Cambio aquí
voice.active = False  # inicio inactivo

# Cola y evento para TTS
tts_queue = queue.Queue()
tts_speaking = threading.Event()

def speak_text(text):
    """Función que crea un nuevo engine para cada frase"""
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 170)
        engine.setProperty('volume', 0.9)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception as e:
        print(f"Error TTS: {e}")

def tts_worker():
    """Worker que procesa la cola de texto usando engines fresh"""
    while True:
        try:
            text = tts_queue.get()
            if text is None:  # señal de terminar
                break
            
            tts_speaking.set()
            try:
                speak_text(text)
            finally:
                tts_speaking.clear()
                tts_queue.task_done()
        except Exception as e:
            print(f"Error en worker TTS: {e}")
            time.sleep(0.1)

# Iniciar worker TTS
tts_thread = threading.Thread(target=tts_worker, daemon=True)
tts_thread.start()

def on_transcription(text):
    """Callback que recibe la transcripción y la encola para TTS"""
    try:
        print("Transcripción:", text)
        tts_queue.put(text)  # Encolar para que el worker lo hable
    except Exception as e:
        print(f"Error al encolar texto: {e}")

# Mostrar subtítulos mientras está en modo listening (usa el tiempo en ms al pausar)
def subtitle_thread(pause_time_ms):
    last_shown = None
    while voice.active:
        try:
            if pause_time_ms is None:
                subtitle = None
            else:
                subtitle = subs.get_subtitle(pause_time_ms)
            if subtitle and subtitle != last_shown:
                print("Subtítulo actual:", subtitle)
                last_shown = subtitle
        except Exception:
            traceback.print_exc()
        time.sleep(0.5)

# Flujo: bucle que permite pausar/escuchar/reanudar indefinidamente
try:
    player.play()
    print("Película en reproducción...")
except Exception:
    traceback.print_exc()

try:
    while True:
        cmd = input("\nPresiona Enter para pausar y activar la escucha (escribe 'q' y Enter para salir): ")
        if cmd.strip().lower() == 'q':
            break

        # Pausar y obtener tiempo actual en ms
        pause_time_ms = None
        try:
            player.pause()
            time.sleep(0.05)
            if hasattr(player, "player"):
                try:
                    t = player.player.get_time()
                    if t is not None and t >= 0:
                        pause_time_ms = t
                except Exception:
                    pause_time_ms = None
        except Exception:
            traceback.print_exc()

        print("Película pausada. Modo listening activo...")

        # activar asistente y levantar hilos con nuevos parámetros
        voice.active = True
        t_voice = threading.Thread(
            target=voice.listen_forever,
            kwargs={
                'on_result': on_transcription,
                'speaking_event': tts_speaking,
                'blocksize': 4000
            }
        )
        t_subs = threading.Thread(target=subtitle_thread, args=(pause_time_ms,))
        t_voice.start()
        t_subs.start()

        # botón mágico para reanudar: al pulsar Enter se desactiva la escucha
        input("Presiona Enter para reanudar la película y detener la escucha...")
        voice.active = False

        # esperar que terminen los hilos; gracias al timeout en listen() deberían salir rápido
        t_voice.join(timeout=6)
        t_subs.join(timeout=2)

        # si el hilo de escucha sigue vivo por alguna razón, recrear assistant
        if t_voice.is_alive():
            print("Warning: el hilo de escucha no terminó a tiempo. Esperando 2s más...")
            t_voice.join(timeout=2)
            if t_voice.is_alive():
                print("Forzando recreación del VoiceAssistant para liberar recursos de audio.")
                try:
                    voice.active = False
                except Exception:
                    pass
                voice = VoiceAssistant(pause_threshold=5)

        # pequeño retardo para liberar recursos de audio antes
            traceback.print_exc()

except KeyboardInterrupt:
    print("\nInterrumpido por el usuario, cerrando...")

# limpieza final
try:
    voice.active = False
    tts_queue.put(None)  # Señal para terminar el worker
    tts_thread.join(timeout=3)
    player.stop()
except Exception:
    traceback.print_exc()
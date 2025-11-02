# ...existing code...
from backend.movie_player import MoviePlayer
from backend.voice_assistant import VoiceAssistant
from backend.subtitle_manager import SubtitleManager
import threading
import time
import traceback
import queue

# Rutas de recursos
movie_path = "resources/movie.mp4"
srt_path = "resources/movie.srt"

# Inicializar player, subtítulos y asistente
player = MoviePlayer(movie_path)
subs = SubtitleManager(srt_path)
voice = VoiceAssistant(pause_threshold=5)
voice.active = False  # inicio inactivo

# Cola y evento para TTS
tts_queue = queue.Queue()
tts_speaking = threading.Event()

def tts_worker():
    """Worker dedicado para pyttsx3: inicializa engine aquí y procesa la cola."""
    import pyttsx3
    engine = pyttsx3.init()
    try:
        engine.setProperty('rate', 170)
    except Exception:
        pass
    while True:
        text = tts_queue.get()
        if text is None:
            tts_queue.task_done()
            break
        try:
            tts_speaking.set()
            engine.say(text)
            engine.runAndWait()
        except Exception:
            pass
        finally:
            tts_speaking.clear()
            tts_queue.task_done()

# lanzar hilo TTS (daemon para que no bloquee cierre)
tts_thread = threading.Thread(target=tts_worker, daemon=True)
tts_thread.start()

# función callback para recibir transcripción, mostrarla en consola y encolar TTS
def on_transcription(text):
    try:
        print("Transcripción:", text)
        tts_queue.put(text)
    except Exception:
        traceback.print_exc()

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

        # activar asistente y levantar hilos (listen_forever debe aceptar on_result)
        voice.active = True
        t_voice = threading.Thread(target=voice.listen_forever, kwargs={'on_result': on_transcription})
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

        # pequeño retardo para liberar recursos de audio antes de poder volver a abrir el mic
        time.sleep(0.3)

        # se reanuda la película en el codigo principal
        try:
            player.play()
            print("Película reanudada.")
        except Exception:
            traceback.print_exc()

except KeyboardInterrupt:
    print("\nInterrumpido por el usuario, cerrando...")

# limpieza final
try:
    voice.active = False
    # detener worker de TTS
    tts_queue.put(None)
    tts_thread.join(timeout=3)
    player.stop()
except Exception:
    traceback.print_exc()
# ...existing code...
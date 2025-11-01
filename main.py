from backend.movie_player import MoviePlayer
from backend.subtitle_manager import SubtitleManager
from backend.voice_assistant import VoiceAssistant

# Example usage (without GUI yet)
if __name__ == "__main__":
    movie = MoviePlayer("resources/movie.mp4")
    subs = SubtitleManager("resources/movie.srt")
    voice = VoiceAssistant()

    movie.play()
    input("Press Enter to pause and get subtitle...")
    movie.pause()
    current_time = movie.get_time()
    subtitle = subs.get_subtitle_at(current_time)
    voice.speak(f"Current subtitle: {subtitle}")

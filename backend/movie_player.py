import vlc

class MoviePlayer:
    def __init__(self, movie_path):
        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new()
        media = self.instance.media_new(movie_path)
        self.player.set_media(media)

    def play(self):
        self.player.play()
    
    def pause(self):
        self.player.pause()
    
    def stop(self):
        self.player.stop()
    
    def get_time(self):
        return self.player.get_time()  # milliseconds
    
    def set_time(self, ms_time):
        self.player.set_time(ms_time)

import pysrt

class SubtitleManager:
    def __init__(self, srt_path):
        self.subs = pysrt.open(srt_path)
    
    def get_subtitle_at(self, ms_time):
        seconds = ms_time / 1000.0
        for sub in self.subs:
            start = sub.start.hours*3600 + sub.start.minutes*60 + sub.start.seconds + sub.start.milliseconds/1000
            end = sub.end.hours*3600 + sub.end.minutes*60 + sub.end.seconds + sub.end.milliseconds/1000
            if start <= seconds <= end:
                return sub.text
        return "No subtitle at this moment."

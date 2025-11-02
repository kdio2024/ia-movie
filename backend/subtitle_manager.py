import pysrt

class SubtitleManager:
    def __init__(self, srt_path):
        # Cargar subtítulos desde el archivo SRT
        self.subs = pysrt.open(srt_path)

    def get_subtitle(self, current_time_ms):
        """
        Devuelve el subtítulo actual según el tiempo en milisegundos.
        :param current_time_ms: tiempo actual de la película en ms
        :return: texto del subtítulo o None si no hay
        """
        current_time_s = current_time_ms / 1000  # convertir a segundos
        for sub in self.subs:
            start = sub.start.ordinal / 1000
            end = sub.end.ordinal / 1000
            if start <= current_time_s <= end:
                return sub.text
        return None


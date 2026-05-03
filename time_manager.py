
import time


class TimeManager:
    def __init__(self):
        self.start_time = time.time()
        self.paused_time = 0.0
        self.is_paused = False
        self.last_frame_time = time.time()
        self.delta_time = 0.0
    
    def update(self):
        current_time = time.time()
        if not self.is_paused:
            self.delta_time = current_time - self.last_frame_time
        else:
            self.delta_time = 0.0
        self.last_frame_time = current_time
        return self.delta_time
    
    def get_elapsed_time(self):
        if self.is_paused:
            return self.paused_time
        return time.time() - self.start_time
    
    def pause(self):
        if not self.is_paused:
            self.is_paused = True
            self.paused_time = time.time() - self.start_time
    
    def resume(self):
        if self.is_paused:
            self.is_paused = False
            self.start_time = time.time() - self.paused_time
    
    def toggle_pause(self):
        if self.is_paused:
            self.resume()
        else:
            self.pause()
    
    def get_formatted_time(self, seconds=None):
        if seconds is None:
            seconds = self.get_elapsed_time()
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes:02d}:{secs:02d}"
    
    def get_delta_time(self):
        return self.delta_time
    
    def format_time_left(self, remaining_seconds):
        if remaining_seconds <= 0:
            return "00:00"
        minutes = int(remaining_seconds // 60)
        secs = int(remaining_seconds % 60)
        if minutes > 0:
            return f"{minutes:02d}:{secs:02d}"
        else:
            return f"{secs:02d}s"

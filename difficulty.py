
from config import (
    DIFFICULTY_INCREASE_INTERVAL,
    DIFFICULTY_SPAWN_RATE_DECREASE,
    DIFFICULTY_DISTANCE_INCREASE,
    DIFFICULTY_TIME_DECREASE,
    ORDER_SPAWN_INTERVAL_BASE
)


class DifficultyManager:
    def __init__(self):
        self.difficulty_level = 0
        self.time_since_last_increase = 0.0
        
        self.base_spawn_interval = ORDER_SPAWN_INTERVAL_BASE
        self.spawn_rate_decrease = DIFFICULTY_SPAWN_RATE_DECREASE
        self.distance_increase = DIFFICULTY_DISTANCE_INCREASE
        self.time_decrease = DIFFICULTY_TIME_DECREASE
        self.increase_interval = DIFFICULTY_INCREASE_INTERVAL
        
        self.max_difficulty_level = 10
        self.min_spawn_interval = 1.0
    
    def update(self, delta_time):
        self.time_since_last_increase += delta_time
        
        if self.time_since_last_increase >= self.increase_interval:
            self.time_since_last_increase = 0.0
            self.increase_difficulty()
    
    def increase_difficulty(self):
        if self.difficulty_level < self.max_difficulty_level:
            self.difficulty_level += 1
            return True
        return False
    
    def get_difficulty_level(self):
        return self.difficulty_level
    
    def get_spawn_interval(self):
        spawn_interval = self.base_spawn_interval - (self.difficulty_level * self.spawn_rate_decrease)
        return max(self.min_spawn_interval, spawn_interval)
    
    def get_distance_increase(self):
        return self.difficulty_level * self.distance_increase
    
    def get_order_time_modifier(self):
        time_reduction = self.difficulty_level * 0.05
        return max(0.5, 1.0 - time_reduction)
    
    def get_difficulty_info(self):
        return {
            "level": self.difficulty_level,
            "spawn_interval": self.get_spawn_interval(),
            "distance_increase": self.get_distance_increase(),
            "time_modifier": self.get_order_time_modifier(),
            "time_to_next_increase": self.increase_interval - self.time_since_last_increase
        }
    
    def reset(self):
        self.difficulty_level = 0
        self.time_since_last_increase = 0.0

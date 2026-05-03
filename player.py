
import pygame
from pygame.locals import *
from config import (
    PLAYER_SPEED_BASE, PLAYER_MAX_ORDERS_BASE, PLAYER_SIZE, PLAYER_COLOR,
    MAP_WIDTH, MAP_HEIGHT, UPGRADE_SPEED_INCREMENT, UPGRADE_MAX_ORDERS_INCREMENT
)
from font_manager import get_font


class Player:
    def __init__(self):
        self.x = MAP_WIDTH // 2
        self.y = MAP_HEIGHT // 2
        self.size = PLAYER_SIZE
        self.color = PLAYER_COLOR
        
        self.base_speed = PLAYER_SPEED_BASE
        self.speed = self.base_speed
        self.max_orders = PLAYER_MAX_ORDERS_BASE
        self.current_orders = []
        
        self.upgrade_levels = {
            "speed": 0,
            "max_orders": 0,
            "time_buffer": 0
        }
        
    def move(self, dx, dy, delta_time, slow_factor=1.0):
        move_speed = self.speed * slow_factor
        
        if dx != 0 and dy != 0:
            move_speed *= 0.707
        
        self.x += dx * move_speed * delta_time * 60
        self.y += dy * move_speed * delta_time * 60
        
        self.x = max(self.size // 2, min(MAP_WIDTH - self.size // 2, self.x))
        self.y = max(self.size // 2, min(MAP_HEIGHT - self.size // 2, self.y))
    
    def can_take_order(self):
        return len(self.current_orders) < self.max_orders
    
    def take_order(self, order):
        if self.can_take_order():
            self.current_orders.append(order)
            return True
        return False
    
    def remove_order(self, order):
        if order in self.current_orders:
            self.current_orders.remove(order)
            return True
        return False
    
    def get_order_by_id(self, order_id):
        for order in self.current_orders:
            if order.id == order_id:
                return order
        return None
    
    def upgrade_speed(self, level_increase=1):
        self.upgrade_levels["speed"] += level_increase
        self.speed = self.base_speed + self.upgrade_levels["speed"] * UPGRADE_SPEED_INCREMENT
    
    def upgrade_max_orders(self, level_increase=1):
        self.upgrade_levels["max_orders"] += level_increase
        self.max_orders = PLAYER_MAX_ORDERS_BASE + self.upgrade_levels["max_orders"] * UPGRADE_MAX_ORDERS_INCREMENT
    
    def get_time_buffer(self):
        from config import ORDER_TIME_BUFFER_BASE, UPGRADE_TIME_BUFFER_INCREMENT
        return ORDER_TIME_BUFFER_BASE + self.upgrade_levels["time_buffer"] * UPGRADE_TIME_BUFFER_INCREMENT
    
    def upgrade_time_buffer(self, level_increase=1):
        self.upgrade_levels["time_buffer"] += level_increase
    
    def get_rect(self):
        return pygame.Rect(
            self.x - self.size // 2,
            self.y - self.size // 2,
            self.size,
            self.size
        )
    
    def draw(self, surface, camera_x, camera_y):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        pygame.draw.circle(surface, self.color, (int(screen_x), int(screen_y)), self.size // 2)
        pygame.draw.circle(surface, (255, 255, 255), (int(screen_x), int(screen_y)), self.size // 2, 2)
        
        if self.current_orders:
            from config import UI_FONT_SIZE
            font = get_font(UI_FONT_SIZE)
            order_count_text = font.render(f"{len(self.current_orders)}/{self.max_orders}", True, (255, 255, 255))
            text_rect = order_count_text.get_rect(center=(screen_x, screen_y - self.size // 2 - 15))
            surface.blit(order_count_text, text_rect)
    
    def get_position(self):
        return (self.x, self.y)

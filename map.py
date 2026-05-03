
import random
import pygame
from config import (
    MAP_WIDTH, MAP_HEIGHT, DANGER_ZONE_RADIUS, DANGER_COLOR,
    DANGER_ZONE_SLOW_FACTOR
)


class DangerZone:
    def __init__(self, x, y, radius=None):
        self.x = x
        self.y = y
        self.radius = radius if radius else DANGER_ZONE_RADIUS
        self.color = DANGER_COLOR
    
    def contains_point(self, px, py):
        dx = px - self.x
        dy = py - self.y
        distance = (dx ** 2 + dy ** 2) ** 0.5
        return distance < self.radius
    
    def get_rect(self, camera_x=0, camera_y=0):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        return pygame.Rect(
            screen_x - self.radius,
            screen_y - self.radius,
            self.radius * 2,
            self.radius * 2
        )


class GameMap:
    def __init__(self, initial_danger_zones=15):
        self.width = MAP_WIDTH
        self.height = MAP_HEIGHT
        self.danger_zones = []
        
        center_x = self.width // 2
        center_y = self.height // 2
        
        for _ in range(initial_danger_zones):
            angle = random.uniform(0, 2 * 3.14159)
            distance = random.uniform(200, self.width // 2.5)
            
            x = center_x + distance * random.choice([-1, 1]) * random.random()
            y = center_y + distance * random.choice([-1, 1]) * random.random()
            
            x = max(DANGER_ZONE_RADIUS, min(self.width - DANGER_ZONE_RADIUS, x))
            y = max(DANGER_ZONE_RADIUS, min(self.height - DANGER_ZONE_RADIUS, y))
            
            radius = random.uniform(DANGER_ZONE_RADIUS * 0.8, DANGER_ZONE_RADIUS * 1.5)
            
            self.danger_zones.append(DangerZone(x, y, radius))
    
    def add_danger_zone(self, x, y, radius=None):
        zone = DangerZone(x, y, radius)
        self.danger_zones.append(zone)
        return zone
    
    def get_slow_factor_at(self, x, y):
        for zone in self.danger_zones:
            if zone.contains_point(x, y):
                return DANGER_ZONE_SLOW_FACTOR
        return 1.0
    
    def is_in_danger_zone(self, x, y):
        for zone in self.danger_zones:
            if zone.contains_point(x, y):
                return True
        return False
    
    def get_camera_position(self, player_x, player_y, screen_width, screen_height):
        camera_x = player_x - screen_width // 2
        camera_y = player_y - screen_height // 2
        
        camera_x = max(0, min(self.width - screen_width, camera_x))
        camera_y = max(0, min(self.height - screen_height, camera_y))
        
        return camera_x, camera_y
    
    def draw(self, surface, camera_x, camera_y):
        surface.fill((40, 40, 40))
        
        grid_size = 100
        start_x = int(camera_x // grid_size) * grid_size
        start_y = int(camera_y // grid_size) * grid_size
        
        for x in range(start_x, int(camera_x + surface.get_width() + grid_size), grid_size):
            screen_x = x - camera_x
            pygame.draw.line(surface, (50, 50, 50), (screen_x, 0), (screen_x, surface.get_height()))
        
        for y in range(start_y, int(camera_y + surface.get_height() + grid_size), grid_size):
            screen_y = y - camera_y
            pygame.draw.line(surface, (50, 50, 50), (0, screen_y), (surface.get_width(), screen_y))
        
        for zone in self.danger_zones:
            screen_x = zone.x - camera_x
            screen_y = zone.y - camera_y
            
            if (screen_x + zone.radius > 0 and screen_x - zone.radius < surface.get_width() and
                screen_y + zone.radius > 0 and screen_y - zone.radius < surface.get_height()):
                
                temp_surface = pygame.Surface((zone.radius * 2, zone.radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(temp_surface, zone.color, (zone.radius, zone.radius), zone.radius)
                surface.blit(temp_surface, (screen_x - zone.radius, screen_y - zone.radius))
                
                pygame.draw.circle(surface, (255, 50, 50), (int(screen_x), int(screen_y)), zone.radius, 2)
                
                font = pygame.font.Font(None, 24)
                text = font.render("!", True, (255, 255, 255))
                text_rect = text.get_rect(center=(screen_x, screen_y))
                surface.blit(text, text_rect)
    
    def get_danger_zones_in_view(self, camera_x, camera_y, screen_width, screen_height):
        zones_in_view = []
        for zone in self.danger_zones:
            screen_x = zone.x - camera_x
            screen_y = zone.y - camera_y
            
            if (screen_x + zone.radius > -50 and screen_x - zone.radius < screen_width + 50 and
                screen_y + zone.radius > -50 and screen_y - zone.radius < screen_height + 50):
                zones_in_view.append(zone)
        return zones_in_view

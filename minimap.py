
import pygame
from config import (
    MINIMAP_SIZE, MINIMAP_BG_COLOR, MINIMAP_PLAYER_COLOR,
    MINIMAP_PICKUP_COLOR, MINIMAP_DROPOFF_COLOR, MINIMAP_DANGER_COLOR,
    MAP_WIDTH, MAP_HEIGHT, UI_PADDING, UI_COLOR
)
from font_manager import get_font
from order import OrderStatus


class MiniMap:
    def __init__(self, position="bottomright"):
        self.size = MINIMAP_SIZE
        self.width = self.size
        self.height = self.size
        self.position = position
        self.surface = pygame.Surface((self.width, self.height))
        self.surface.set_alpha(220)
        
        self.scale_x = self.width / MAP_WIDTH
        self.scale_y = self.height / MAP_HEIGHT
        
        self.player_dot_radius = 4
        self.waypoint_dot_radius = 3
        self.danger_dot_radius = 5
    
    def get_position(self, screen_width, screen_height):
        if self.position == "bottomright":
            return (
                screen_width - self.width - UI_PADDING,
                screen_height - self.height - UI_PADDING
            )
        elif self.position == "topleft":
            return (UI_PADDING, UI_PADDING)
        elif self.position == "topright":
            return (screen_width - self.width - UI_PADDING, UI_PADDING)
        elif self.position == "bottomleft":
            return (UI_PADDING, screen_height - self.height - UI_PADDING)
        return (UI_PADDING, UI_PADDING)
    
    def world_to_minimap(self, world_x, world_y):
        minimap_x = int(world_x * self.scale_x)
        minimap_y = int(world_y * self.scale_y)
        return (max(0, min(self.width, minimap_x)), max(0, min(self.height, minimap_y)))
    
    def update(self, player, game_map, order_manager):
        self.surface.fill(MINIMAP_BG_COLOR)
        
        for zone in game_map.danger_zones:
            mx, my = self.world_to_minimap(zone.x, zone.y)
            mr = int(zone.radius * min(self.scale_x, self.scale_y))
            pygame.draw.circle(self.surface, MINIMAP_DANGER_COLOR, (mx, my), mr)
        
        player_order_ids = set()
        for order in player.current_orders:
            player_order_ids.add(order.id)
        
        for order in order_manager.orders:
            if order.is_active():
                is_player_order = order.id in player_order_ids
                
                if order.status == OrderStatus.UNPICKED:
                    px, py = self.world_to_minimap(order.pickup_pos[0], order.pickup_pos[1])
                    pygame.draw.circle(self.surface, MINIMAP_PICKUP_COLOR, (px, py), self.waypoint_dot_radius)
                elif order.status == OrderStatus.PICKED and is_player_order:
                    px, py = self.world_to_minimap(order.pickup_pos[0], order.pickup_pos[1])
                    dx, dy = self.world_to_minimap(order.dropoff_pos[0], order.dropoff_pos[1])
                    
                    pygame.draw.circle(self.surface, (100, 100, 100), (px, py), self.waypoint_dot_radius)
                    pygame.draw.circle(self.surface, MINIMAP_DROPOFF_COLOR, (dx, dy), self.waypoint_dot_radius)
        
        pmx, pmy = self.world_to_minimap(player.x, player.y)
        pygame.draw.circle(self.surface, MINIMAP_PLAYER_COLOR, (pmx, pmy), self.player_dot_radius)
        pygame.draw.circle(self.surface, (255, 255, 255), (pmx, pmy), self.player_dot_radius, 1)
        
        pygame.draw.rect(self.surface, UI_COLOR, (0, 0, self.width, self.height), 2)
    
    def draw(self, screen, player, game_map, order_manager):
        self.update(player, game_map, order_manager)
        pos = self.get_position(screen.get_width(), screen.get_height())
        screen.blit(self.surface, pos)
        
        legend_x = pos[0]
        legend_y = pos[1] - 60
        
        font = get_font(16)
        
        legend_items = [
            ("玩家", MINIMAP_PLAYER_COLOR),
            ("取货", MINIMAP_PICKUP_COLOR),
            ("送达", MINIMAP_DROPOFF_COLOR),
            ("危险", MINIMAP_DANGER_COLOR)
        ]
        
        for i, (text, color) in enumerate(legend_items):
            dot_x = legend_x + 5 + i * 45
            dot_y = legend_y + 25
            pygame.draw.circle(screen, color, (dot_x, dot_y), 4)
            text_surface = font.render(text, True, UI_COLOR)
            screen.blit(text_surface, (dot_x + 8, dot_y - 6))


import random
import pygame
from config import (
    ORDER_SPAWN_INTERVAL_BASE, ORDER_DISTANCE_MIN, ORDER_DISTANCE_MAX,
    MAP_WIDTH, MAP_HEIGHT, PICKUP_COLOR, DROPOFF_COLOR, WAYPOINT_RADIUS
)
from order import Order, OrderStatus


class OrderManager:
    def __init__(self, difficulty_manager=None):
        self.orders = []
        self.spawn_timer = 0.0
        self.spawn_interval = ORDER_SPAWN_INTERVAL_BASE
        self.difficulty_manager = difficulty_manager
        self.time_buffer = 0.0
        
    def set_time_buffer(self, time_buffer):
        self.time_buffer = time_buffer
    
    def set_difficulty_manager(self, difficulty_manager):
        self.difficulty_manager = difficulty_manager
    
    def generate_order(self):
        difficulty_modifier = 1.0
        if self.difficulty_manager:
            difficulty_modifier = self.difficulty_manager.get_order_time_modifier()
        
        center_x = MAP_WIDTH // 2
        center_y = MAP_HEIGHT // 2
        
        min_dist = ORDER_DISTANCE_MIN
        max_dist = ORDER_DISTANCE_MAX
        if self.difficulty_manager:
            min_dist += self.difficulty_manager.get_distance_increase()
            max_dist += self.difficulty_manager.get_distance_increase()
        
        for _ in range(100):
            pickup_x = random.uniform(center_x - max_dist * 1.5, center_x + max_dist * 1.5)
            pickup_y = random.uniform(center_y - max_dist * 1.5, center_y + max_dist * 1.5)
            
            pickup_x = max(WAYPOINT_RADIUS, min(MAP_WIDTH - WAYPOINT_RADIUS, pickup_x))
            pickup_y = max(WAYPOINT_RADIUS, min(MAP_HEIGHT - WAYPOINT_RADIUS, pickup_y))
            
            angle = random.uniform(0, 2 * 3.14159)
            distance = random.uniform(min_dist, max_dist)
            
            dropoff_x = pickup_x + distance * 2 - distance * random.uniform(0.5, 1.5)
            dropoff_y = pickup_y + distance * 2 - distance * random.uniform(0.5, 1.5)
            
            dropoff_x = max(WAYPOINT_RADIUS, min(MAP_WIDTH - WAYPOINT_RADIUS, dropoff_x))
            dropoff_y = max(WAYPOINT_RADIUS, min(MAP_HEIGHT - WAYPOINT_RADIUS, dropoff_y))
            
            dx = dropoff_x - pickup_x
            dy = dropoff_y - pickup_y
            actual_distance = ((dx ** 2) + (dy ** 2)) ** 0.5
            
            if min_dist <= actual_distance <= max_dist * 1.5:
                order = Order(
                    (pickup_x, pickup_y),
                    (dropoff_x, dropoff_y),
                    difficulty_modifier,
                    self.time_buffer
                )
                self.orders.append(order)
                return order
        
        return None
    
    def update(self, delta_time):
        current_spawn_interval = self.spawn_interval
        if self.difficulty_manager:
            current_spawn_interval = self.difficulty_manager.get_spawn_interval()
        
        self.spawn_timer += delta_time
        if self.spawn_timer >= current_spawn_interval:
            self.spawn_timer = 0.0
            self.generate_order()
        
        orders_to_remove = []
        for order in self.orders:
            order.update_time(delta_time)
            
            if order.status in [OrderStatus.COMPLETED, OrderStatus.FAILED]:
                if order.status == OrderStatus.FAILED and order not in orders_to_remove:
                    pass
                orders_to_remove.append(order)
        
        for order in orders_to_remove:
            if order in self.orders:
                self.orders.remove(order)
    
    def get_active_orders(self):
        return [order for order in self.orders if order.is_active()]
    
    def get_order_by_id(self, order_id):
        for order in self.orders:
            if order.id == order_id:
                return order
        return None
    
    def remove_order(self, order):
        if order in self.orders:
            self.orders.remove(order)
            return True
        return False
    
    def draw_waypoints(self, surface, camera_x, camera_y, player_orders=None):
        player_order_ids = set()
        if player_orders:
            player_order_ids = set(order.id for order in player_orders)
        
        for order in self.orders:
            if order.is_active():
                is_player_order = order.id in player_order_ids
                
                if order.status == OrderStatus.UNPICKED or is_player_order:
                    pickup_screen_x = order.pickup_pos[0] - camera_x
                    pickup_screen_y = order.pickup_pos[1] - camera_y
                    
                    color = order.pickup_color
                    if order.status == OrderStatus.PICKED:
                        color = (100, 100, 100)
                    
                    pygame.draw.circle(surface, color, (int(pickup_screen_x), int(pickup_screen_y)), order.waypoint_radius)
                    pygame.draw.circle(surface, (255, 255, 255), (int(pickup_screen_x), int(pickup_screen_y)), order.waypoint_radius, 2)
                    
                    font = pygame.font.Font(None, 20)
                    text = font.render("取", True, (255, 255, 255))
                    text_rect = text.get_rect(center=(pickup_screen_x, pickup_screen_y))
                    surface.blit(text, text_rect)
                
                if order.status == OrderStatus.PICKED and is_player_order:
                    dropoff_screen_x = order.dropoff_pos[0] - camera_x
                    dropoff_screen_y = order.dropoff_pos[1] - camera_y
                    
                    pygame.draw.circle(surface, order.dropoff_color, (int(dropoff_screen_x), int(dropoff_screen_y)), order.waypoint_radius)
                    pygame.draw.circle(surface, (255, 255, 255), (int(dropoff_screen_x), int(dropoff_screen_y)), order.waypoint_radius, 2)
                    
                    font = pygame.font.Font(None, 20)
                    text = font.render("送", True, (255, 255, 255))
                    text_rect = text.get_rect(center=(dropoff_screen_x, dropoff_screen_y))
                    surface.blit(text, text_rect)

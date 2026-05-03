
import pygame
from pygame.locals import *
import sys

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    UI_PADDING, UI_COLOR, UI_TITLE_FONT_SIZE
)
from player import Player
from order_manager import OrderManager
from time_manager import TimeManager
from map import GameMap
from collision import CollisionManager
from upgrade import UpgradeSystem
from ui import GameUI
from minimap import MiniMap
from difficulty import DifficultyManager
from order import OrderStatus


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Loop Courier")
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.font = pygame.font.Font(None, UI_TITLE_FONT_SIZE)
        self.small_font = pygame.font.Font(None, 20)
        
        self.init_game_systems()
    
    def init_game_systems(self):
        self.time_manager = TimeManager()
        self.difficulty_manager = DifficultyManager()
        
        self.player = Player()
        self.game_map = GameMap(initial_danger_zones=12)
        self.order_manager = OrderManager(self.difficulty_manager)
        self.collision_manager = CollisionManager()
        self.upgrade_system = UpgradeSystem()
        self.game_ui = GameUI()
        self.minimap = MiniMap(position="bottomright")
        
        self.camera_x = 0
        self.camera_y = 0
        
        self.keys_pressed = {
            K_w: False,
            K_s: False,
            K_a: False,
            K_d: False
        }
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    if self.game_ui.upgrade_menu_open:
                        self.game_ui.upgrade_menu_open = False
                    else:
                        self.running = False
                
                elif event.key in [K_w, K_s, K_a, K_d]:
                    self.keys_pressed[event.key] = True
                
                elif event.key == K_u:
                    self.game_ui.toggle_upgrade_menu()
                
                if self.game_ui.upgrade_menu_open:
                    self.game_ui.handle_upgrade_menu_input(event, self.upgrade_system, self.player)
            
            elif event.type == KEYUP:
                if event.key in [K_w, K_s, K_a, K_d]:
                    self.keys_pressed[event.key] = False
    
    def get_movement_direction(self):
        dx = 0
        dy = 0
        
        if self.keys_pressed[K_w]:
            dy -= 1
        if self.keys_pressed[K_s]:
            dy += 1
        if self.keys_pressed[K_a]:
            dx -= 1
        if self.keys_pressed[K_d]:
            dx += 1
        
        return dx, dy
    
    def update(self):
        delta_time = self.time_manager.update()
        
        if delta_time <= 0:
            return
        
        self.difficulty_manager.update(delta_time)
        
        self.order_manager.set_time_buffer(self.player.get_time_buffer())
        
        self.order_manager.update(delta_time)
        
        dx, dy = self.get_movement_direction()
        
        if dx != 0 or dy != 0:
            slow_factor = self.game_map.get_slow_factor_at(self.player.x, self.player.y)
            self.player.move(dx, dy, delta_time, slow_factor)
        
        collision_result = self.collision_manager.update_and_process_interactions(
            self.player, self.order_manager, self.game_map, delta_time
        )
        
        for order in collision_result["picked"]:
            self.game_ui.add_notification(f"已取货: 订单 {order.id}", "success")
        
        for order in collision_result["completed"]:
            self.upgrade_system.add_coins(order.reward)
            self.game_ui.add_notification(f"已完成: 订单 {order.id} (+{order.reward:.1f}金币)", "success")
        
        for order in list(self.order_manager.orders):
            if order.status == OrderStatus.FAILED:
                if order in self.player.current_orders:
                    self.player.remove_order(order)
                if order in self.order_manager.orders:
                    self.order_manager.remove_order(order)
                self.game_ui.add_notification(f"订单超时: 订单 {order.id}", "error")
        
        self.camera_x, self.camera_y = self.game_map.get_camera_position(
            self.player.x, self.player.y, SCREEN_WIDTH, SCREEN_HEIGHT
        )
        
        self.game_ui.update_notifications(delta_time)
    
    def draw(self):
        self.game_map.draw(self.screen, self.camera_x, self.camera_y)
        
        self.order_manager.draw_waypoints(
            self.screen, self.camera_x, self.camera_y, self.player.current_orders
        )
        
        self.player.draw(self.screen, self.camera_x, self.camera_y)
        
        self.game_ui.draw_hud(
            self.screen,
            self.upgrade_system.coins,
            self.player,
            self.time_manager,
            self.game_map,
            self.order_manager,
            SCREEN_WIDTH,
            SCREEN_HEIGHT
        )
        
        self.minimap.draw(self.screen, self.player, self.game_map, self.order_manager)
        
        self.game_ui.draw_upgrade_menu(
            self.screen, self.upgrade_system, self.player, SCREEN_WIDTH, SCREEN_HEIGHT
        )
        
        pygame.display.flip()
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()

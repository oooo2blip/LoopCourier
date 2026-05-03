
import pygame
from pygame.locals import *
import sys
import math
from enum import Enum

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    UI_PADDING, UI_COLOR, UI_TITLE_FONT_SIZE, UI_BIG_FONT_SIZE,
    UI_ACCENT_COLOR, UI_BG_COLOR, UI_SUCCESS_COLOR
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
from font_manager import get_font, get_default_font, get_title_font, get_big_font


class GameState(Enum):
    START_MENU = "start_menu"
    PLAYING = "playing"
    PAUSED = "paused"


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Loop Courier - 循环快递")
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.state = GameState.START_MENU
        
        self.font = get_title_font()
        self.big_font = get_big_font()
        self.small_font = get_default_font()
        
        self.game_systems_initialized = False
        self.animation_time = 0.0
        self.blink_timer = 0.0
        self.show_blink_text = True
        
        self.background_stars = self._generate_stars(50)
    
    def _generate_stars(self, count):
        import random
        stars = []
        for _ in range(count):
            star = {
                "x": random.randint(0, SCREEN_WIDTH),
                "y": random.randint(0, SCREEN_HEIGHT),
                "size": random.randint(1, 3),
                "twinkle_speed": random.uniform(0.5, 2.0)
            }
            stars.append(star)
        return stars
    
    def init_game_systems(self):
        if self.game_systems_initialized:
            return
        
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
        
        self.game_systems_initialized = True
    
    def draw_text_centered(self, surface, text, y, color=None, font=None):
        if color is None:
            color = UI_COLOR
        if font is None:
            font = self.font
        
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, y))
        surface.blit(text_surface, text_rect)
        return text_rect
    
    def draw_start_menu(self, surface):
        surface.fill((20, 20, 40))
        
        for star in self.background_stars:
            twinkle = (math.sin(self.animation_time * star["twinkle_speed"]) + 1) / 2
            alpha = int(100 + 155 * twinkle)
            pygame.draw.circle(surface, (255, 255, 255, alpha), 
                             (star["x"], star["y"]), star["size"])
        
        title_y = 150
        self.draw_text_centered(surface, "Loop Courier", title_y, UI_ACCENT_COLOR, self.big_font)
        self.draw_text_centered(surface, "循环快递", title_y + 60, UI_COLOR, self.font)
        
        subtitle_y = title_y + 120
        self.draw_text_centered(surface, "一款无限进行的2D配送小游戏", subtitle_y, (150, 150, 150), self.small_font)
        
        instructions_start_y = 280
        instructions = [
            "🎮 游戏玩法",
            "",
            "WASD - 移动玩家角色",
            "接触绿色【取】- 自动接收订单",
            "接触橙色【送】- 自动完成订单",
            "U键 - 打开升级菜单",
            "红色区域 - 危险区(移动速度降低)",
            "",
            "💰 完成订单获取金币，升级变得更强！"
        ]
        
        line_height = 32
        for i, text in enumerate(instructions):
            if i == 0:
                color = UI_ACCENT_COLOR
                font = self.font
            elif not text:
                continue
            else:
                color = UI_COLOR
                font = self.small_font
            
            self.draw_text_centered(surface, text, instructions_start_y + i * line_height, color, font)
        
        self.blink_timer += self.clock.get_time() / 1000.0
        if self.blink_timer > 0.8:
            self.blink_timer = 0.0
            self.show_blink_text = not self.show_blink_text
        
        if self.show_blink_text:
            blink_y = SCREEN_HEIGHT - 100
            self.draw_text_centered(surface, "按 任意键 开始游戏", blink_y, UI_SUCCESS_COLOR, self.font)
            self.draw_text_centered(surface, "按 ESC 退出游戏", blink_y + 35, (150, 150, 150), self.small_font)
        
        pygame.display.flip()
    
    def handle_start_menu_events(self):
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    self.running = False
                else:
                    self.init_game_systems()
                    self.state = GameState.PLAYING
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    if self.game_ui.upgrade_menu_open:
                        self.game_ui.upgrade_menu_open = False
                    else:
                        self.state = GameState.START_MENU
                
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
            self.animation_time += self.clock.get_time() / 1000.0
            
            if self.state == GameState.START_MENU:
                self.handle_start_menu_events()
                self.draw_start_menu(self.screen)
            elif self.state == GameState.PLAYING:
                self.handle_events()
                self.update()
                self.draw()
            
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()

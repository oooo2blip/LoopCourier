
import pygame
from config import (
    UI_PADDING, UI_COLOR, UI_FONT_SIZE, UI_TITLE_FONT_SIZE,
    UI_BG_COLOR, UI_ACCENT_COLOR, NOTIFICATION_DURATION,
    UI_SUCCESS_COLOR, UI_WARNING_COLOR, UI_ERROR_COLOR
)
from font_manager import get_font, get_default_font, get_title_font
from order import OrderStatus


class Notification:
    def __init__(self, message, message_type="info"):
        self.message = message
        self.message_type = message_type
        self.duration = NOTIFICATION_DURATION
        self.elapsed = 0.0
        
        self.type_colors = {
            "success": UI_SUCCESS_COLOR,
            "warning": UI_WARNING_COLOR,
            "error": UI_ERROR_COLOR,
            "info": UI_ACCENT_COLOR
        }
        
        self.color = self.type_colors.get(message_type, UI_ACCENT_COLOR)
    
    def update(self, delta_time):
        self.elapsed += delta_time
        return self.elapsed < self.duration
    
    def get_alpha(self):
        if self.elapsed > self.duration - 0.5:
            return int(255 * (1 - (self.elapsed - (self.duration - 0.5)) / 0.5))
        return 255


class GameUI:
    def __init__(self):
        self.font = get_default_font()
        self.title_font = get_title_font()
        self.notifications = []
        self.upgrade_menu_open = False
        self.selected_upgrade = 0
        
        self.max_visible_notifications = 5
        self.show_initial_tip = True
        self.initial_tip_timer = 0.0
        self.initial_tip_duration = 8.0
    
    def add_notification(self, message, message_type="info"):
        notification = Notification(message, message_type)
        self.notifications.append(notification)
        
        if len(self.notifications) > self.max_visible_notifications:
            self.notifications.pop(0)
    
    def update_notifications(self, delta_time):
        self.notifications = [n for n in self.notifications if n.update(delta_time)]
        
        if self.show_initial_tip:
            self.initial_tip_timer += delta_time
            if self.initial_tip_timer >= self.initial_tip_duration:
                self.show_initial_tip = False
    
    def draw_text(self, surface, text, x, y, color=None, font=None, align="left"):
        if color is None:
            color = UI_COLOR
        if font is None:
            font = self.font
        
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        
        if align == "left":
            text_rect.topleft = (x, y)
        elif align == "right":
            text_rect.topright = (x, y)
        elif align == "center":
            text_rect.center = (x, y)
        
        surface.blit(text_surface, text_rect)
        return text_rect
    
    def draw_coin_display(self, surface, coins, x, y):
        coin_text = f"金币: {coins:.1f}"
        return self.draw_text(surface, coin_text, x, y, UI_ACCENT_COLOR, self.title_font)
    
    def draw_order_list(self, surface, player, time_manager, x, y, max_width=300):
        title_rect = self.draw_text(surface, "当前订单:", x, y, UI_ACCENT_COLOR, self.title_font)
        
        current_y = title_rect.bottom + UI_PADDING
        
        if not player.current_orders:
            self.draw_text(surface, "暂无订单", x, current_y, (150, 150, 150))
            return
        
        for i, order in enumerate(player.current_orders):
            time_percent = order.get_time_percentage()
            
            if time_percent > 0.5:
                time_color = (0, 255, 100)
            elif time_percent > 0.25:
                time_color = (255, 200, 0)
            else:
                time_color = (255, 50, 50)
            
            reward_text = f"+{order.reward:.1f}"
            time_text = time_manager.format_time_left(order.remaining_time)
            
            status_text = f"订单 {order.id} - {order.get_display_status()}"
            status_rect = self.draw_text(surface, status_text, x, current_y, UI_COLOR)
            
            reward_rect = self.draw_text(surface, reward_text, status_rect.right + UI_PADDING, current_y, (0, 255, 100))
            
            time_rect = self.draw_text(surface, time_text, reward_rect.right + UI_PADDING * 2, current_y, time_color)
            
            bar_width = 150
            bar_height = 6
            bar_x = x
            bar_y = time_rect.bottom + 5
            
            pygame.draw.rect(surface, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
            
            fill_width = int(bar_width * time_percent)
            pygame.draw.rect(surface, time_color, (bar_x, bar_y, fill_width, bar_height))
            
            current_y = bar_y + bar_height + UI_PADDING + 5
    
    def draw_notifications(self, surface, screen_width):
        if not self.notifications:
            return
        
        start_y = UI_PADDING + 50
        
        for i, notification in enumerate(reversed(self.notifications)):
            alpha = notification.get_alpha()
            if alpha <= 0:
                continue
            
            text_surface = self.font.render(notification.message, True, notification.color)
            text_rect = text_surface.get_rect()
            
            padding = 10
            bg_width = text_rect.width + padding * 2
            bg_height = text_rect.height + padding * 2
            
            bg_surface = pygame.Surface((bg_width, bg_height), pygame.SRCALPHA)
            bg_color = list(UI_BG_COLOR[:3]) + [int(UI_BG_COLOR[3] * alpha / 255)]
            pygame.draw.rect(bg_surface, bg_color, bg_surface.get_rect())
            pygame.draw.rect(bg_surface, notification.color, bg_surface.get_rect(), 2)
            
            text_surface_with_alpha = text_surface.copy()
            text_surface_with_alpha.set_alpha(alpha)
            
            bg_surface.blit(text_surface_with_alpha, (padding, padding))
            
            x = screen_width - UI_PADDING - bg_width
            y = start_y + i * (bg_height + 5)
            
            surface.blit(bg_surface, (x, y))
    
    def draw_upgrade_menu(self, surface, upgrade_system, player, screen_width, screen_height):
        if not self.upgrade_menu_open:
            return
        
        menu_width = 350
        menu_height = 300
        menu_x = (screen_width - menu_width) // 2
        menu_y = (screen_height - menu_height) // 2
        
        bg_surface = pygame.Surface((menu_width, menu_height), pygame.SRCALPHA)
        bg_surface.fill(UI_BG_COLOR)
        pygame.draw.rect(bg_surface, UI_ACCENT_COLOR, bg_surface.get_rect(), 3)
        
        title_rect = self.draw_text(bg_surface, "升级菜单", menu_width // 2, 20, UI_ACCENT_COLOR, self.title_font, "center")
        
        current_y = title_rect.bottom + UI_PADDING * 2
        
        upgrade_info = upgrade_system.get_player_upgrade_info(player)
        upgrade_types = upgrade_system.get_all_upgrade_types()
        
        for i, upgrade_type in enumerate(upgrade_types):
            info = upgrade_info[upgrade_type]
            
            is_selected = i == self.selected_upgrade
            
            item_padding = 10
            item_width = menu_width - item_padding * 2
            item_height = 60
            item_x = item_padding
            item_y = current_y
            
            item_bg = (60, 60, 60, 200) if not is_selected else (80, 80, 80, 220)
            pygame.draw.rect(bg_surface, item_bg, (item_x, item_y, item_width, item_height))
            pygame.draw.rect(bg_surface, UI_ACCENT_COLOR if is_selected else (100, 100, 100), 
                           (item_x, item_y, item_width, item_height), 2)
            
            name_text = f"{info['name']} Lv.{info['level']}"
            self.draw_text(bg_surface, name_text, item_x + 10, item_y + 5, UI_COLOR)
            
            cost_color = (0, 255, 100) if info['can_afford'] else (255, 100, 100)
            cost_text = f"费用: {info['cost']:.1f} 金币"
            self.draw_text(bg_surface, cost_text, item_x + 10, item_y + 25, cost_color)
            
            desc_text = f"{info['description']} (+{info['increment']})"
            self.draw_text(bg_surface, desc_text, item_x + 10, item_y + 45, (150, 150, 150), self.font)
            
            current_y = item_y + item_height + 5
        
        instructions = [
            "↑↓ 选择 | Enter 升级 | Esc 关闭"
        ]
        for i, text in enumerate(instructions):
            self.draw_text(bg_surface, text, menu_width // 2, menu_height - 30 - i * 20, (150, 150, 150), self.font, "center")
        
        surface.blit(bg_surface, (menu_x, menu_y))
    
    def handle_upgrade_menu_input(self, event, upgrade_system, player):
        if not self.upgrade_menu_open:
            return False
        
        upgrade_types = upgrade_system.get_all_upgrade_types()
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_upgrade = (self.selected_upgrade - 1) % len(upgrade_types)
                return True
            elif event.key == pygame.K_DOWN:
                self.selected_upgrade = (self.selected_upgrade + 1) % len(upgrade_types)
                return True
            elif event.key == pygame.K_RETURN:
                if 0 <= self.selected_upgrade < len(upgrade_types):
                    upgrade_type = upgrade_types[self.selected_upgrade]
                    success, message = upgrade_system.try_upgrade(upgrade_type, player)
                    if success:
                        self.add_notification(message, "success")
                    else:
                        self.add_notification(message, "error")
                return True
            elif event.key == pygame.K_ESCAPE:
                self.upgrade_menu_open = False
                return True
        
        return False
    
    def toggle_upgrade_menu(self):
        self.upgrade_menu_open = not self.upgrade_menu_open
        if self.upgrade_menu_open:
            self.selected_upgrade = 0
    
    def draw_game_time(self, surface, time_manager, screen_width):
        time_text = time_manager.get_formatted_time()
        self.draw_text(surface, f"游戏时间: {time_text}", screen_width - UI_PADDING, UI_PADDING, UI_COLOR, align="right")
    
    def draw_hud(self, surface, coins, player, time_manager, game_map, order_manager, screen_width, screen_height):
        self.draw_text(surface, "Loop Courier", UI_PADDING, UI_PADDING, UI_ACCENT_COLOR, self.title_font)
        
        coin_rect = self.draw_coin_display(surface, coins, UI_PADDING, UI_PADDING + 30)
        
        self.draw_game_time(surface, time_manager, screen_width)
        
        self.draw_text(surface, "按 U 打开升级菜单", UI_PADDING, coin_rect.bottom + UI_PADDING, (150, 150, 150), self.font)
        
        if game_map.is_in_danger_zone(player.x, player.y):
            self.draw_text(surface, "⚠ 危险区域 - 移动速度降低!", UI_PADDING, screen_height - UI_PADDING - 30, (255, 100, 100), self.title_font)
        
        self.draw_order_list(surface, player, time_manager, UI_PADDING, 120)
        self.draw_notifications(surface, screen_width)
        
        if self.show_initial_tip:
            self.draw_initial_tip(surface, screen_width, screen_height)
    
    def draw_initial_tip(self, surface, screen_width, screen_height):
        if self.initial_tip_timer > self.initial_tip_duration - 1.0:
            alpha = int(255 * (1 - (self.initial_tip_timer - (self.initial_tip_duration - 1.0)) / 1.0))
        else:
            alpha = 255
        
        tip_texts = [
            "🎮 游戏操作指南 🎮",
            "",
            "WASD - 移动玩家",
            "接触绿色【取】- 自动接单",
            "接触橙色【送】- 自动完成订单",
            "U键 - 打开升级菜单",
            "红色区域 - 危险区(减速)",
            "",
            "完成订单获取金币，升级变得更强！"
        ]
        
        line_height = 28
        total_height = len(tip_texts) * line_height
        start_y = screen_height - total_height - UI_PADDING - 100
        
        bg_width = 450
        bg_x = (screen_width - bg_width) // 2
        bg_surface = pygame.Surface((bg_width, total_height + 20), pygame.SRCALPHA)
        bg_color = list(UI_BG_COLOR[:3]) + [int(UI_BG_COLOR[3] * alpha / 255)]
        bg_surface.fill(bg_color)
        pygame.draw.rect(bg_surface, UI_ACCENT_COLOR, bg_surface.get_rect(), 2)
        
        surface.blit(bg_surface, (bg_x, start_y - 10))
        
        for i, text in enumerate(tip_texts):
            if i == 0:
                font = self.title_font
                color = UI_ACCENT_COLOR
            elif not text:
                continue
            else:
                font = self.font
                color = UI_COLOR
            
            text_surface = font.render(text, True, color)
            text_surface.set_alpha(alpha)
            text_rect = text_surface.get_rect(center=(screen_width // 2, start_y + i * line_height))
            surface.blit(text_surface, text_rect)

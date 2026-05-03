
from config import (
    UPGRADE_SPEED_COST, UPGRADE_MAX_ORDERS_COST, UPGRADE_TIME_BUFFER_COST,
    UPGRADE_SPEED_INCREMENT, UPGRADE_MAX_ORDERS_INCREMENT, UPGRADE_TIME_BUFFER_INCREMENT
)


class UpgradeSystem:
    def __init__(self):
        self.coins = 0.0
        self.total_earned = 0.0
        
        self.upgrade_costs = {
            "speed": UPGRADE_SPEED_COST,
            "max_orders": UPGRADE_MAX_ORDERS_COST,
            "time_buffer": UPGRADE_TIME_BUFFER_COST
        }
        
        self.upgrade_increments = {
            "speed": UPGRADE_SPEED_INCREMENT,
            "max_orders": UPGRADE_MAX_ORDERS_INCREMENT,
            "time_buffer": UPGRADE_TIME_BUFFER_INCREMENT
        }
        
        self.upgrade_names = {
            "speed": "移动速度",
            "max_orders": "最大订单数",
            "time_buffer": "时间缓冲"
        }
        
        self.upgrade_descriptions = {
            "speed": "提升玩家移动速度",
            "max_orders": "增加可携带的最大订单数量",
            "time_buffer": "延长订单的时间限制"
        }
    
    def add_coins(self, amount):
        if amount > 0:
            self.coins += amount
            self.total_earned += amount
            return True
        return False
    
    def can_afford(self, upgrade_type):
        if upgrade_type not in self.upgrade_costs:
            return False
        return self.coins >= self.get_upgrade_cost(upgrade_type)
    
    def get_upgrade_cost(self, upgrade_type, current_level=0):
        base_cost = self.upgrade_costs.get(upgrade_type, 0)
        return base_cost * (1 + current_level * 0.5)
    
    def get_upgrade_name(self, upgrade_type):
        return self.upgrade_names.get(upgrade_type, "未知")
    
    def get_upgrade_description(self, upgrade_type):
        return self.upgrade_descriptions.get(upgrade_type, "")
    
    def get_upgrade_increment(self, upgrade_type):
        return self.upgrade_increments.get(upgrade_type, 0)
    
    def get_all_upgrade_types(self):
        return list(self.upgrade_costs.keys())
    
    def try_upgrade(self, upgrade_type, player):
        if not self.can_afford(upgrade_type):
            return False, "金币不足"
        
        current_level = player.upgrade_levels.get(upgrade_type, 0)
        cost = self.get_upgrade_cost(upgrade_type, current_level)
        
        if self.coins >= cost:
            self.coins -= cost
            
            if upgrade_type == "speed":
                player.upgrade_speed()
            elif upgrade_type == "max_orders":
                player.upgrade_max_orders()
            elif upgrade_type == "time_buffer":
                player.upgrade_time_buffer()
            
            return True, f"升级成功！{self.get_upgrade_name(upgrade_type)} Lv.{current_level + 1}"
        
        return False, "升级失败"
    
    def get_player_upgrade_info(self, player):
        info = {}
        for upgrade_type in self.get_all_upgrade_types():
            level = player.upgrade_levels.get(upgrade_type, 0)
            cost = self.get_upgrade_cost(upgrade_type, level)
            can_afford = self.coins >= cost
            
            info[upgrade_type] = {
                "level": level,
                "cost": cost,
                "can_afford": can_afford,
                "name": self.get_upgrade_name(upgrade_type),
                "description": self.get_upgrade_description(upgrade_type),
                "increment": self.get_upgrade_increment(upgrade_type)
            }
        return info

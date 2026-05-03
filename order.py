
import uuid
from enum import Enum
from config import (
    ORDER_REWARD_BASE, ORDER_REWARD_PER_DISTANCE,
    ORDER_TIME_BASE, ORDER_TIME_PER_DISTANCE,
    PICKUP_COLOR, DROPOFF_COLOR, WAYPOINT_RADIUS
)


class OrderStatus(Enum):
    UNPICKED = "unpicked"
    PICKED = "picked"
    COMPLETED = "completed"
    FAILED = "failed"


class Order:
    def __init__(self, pickup_pos, dropoff_pos, difficulty_modifier=1.0, time_buffer=0.0):
        self.id = str(uuid.uuid4())[:8]
        self.status = OrderStatus.UNPICKED
        
        self.pickup_pos = pickup_pos
        self.dropoff_pos = dropoff_pos
        
        dx = dropoff_pos[0] - pickup_pos[0]
        dy = dropoff_pos[1] - pickup_pos[1]
        self.distance = ((dx ** 2) + (dy ** 2)) ** 0.5
        
        self.reward = self._calculate_reward()
        self.time_limit = self._calculate_time_limit(difficulty_modifier) + time_buffer
        self.remaining_time = self.time_limit
        
        self.pickup_color = PICKUP_COLOR
        self.dropoff_color = DROPOFF_COLOR
        self.waypoint_radius = WAYPOINT_RADIUS
    
    def _calculate_reward(self):
        return ORDER_REWARD_BASE + self.distance * ORDER_REWARD_PER_DISTANCE
    
    def _calculate_time_limit(self, difficulty_modifier):
        base_time = ORDER_TIME_BASE + self.distance * ORDER_TIME_PER_DISTANCE
        return max(10.0, base_time * difficulty_modifier)
    
    def update_time(self, delta_time):
        if self.status in [OrderStatus.UNPICKED, OrderStatus.PICKED]:
            self.remaining_time -= delta_time
            if self.remaining_time <= 0:
                self.remaining_time = 0
                self.status = OrderStatus.FAILED
                return True
        return False
    
    def pick_up(self):
        if self.status == OrderStatus.UNPICKED:
            self.status = OrderStatus.PICKED
            return True
        return False
    
    def complete(self):
        if self.status == OrderStatus.PICKED:
            self.status = OrderStatus.COMPLETED
            return True
        return False
    
    def fail(self):
        if self.status not in [OrderStatus.COMPLETED, OrderStatus.FAILED]:
            self.status = OrderStatus.FAILED
            return True
        return False
    
    def get_time_percentage(self):
        if self.time_limit <= 0:
            return 0.0
        return self.remaining_time / self.time_limit
    
    def is_active(self):
        return self.status in [OrderStatus.UNPICKED, OrderStatus.PICKED]
    
    def get_display_status(self):
        status_texts = {
            OrderStatus.UNPICKED: "待取货",
            OrderStatus.PICKED: "配送中",
            OrderStatus.COMPLETED: "已完成",
            OrderStatus.FAILED: "已失败"
        }
        return status_texts.get(self.status, "未知")

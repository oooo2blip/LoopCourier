
from order import OrderStatus


class CollisionManager:
    def __init__(self):
        pass
    
    def check_circle_collision(self, x1, y1, radius1, x2, y2, radius2):
        dx = x1 - x2
        dy = y1 - y2
        distance_squared = dx * dx + dy * dy
        radius_sum = radius1 + radius2
        return distance_squared <= radius_sum * radius_sum
    
    def check_player_waypoint_collision(self, player, waypoint_pos, waypoint_radius):
        player_radius = player.size // 2
        return self.check_circle_collision(
            player.x, player.y, player_radius,
            waypoint_pos[0], waypoint_pos[1], waypoint_radius
        )
    
    def process_pickup_collisions(self, player, order_manager, game_map=None):
        picked_orders = []
        
        for order in order_manager.orders:
            if order.status == OrderStatus.UNPICKED:
                if self.check_player_waypoint_collision(
                    player, order.pickup_pos, order.waypoint_radius
                ):
                    if player.can_take_order():
                        if order.pick_up():
                            player.take_order(order)
                            picked_orders.append(order)
        
        return picked_orders
    
    def process_dropoff_collisions(self, player, order_manager):
        completed_orders = []
        
        for order in player.current_orders:
            if order.status == OrderStatus.PICKED:
                if self.check_player_waypoint_collision(
                    player, order.dropoff_pos, order.waypoint_radius
                ):
                    if order.complete():
                        player.remove_order(order)
                        completed_orders.append(order)
        
        return completed_orders
    
    def check_player_danger_zone(self, player, game_map):
        return game_map.is_in_danger_zone(player.x, player.y)
    
    def get_slow_factor(self, player, game_map):
        return game_map.get_slow_factor_at(player.x, player.y)
    
    def update_and_process_interactions(self, player, order_manager, game_map, delta_time):
        slow_factor = self.get_slow_factor(player, game_map)
        
        picked_orders = self.process_pickup_collisions(player, order_manager, game_map)
        completed_orders = self.process_dropoff_collisions(player, order_manager)
        
        return {
            "picked": picked_orders,
            "completed": completed_orders,
            "slow_factor": slow_factor,
            "in_danger": slow_factor < 1.0
        }

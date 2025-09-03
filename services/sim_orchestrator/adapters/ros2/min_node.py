from __future__ import annotations

# Minimal ROS2 node (optional). Works only if rclpy is installed.
import os
try:
    import rclpy
    from rclpy.node import Node
    HAS_ROS2 = True
except Exception:
    HAS_ROS2 = False

def start_node():
    if not HAS_ROS2:
        return False
    rclpy.init()
    class Heartbeat(Node):
        def __init__(self):
            super().__init__('nereus_heartbeat')
            self.timer = self.create_timer(1.0, self._tick)
            self.count = 0
        def _tick(self):
            self.count += 1
            self.get_logger().info(f'HB {self.count}')
    node = Heartbeat()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
    return True

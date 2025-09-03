
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, Bool
from sensor_msgs.msg import Imu

class MotorRegenerationNode(Node):
    def __init__(self):
        super().__init__('motor_regeneration')
        self.subscription = self.create_subscription(Imu, '/imu/data', self.imu_callback, 10)
        self.sub_battery = self.create_subscription(Float32, '/battery/percentage', self.battery_callback, 10)
        self.pub_regen = self.create_publisher(Bool, '/motor/regen_enable', 10)

        self.last_velocity = 0.0
        self.battery_level = 100.0

    def battery_callback(self, msg):
        self.battery_level = msg.data

    def imu_callback(self, msg):
        linear_velocity = msg.linear_acceleration.x

        # Detección de desaceleración y batería no llena
        if self.battery_level < 95.0 and linear_velocity < self.last_velocity - 0.1:
            self.pub_regen.publish(Bool(data=True))
            self.get_logger().info("Regeneración activada")
        else:
            self.pub_regen.publish(Bool(data=False))

        self.last_velocity = linear_velocity

def main(args=None):
    rclpy.init(args=args)
    node = MotorRegenerationNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

# --- PID extension for regeneration (auto-appended) ---

try:
    import yaml, time
    from .regen_pid import PID
    from apps.energyd.thermal_guard import ThermalGuard
    _regen_cfg = yaml.safe_load(open("data/configs/regen_pid.yaml","r",encoding="utf-8"))
    _pid = PID(_regen_cfg.get("kp",0.6), _regen_cfg.get("ki",0.1), _regen_cfg.get("kd",0.0), 0.0, 1.0)
    _tguard = ThermalGuard()
    # Nota: el nodo original publica Bool enable; aquí se sugiere publicar duty/level si se cablea el ESC
    # Para compatibilidad, mantenemos enable y agregamos nivel sugerido en BUS_OUT
    def _regen_pid_step(batt_pct, regen_target, motor_temp_c, regen_measured_a, dt=0.1):
        if not _tguard.allow_regen(motor_temp_c): 
            return {"enable": False, "level": 0.0}
        target_a = min(float(_regen_cfg.get("imax_a",8.0)), max(0.0, (100.0-batt_pct)/10.0))
        u = _pid.step(target_a, regen_measured_a, dt)
        return {"enable": True if regen_target else False, "level": float(u)}
except Exception as _e:
    pass

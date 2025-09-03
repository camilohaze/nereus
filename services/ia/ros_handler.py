import os
USE_ROS = os.getenv("USE_ROS", "0") == "1"
try:
    if USE_ROS:
        import rclpy
        from rclpy.node import Node
        from std_msgs.msg import String
        import threading, json

        class IANode(Node):
            def __init__(self, model_loader):
                super().__init__('ia_node')
                self.model_loader = model_loader
                self.pub = self.create_publisher(String, 'ia_decision', 10)
                self.sub = self.create_subscription(String, 'ia_input', self._on_input, 10)

            def _on_input(self, msg):
                try:
                    payload = json.loads(msg.data)
                    task = payload.get("task", "nav_policy")
                    features = payload.get("features", {})
                    model, env = self.model_loader(features, task=task)
                    if isinstance(features, dict):
                        keys = sorted(features.keys())
                        vec = [features[k] for k in keys]
                    else:
                        vec = list(features)
                    pred = model.predict([vec])[0]
                    out = {"task": task, "env": env, "prediction": pred}
                    resp = String()
                    resp.data = json.dumps(out)
                    self.pub.publish(resp)
                except Exception as e:
                    self.get_logger().error(f"IA inference error: {e}")

        def run_ros_node(model_loader):
            def _spin():
                try:
                    rclpy.init()
                    node = IANode(model_loader)
                    rclpy.spin(node)
                    node.destroy_node()
                finally:
                    try:
                        rclpy.shutdown()
                    except Exception:
                        pass
            th = threading.Thread(target=_spin, daemon=True)
            th.start()
    else:
        def run_ros_node(model_loader):
            return
except Exception:
    # Si ROS no está disponible
    def run_ros_node(model_loader):
        return

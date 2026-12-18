#!/usr/bin/env python3
from time import monotonic

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64


# Углы j1 ... j6 в радианах
POSES = [
    (0.0, 0.35, 0.45, 0.0, -0.5, 0.0),
    (1.2, 0.15, 0.30, 0.9, 0.6, 1.0),
    (0.7, -0.25, 0.45, 0.0, 0.35, -0.4),
    (-1.0, 0.45, -0.3, -0.8, -0.7, -1.2),
    (-1.3, -0.2, 0.55, 0.0, 0.3, 0.5),
    (0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
]


class ArmDemo(Node):
    def __init__(self):
        super().__init__("arm_demo")
        self.commands = {
            f"j{i}": self.create_publisher(Float64, f"/arm/j{i}", 1)
            for i in range(1, 7)
        }
        self.angles = {}
        self.create_subscription(JointState, "/joint_states", self.read_angles,
                                 qos_profile_sensor_data)

    def read_angles(self, msg):
        self.angles = dict(zip(msg.name, msg.position))

    def move(self, pose):
        print("Цель:", *pose, flush=True)
        deadline = monotonic() + 20
        while monotonic() < deadline:
            for publisher, angle in zip(self.commands.values(), pose):
                publisher.publish(Float64(data=angle))
            rclpy.spin_once(self, timeout_sec=0.1)
            if all(name in self.angles and abs(self.angles[name] - angle) < 0.01
                   for name, angle in zip(self.commands, pose)):
                return
        raise SystemExit("За 20 с цель не достигнута. Проверьте /joint_states и мост.")


def main():
    rclpy.init()
    node = ArmDemo()
    try:
        for pose in POSES:
            node.move(pose)
        print("Все положения подтверждены по /joint_states")
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import time
from collections import deque
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import cv2
import numpy as np


class DashboardNode(Node):
    def __init__(self):
        super().__init__('dashboard_node')

        self.declare_parameter('history_length', 120)
        self.declare_parameter('cmd_vel_topic', '/cmd_vel')

        self.history_len = self.get_parameter('history_length').value
        cmd_vel_topic = self.get_parameter('cmd_vel_topic').value

        self.subscription = self.create_subscription(
            Twist, cmd_vel_topic, self.cmd_vel_callback, 10
        )

        self.linear_vel = deque([0.0] * self.history_len, maxlen=self.history_len)
        self.position_x = deque([0.0] * self.history_len, maxlen=self.history_len)

        self.current_vel = 0.0
        self.current_pos = 0.0
        self.last_time = time.time()

        self.window_name = 'FossBot Real-Time Telemetry Dashboard'
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.window_name, 640, 400)

        self.timer = self.create_timer(0.1, self.update_dashboard)
        self.get_logger().info('Ultraszybki Dashboard OpenCV uruchomiony!')

    def cmd_vel_callback(self, msg):
        self.current_vel = msg.linear.x

    def draw_plot(self, canvas, data, top_y, bottom_y, min_val, max_val, color, title, unit):
        w = canvas.shape[1]
        margin_x = 60
        plot_w = w - margin_x - 20
        plot_h = bottom_y - top_y

        cv2.rectangle(canvas, (margin_x, top_y), (margin_x + plot_w, bottom_y), (35, 35, 35), -1)
        cv2.rectangle(canvas, (margin_x, top_y), (margin_x + plot_w, bottom_y), (100, 100, 100), 1)

        if min_val < 0 < max_val:
            zero_y = int(bottom_y - ((0 - min_val) / (max_val - min_val)) * plot_h)
            cv2.line(canvas, (margin_x, zero_y), (margin_x + plot_w, zero_y), (80, 80, 80), 1)

        pts = []
        for i, val in enumerate(data):
            x = int(margin_x + (i / max(1, len(data) - 1)) * plot_w)
            norm = (val - min_val) / (max_val - min_val) if max_val != min_val else 0.5
            norm = max(0.0, min(1.0, norm))
            y = int(bottom_y - norm * plot_h)
            pts.append((x, y))

        if len(pts) > 1:
            cv2.polylines(canvas, [np.array(pts, dtype=np.int32)], False, color, 2, cv2.LINE_AA)

        curr_val = data[-1] if data else 0.0
        cv2.putText(canvas, f"{title}: {curr_val:.2f} {unit}", (margin_x, top_y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (240, 240, 240), 1, cv2.LINE_AA)
        cv2.putText(canvas, f"{max_val:.1f}", (10, top_y + 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180, 180, 180), 1)
        cv2.putText(canvas, f"{min_val:.1f}", (10, bottom_y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180, 180, 180), 1)

    def update_dashboard(self):
        now = time.time()
        dt = now - self.last_time
        self.last_time = now

        self.current_pos += self.current_vel * dt
        self.linear_vel.append(self.current_vel)
        self.position_x.append(self.current_pos)

        canvas = np.full((420, 640, 3), 20, dtype=np.uint8)

        self.draw_plot(canvas, self.linear_vel, 40, 190, -0.5, 0.5,
                       (255, 200, 0), "Sygnal 1 - Predkosc liniowa (linear.x)", "m/s")

        min_p = min(self.position_x) - 0.5
        max_p = max(self.position_x) + 0.5
        self.draw_plot(canvas, self.position_x, 240, 390, min_p, max_p,
                       (0, 255, 100), "Sygnal 2 - Pozycja robota X", "m")

        cv2.imshow(self.window_name, canvas)
        cv2.waitKey(1)


def main(args=None):
    rclpy.init(args=args)
    node = DashboardNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

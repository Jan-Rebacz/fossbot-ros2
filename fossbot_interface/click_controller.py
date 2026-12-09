#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np


class ClickControllerNode(Node):
    def __init__(self):
        super().__init__('click_controller')

        # Deklaracja parametrów (konfigurowalnych z poziomu pliku launch)
        self.declare_parameter('forward_speed', 0.25)
        self.declare_parameter('backward_speed', -0.25)
        self.declare_parameter('cmd_vel_topic', '/cmd_vel')
        self.declare_parameter('image_topic', '/camera/image_raw')

        self.forward_speed = self.get_parameter('forward_speed').value
        self.backward_speed = self.get_parameter('backward_speed').value
        cmd_vel_topic = self.get_parameter('cmd_vel_topic').value
        image_topic = self.get_parameter('image_topic').value

        # Publisher sterujący robotem oraz subskrybent obrazu z kamery
        self.publisher_ = self.create_publisher(Twist, cmd_vel_topic, 10)
        self.subscription = self.create_subscription(
            Image, image_topic, self.image_callback, 10
        )

        self.bridge = CvBridge()
        self.current_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        self.current_velocity = 0.0
        self.last_click = None

        self.window_name = 'FossBot Click Controller'
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.window_name, 640, 480)
        cv2.setMouseCallback(self.window_name, self.mouse_callback)

        # Timer 10 Hz odświeżający okno oraz publikujący komendy /cmd_vel
        self.timer = self.create_timer(0.1, self.timer_callback)
        self.get_logger().info(
            f'Uruchomiono ClickController (image_topic={image_topic}, forward={self.forward_speed}, backward={self.backward_speed})'
        )

    def image_callback(self, msg):
        try:
            self.current_frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'Blad konwersji obrazu: {e}')

    def mouse_callback(self, event, x, y, flags, param):
        h, w, _ = self.current_frame.shape
        center_y = h // 2

        if event == cv2.EVENT_LBUTTONDOWN:
            self.last_click = (x, y)
            if y < center_y:
                self.current_velocity = float(self.forward_speed)
                self.get_logger().info(f'Klikniecie POWYZEJ srodka (y={y}) -> JAZDA DO PRZODU')
            else:
                self.current_velocity = float(self.backward_speed)
                self.get_logger().info(f'Klikniecie PONIZEJ srodka (y={y}) -> JAZDA DO TYLU')
        elif event == cv2.EVENT_RBUTTONDOWN:
            self.current_velocity = 0.0
            self.last_click = None
            self.get_logger().info('Klikniecie PPM -> STOP')

    def timer_callback(self):
        msg = Twist()
        msg.linear.x = self.current_velocity
        msg.angular.z = 0.0
        self.publisher_.publish(msg)

        display = self.current_frame.copy()
        h, w, _ = display.shape
        center_y = h // 2

        cv2.line(display, (0, center_y), (w, center_y), (0, 255, 255), 2)
        cv2.putText(display, 'POWYZEJ: PRZOD (LPM) | STOP (PPM)', (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.putText(display, 'PONIZEJ: TYL (LPM)', (10, h - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        cv2.putText(display, f'Predkosc linear.x: {self.current_velocity:.2f} m/s',
                    (10, center_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        if self.last_click is not None:
            cv2.circle(display, self.last_click, 8, (255, 0, 255), -1)

        cv2.imshow(self.window_name, display)
        cv2.waitKey(1)


def main(args=None):
    rclpy.init(args=args)
    node = ClickControllerNode()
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

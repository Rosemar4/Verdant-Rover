
import socket
import time
import math

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan


class GestureController(Node):

    def __init__(self):
        super().__init__('gesture_controller')

        self.publisher = self.create_publisher(
            Twist, '/cmd_vel', 10
        )

        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            qos_profile_sensor_data
        )

        self.sock = socket.socket(
            socket.AF_INET, socket.SOCK_DGRAM
        )
        self.sock.bind(('0.0.0.0', 5005))
        self.sock.setblocking(False)

        self.command = 'STOP'
        self.last_command_time = 0.0
        self.last_scan_time = 0.0

        self.front = float('inf')
        self.rear = float('inf')
        self.nearest = float('inf')

        self.linear_speed = 0.3
        self.angular_speed = 0.5
        self.safe_distance = 1.0

        self.previous_status = None

        self.timer = self.create_timer(
            0.1, self.control_loop
        )

        self.get_logger().info(
            'GestureFarm controller ready'
        )

    def scan_callback(self, msg):

        front = []
        rear = []
        all_distances = []

        for i, distance in enumerate(msg.ranges):

            if math.isnan(distance):
                continue

            if distance == -float('inf'):
                distance = 0.0

            if distance < msg.range_min:
                distance = 0.0

            if distance > msg.range_max:
                distance = float('inf')

            angle = msg.angle_min + i * msg.angle_increment

            angle = math.atan2(
                math.sin(angle), math.cos(angle)
            )

            all_distances.append(distance)

            if abs(angle) <= math.radians(35):
                front.append(distance)

            if abs(angle) >= math.radians(145):
                rear.append(distance)

        if not front or not rear or not all_distances:
            return

        self.front = min(front)
        self.rear = min(rear)
        self.nearest = min(all_distances)

        self.last_scan_time = time.monotonic()

    def control_loop(self):

        # Receive the latest gesture command
        for _ in range(100):
            try:
                data, _ = self.sock.recvfrom(1024)
                command = data.decode(
                    errors='ignore'
                ).strip()

                if command in [
                    'FORWARD', 'BACKWARD',
                    'LEFT', 'RIGHT', 'STOP'
                ]:
                    self.command = command
                    self.last_command_time = time.monotonic()

            except BlockingIOError:
                break

        now = time.monotonic()

        twist = Twist()
        status = self.command

        # Communication watchdog
        if now - self.last_command_time > 0.7:
            status = 'STOP: No gesture signal'

        # LiDAR watchdog
        elif now - self.last_scan_time > 1.0:
            status = 'STOP: No recent LiDAR data'

        elif self.command == 'FORWARD':

            if self.front > self.safe_distance:
                twist.linear.x = self.linear_speed
            else:
                status = 'BLOCKED: Front obstacle'

        elif self.command == 'BACKWARD':

            if self.rear > 1.2:
                twist.linear.x = -self.linear_speed
            else:
                status = 'BLOCKED: Rear obstacle'

        elif self.command == 'LEFT':

            if self.nearest > 0.9:
                twist.angular.z = self.angular_speed
            else:
                status = 'BLOCKED: Turning clearance'

        elif self.command == 'RIGHT':

            if self.nearest > 0.9:
                twist.angular.z = -self.angular_speed
            else:
                status = 'BLOCKED: Turning clearance'

        self.publisher.publish(twist)

        if status != self.previous_status:
            self.get_logger().info(status)
            self.previous_status = status


def main():
    rclpy.init()
    node = GestureController()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        if rclpy.ok():
            node.publisher.publish(Twist())

        node.sock.close()
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()

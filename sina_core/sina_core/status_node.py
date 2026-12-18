"""Publish OB-3K status once per second."""
import time

import rclpy
from rclpy.node import Node
from sina_core.status import build_status
from std_msgs.msg import String


class StatusNode(Node):
    """Publish a status line on /sina/status."""

    def __init__(self):
        super().__init__('status_node')
        self.declare_parameter('robot_name', 'OB-3K')
        self.robot_name = self.get_parameter('robot_name').value
        self.start_time = time.monotonic()
        self.publisher = self.create_publisher(String, '/sina/status', 10)
        self.create_timer(1.0, self.publish_status)

    def publish_status(self):
        """Publish the current status."""
        msg = String()
        msg.data = build_status(self.robot_name, time.monotonic() - self.start_time)
        self.publisher.publish(msg)


def main(args=None):
    """Run the status node."""
    rclpy.init(args=args)
    node = StatusNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

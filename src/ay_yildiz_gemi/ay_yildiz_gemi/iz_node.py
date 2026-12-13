"""Geminin gectigi yolu nav_msgs/Path olarak yayinlar (RViz'de cizim icin)."""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry, Path


class IzNode(Node):
    def __init__(self):
        super().__init__('iz_node')
        self.path = Path()
        self.path.header.frame_id = 'odom'
        self.son = None
        self.pub = self.create_publisher(Path, 'gemi_izi', 10)
        self.create_subscription(Odometry, 'odom', self.odom_cb, 10)

    def odom_cb(self, msg):
        p = msg.pose.pose.position
        # Gemi kipirdamiyorsa ayni noktayi tekrar ekleme
        if self.son and abs(p.x - self.son[0]) < 0.02 and abs(p.y - self.son[1]) < 0.02:
            return
        self.son = (p.x, p.y)
        pose = PoseStamped()
        pose.header = msg.header
        pose.header.frame_id = 'odom'
        pose.pose = msg.pose.pose
        self.path.poses.append(pose)
        self.path.header.stamp = msg.header.stamp
        self.pub.publish(self.path)


def main(args=None):
    rclpy.init(args=args)
    node = IzNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
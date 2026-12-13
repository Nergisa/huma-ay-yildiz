"""Node 1: Sadece hilal rotasini cizer."""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

from ay_yildiz_gemi import rota
from ay_yildiz_gemi.kontrol import hiz_hesapla, yaw_hesapla, VARIS_TOLERANSI


class HilalNode(Node):
    def __init__(self):
        super().__init__('hilal_node')
        self.noktalar = rota.hilal_noktalari()
        self.hedef_index = 1   # 0. nokta baslangic, gemi zaten orada
        self.konum = None      # (x, y, yaw) - odom gelene kadar bos
        self.bitti = False

        # Publisher: hiz komutlarini /cmd_vel'e yazar
        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        # Subscriber: her /odom mesajinda odom_cb fonksiyonu calisir
        self.create_subscription(Odometry, 'odom', self.odom_cb, 10)
        # Timer: dongu fonksiyonunu saniyede 20 kez calistirir
        self.create_timer(0.05, self.dongu)
        self.get_logger().info(f'Hilal rotasi hazir: {len(self.noktalar)} nokta.')

    def odom_cb(self, msg):
        p = msg.pose.pose
        self.konum = (p.position.x, p.position.y, yaw_hesapla(p.orientation))

    def dongu(self):
        if self.konum is None or self.bitti:
            return
        x, y, yaw = self.konum
        dogrusal, acisal, mesafe = hiz_hesapla(x, y, yaw, self.noktalar[self.hedef_index])

        if mesafe < VARIS_TOLERANSI:
            self.hedef_index += 1
            if self.hedef_index >= len(self.noktalar):
                self.bitti = True
                self.cmd_pub.publish(Twist())  # bos Twist = dur
                self.get_logger().info('Hilal tamamlandi!')
            return

        cmd = Twist()
        cmd.linear.x = dogrusal
        cmd.angular.z = acisal
        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = HilalNode()
    try:
        rclpy.spin(node)   # node'u calisir tut, callback'leri isle
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
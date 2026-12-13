"""Node 2: Sadece yildiz rotasini cizer.

/hilal_bitti mesajini bekler. Gelince yildizi cizmeye baslar.
Yildizin her dis ucunda durur ve /yildiz_devam servisi (std_srvs/Trigger)
cagrilana kadar bekler. Bu servis rqt -> Service Caller ile cagrilir.
Hareket boyunca /kalan_mesafe topic'ine kalan yolu yayinlar.
"""
import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from std_msgs.msg import Bool, Float32
from std_srvs.srv import Trigger

from ay_yildiz_gemi import rota
from ay_yildiz_gemi.kontrol import hiz_hesapla, yaw_hesapla, VARIS_TOLERANSI


class YildizNode(Node):
    def __init__(self):
        super().__init__('yildiz_node')
        self.noktalar, self.uc_mu = rota.yildiz_noktalari()
        self.hedef_index = 0   # once yildizin ilk ucuna git
        self.konum = None
        self.basladi = False
        self.bekliyor = False
        self.bitti = False

        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.kalan_pub = self.create_publisher(Float32, 'kalan_mesafe', 10)
        self.create_subscription(Bool, 'hilal_bitti', self.hilal_bitti_cb, 10)
        self.create_subscription(Odometry, 'odom', self.odom_cb, 10)
        self.create_service(Trigger, 'yildiz_devam', self.devam_cb)
        self.create_timer(0.05, self.dongu)
        self.get_logger().info('Yildiz node hazir. Hilalin bitmesi bekleniyor...')

    def odom_cb(self, msg):
        p = msg.pose.pose
        self.konum = (p.position.x, p.position.y, yaw_hesapla(p.orientation))

    def hilal_bitti_cb(self, msg):
        if msg.data and not self.basladi:
            self.basladi = True
            self.get_logger().info('Hilal bitti sinyali alindi, yildiz basliyor!')

    def devam_cb(self, request, response):
        if self.bekliyor:
            self.bekliyor = False
            response.success = True
            response.message = 'Devam ediliyor.'
            self.get_logger().info('Servis cagrildi, devam ediliyor.')
        else:
            response.success = False
            response.message = 'Gemi su an bir kosede beklemiyor.'
        return response

    def kalan_mesafe(self, x, y):
        kalan = math.dist((x, y), self.noktalar[self.hedef_index])
        return kalan + rota.yol_uzunlugu(self.noktalar[self.hedef_index:])

    def dongu(self):
        if not self.basladi or self.konum is None or self.bitti:
            return
        x, y, yaw = self.konum
        self.kalan_pub.publish(Float32(data=float(self.kalan_mesafe(x, y))))
        if self.bekliyor:
            self.cmd_pub.publish(Twist())
            return

        dogrusal, acisal, mesafe = hiz_hesapla(x, y, yaw, self.noktalar[self.hedef_index])
        if mesafe < VARIS_TOLERANSI:
            self.noktaya_varildi()
            return

        cmd = Twist()
        cmd.linear.x = dogrusal
        cmd.angular.z = acisal
        self.cmd_pub.publish(cmd)

    def noktaya_varildi(self):
        self.cmd_pub.publish(Twist())
        son_nokta = self.hedef_index == len(self.noktalar) - 1
        if son_nokta:
            self.bitti = True
            self.kalan_pub.publish(Float32(data=0.0))
            self.get_logger().info('Yildiz tamamlandi! Ay-Yildiz rotasi bitti.')
            return
        if self.uc_mu[self.hedef_index]:
            self.bekliyor = True
            uc_no = self.hedef_index // 2 + 1
            self.get_logger().info(
                f'{uc_no}. uca varildi. Devam icin rqt uzerinden /yildiz_devam servisini cagirin.')
        self.hedef_index += 1


def main(args=None):
    rclpy.init(args=args)
    node = YildizNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

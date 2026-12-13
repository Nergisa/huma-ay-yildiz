"""Node 1: Sadece hilal rotasini cizer.

Hilal bitince /hilal_bitti topic'ine True yayinlar; bu mesaj yildiz_node'u baslatir.
Hareket boyunca /kalan_mesafe topic'ine tum rotanin (hilal + yildiz) kalan
uzunlugunu yayinlar.
"""
import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from std_msgs.msg import Bool, Float32

from ay_yildiz_gemi import rota
from ay_yildiz_gemi.kontrol import hiz_hesapla, yaw_hesapla, VARIS_TOLERANSI


class HilalNode(Node):
    def __init__(self):
        super().__init__('hilal_node')
        self.noktalar = rota.hilal_noktalari()
        yildiz, _ = rota.yildiz_noktalari()
        # Hilal bitince yildizin ilk kosesine gecis + yildizin kendisi
        self.sonraki_rota_uzunlugu = (math.dist(self.noktalar[-1], yildiz[0])
                                      + rota.yol_uzunlugu(yildiz))
        self.hedef_index = 1   # 0. nokta baslangic noktasi, gemi zaten orada
        self.konum = None
        self.bitti = False

        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.kalan_pub = self.create_publisher(Float32, 'kalan_mesafe', 10)
        self.bitti_pub = self.create_publisher(Bool, 'hilal_bitti', 10)
        self.create_subscription(Odometry, 'odom', self.odom_cb, 10)
        self.create_timer(0.05, self.dongu)  # 20 Hz
        self.get_logger().info(f'Hilal rotasi hazir: {len(self.noktalar)} nokta. Odom bekleniyor...')

    def odom_cb(self, msg):
        p = msg.pose.pose
        self.konum = (p.position.x, p.position.y, yaw_hesapla(p.orientation))

    def kalan_mesafe(self, x, y):
        hedef = self.noktalar[self.hedef_index]
        kalan = math.dist((x, y), hedef)
        kalan += rota.yol_uzunlugu(self.noktalar[self.hedef_index:])
        return kalan + self.sonraki_rota_uzunlugu

    def dongu(self):
        if self.bitti:
            # Bitis sinyalini surekli tekrarla: yildiz_node gec baslasa bile duyar
            self.bitti_pub.publish(Bool(data=True))
            return
        if self.konum is None:
            return
        x, y, yaw = self.konum
        dogrusal, acisal, mesafe = hiz_hesapla(x, y, yaw, self.noktalar[self.hedef_index])

        if mesafe < VARIS_TOLERANSI:
            self.hedef_index += 1
            if self.hedef_index >= len(self.noktalar):
                self.hilali_bitir()
            return

        cmd = Twist()
        cmd.linear.x = dogrusal
        cmd.angular.z = acisal
        self.cmd_pub.publish(cmd)
        self.kalan_pub.publish(Float32(data=float(self.kalan_mesafe(x, y))))

    def hilali_bitir(self):
        self.bitti = True
        self.cmd_pub.publish(Twist())  # dur
        self.kalan_pub.publish(Float32(data=float(self.sonraki_rota_uzunlugu)))
        self.get_logger().info('Hilal tamamlandi! /hilal_bitti sinyali yayinlaniyor.')


def main(args=None):
    rclpy.init(args=args)
    node = HilalNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

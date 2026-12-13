Ay-Yıldız Çizen Gemi (ROS 2 + Gazebo)

Bu projede Gazebo'daki bir gemi modeline, iki ayrı ROS 2 node'u kullanarak
Türk bayrağındaki ay-yıldızı çizdirdim. Ubuntu 20.04, ROS 2 Foxy ve
Gazebo 11 kullandım, her şeyi UTM sanal makinesinde çalıştırdım.

Nasıl çalışıyor?

İlk node (hilal_node) gemiyi hilal şeklinde dolaştırıyor ve işi bitince
/hilal_bitti topic'ine mesaj atıyor. İkinci node (yildiz_node) bu mesajı
bekliyor, mesaj gelince yıldızı çizmeye başlıyor. Yıldızın her ucunda durup
/yildiz_devam servisinin çağrılmasını bekliyor; bunu rqt'deki Service
Caller ile yapıyorum. İki node da rotanın kalan uzunluğunu /kalan_mesafe
topic'ine yayınlıyor.

Gazebo arkasında iz bırakmadığı için geminin yolunu iz_node ile RViz'de
çizdirdim. Gemi modelini de kendim yazdım (urdf/gemi.urdf). Hareket için
Gazebo'nun planar_move eklentisini kullandım, su fiziği yok.

Çalıştırmak için:

```bash
cd ~/huma_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch ay_yildiz_gemi ay_yildiz.launch.py
```
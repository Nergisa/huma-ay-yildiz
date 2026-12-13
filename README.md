# HÜMA Otonomi Görevi 1 – Gazebo'da Gemi ile Ay-Yıldız Çizimi

ROS 2 Foxy ve Gazebo 11 kullanılarak, Gazebo içindeki bir gemi modelinin
Türk bayrağındaki Ay-Yıldız şeklini çizmesi.

**Hazırlayan:** Nergis Sezgin – Gazi Üniversitesi, HÜMA İKA Takımı

## Ortam
- Ubuntu 20.04 (arm64) – Apple M5 Mac üzerinde UTM sanal makinesi
  (Apple Silicon'da dual boot mümkün olmadığı için)
- ROS 2 Foxy, Gazebo 11 Classic, RViz2, rqt

## Paket yapısı
```
huma_ws/src/ay_yildiz_gemi/
├── ay_yildiz_gemi/
│   ├── rota.py          # Hilal ve yıldızın geometrisi (hedef noktalar)
│   ├── kontrol.py       # Ortak "noktaya git" P-kontrolcüsü
│   ├── hilal_node.py    # Node 1: hilali çizer
│   ├── yildiz_node.py   # Node 2: yıldızı çizer
│   └── iz_node.py       # Geminin izini RViz için yayınlar
├── launch/
│   ├── gemi.launch.py       # Gazebo + gemi
│   └── ay_yildiz.launch.py  # Tüm görev (tek komut)
├── urdf/gemi.urdf       # Gemi modeli (planar_move eklentisi)
├── worlds/deniz.world   # Mavi deniz zemini
└── rviz/ay_yildiz.rviz  # RViz ayarları
```

## Haberleşme
| İsim | Tür | Açıklama |
|---|---|---|
| `/cmd_vel` | topic (Twist) | Node'lar → gemi: hız komutu |
| `/odom` | topic (Odometry) | Gemi → node'lar: konum |
| `/hilal_bitti` | topic (Bool) | hilal_node → yildiz_node: "sıra sende" sinyali |
| `/kalan_mesafe` | topic (Float32) | Rotanın kalan uzunluğu (metre) |
| `/yildiz_devam` | servis (std_srvs/Trigger) | Yıldızın her ucunda beklemeyi bitirir |
| `/gemi_izi` | topic (Path) | Geminin geçtiği yol (RViz'de çizim) |

## Çalıştırma
```bash
cd ~/huma_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch ay_yildiz_gemi ay_yildiz.launch.py
```
- Gemi önce hilali çizer, bitince `/hilal_bitti` sinyaliyle yıldız node'u başlar.
- Yıldızın her ucunda gemi durur. Devam için:
  `rqt` → Plugins → Services → Service Caller → `/yildiz_devam` → Call
- Kalan mesafeyi izlemek için: `ros2 topic echo /kalan_mesafe`

## Notlar
- Görev belgesinde Turtlebot/turtlesim önerilmişti. Bu çalışmada Gazebo'da
  kendi tasarladığım basit bir gemi modeli kullanıldı. Gazebo iz bırakmadığı
  için çizim RViz'de `/gemi_izi` ile gösterilir.
- Gemi su fiziği olmadan, `planar_move` eklentisiyle düzlemde hareket eder.
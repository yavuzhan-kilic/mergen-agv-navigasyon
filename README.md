# Mergen Pars – Haritalama ve Navigasyon Ödevi

**TEKNOFEST Sanayide Robotik Uygulamalar · Otonom Forklift (AGV) · Yazılım ekibi başvuru ödevi**

Hazırlayan: Yavuzhan Kılıç
Video (2–3 dk, haritalama + hedefe gidiş + bonus): [Google Drive klasörü](https://drive.google.com/drive/folders/19EKJLFyzVV6PusUuNKQwsmllWoRP9kwm?usp=sharing)

---

## 1. Özet

TurtleBot3 (burger) simülasyonunda, Gazebo'daki `turtlebot3_world` dünyasının haritasını **SLAM Toolbox** ile çıkardım ve kaydettim (`.pgm` + `.yaml`). Ardından bu haritayı **Nav2** ile yükleyip RViz'den verdiğim hedeflere robotun engellere çarpmadan gittiğini gösterdim.

Tüm launch dosyaları, parametre dosyaları, RViz ayarı ve harita tek bir ROS 2 paketinde (`mergen_nav`) toplandı. Haritalama ve navigasyon tek komutla başlıyor. Bonus olarak robotu sırayla 3 noktaya gönderen bir Python düğümü (`waypoint_gezgini`) yazdım.

| Görev | Durum |
| --- | --- |
| Ubuntu 22.04 + ROS 2 Humble kurulumu | Tamam (Distrobox container'ında, bkz. §5) |
| TurtleBot3 + Gazebo `turtlebot3_world` | Tamam |
| SLAM Toolbox ile harita çıkarma ve kaydetme | Tamam |
| Nav2 ile hedefe engellere çarpmadan gitme | Tamam |
| Bonus: 3 noktaya sırayla giden Python düğümü | Tamam (`ros2 run mergen_nav waypoint_gezgini`, bkz. §8) |

---

## 2. Ortam

| Bileşen    | Sürüm / seçim                                                                                              |
| ---------- | ---------------------------------------------------------------------------------------------------------- |
| Ana sistem | Ubuntu 26.04 LTS (Resolute)                                                                                |
| ROS ortamı | Ubuntu 22.04.5 LTS (Jammy), **Distrobox** container'ı (`humble`)                                           |
| ROS 2      | Humble Hawksbill (deb paketleri)                                                                           |
| Simülatör  | Gazebo Classic 11                                                                                          |
| Robot      | TurtleBot3 **burger**                                                                                      |
| SLAM       | `slam_toolbox` – `online_async` modu                                                                       |
| Navigasyon | Nav2 (`turtlebot3_navigation2` üzerinden)                                                                  |
| Donanım    | Intel Core i7-13650HX, 16 GB DDR5 4800 MHz RAM, NVIDIA RTX 4060 Laptop GPU — Gazebo RTF ≈ 1.00, ~60 FPS |

---

## 3. Repo yapısı

```text
mergen-agv-navigasyon/
├── README.md
├── docs/                          # harita.png, slam.png, navigasyon.png
└── mergen_nav/                    # ROS 2 paketi (ament_python)
    ├── package.xml
    ├── setup.py
    ├── launch/
    │   ├── slam.launch.py         # Gazebo + SLAM Toolbox + RViz
    │   └── navigation.launch.py   # Gazebo + Nav2 (+ Nav2'nin RViz'i)
    ├── config/
    │   ├── slam_params.yaml       # SLAM Toolbox parametreleri
    │   ├── nav2_params.yaml       # Nav2 parametreleri (TurtleBot3 Humble burger tabanlı)
    │   └── slam.rviz              # haritalama için RViz ayarı
    ├── maps/
    │   ├── turtlebot3_world.pgm
    │   └── turtlebot3_world.yaml
    └── mergen_nav/
        └── waypoint_gezgini.py    # bonus: 3 noktaya sırayla giden düğüm
```

---

## 4. Hızlı başlangıç (başkası için)

### 4.1 Gereksinimler (Ubuntu 22.04 + ROS 2 Humble kurulu varsayılır)

```bash
sudo apt install ros-humble-gazebo-ros-pkgs 'ros-humble-turtlebot3*' \
  ros-humble-navigation2 ros-humble-nav2-bringup ros-humble-slam-toolbox \
  ros-humble-nav2-simple-commander

echo '[ -f /usr/share/gazebo/setup.sh ] && source /usr/share/gazebo/setup.sh' >> ~/.bashrc
echo 'export TURTLEBOT3_MODEL=burger' >> ~/.bashrc
echo 'export ROS_LOCALHOST_ONLY=1' >> ~/.bashrc
source ~/.bashrc
```

### 4.2 Derleme

```bash
mkdir -p ~/agv_ws/src && cd ~/agv_ws/src
git clone https://github.com/yavuzhan-kilic/mergen-agv-navigasyon.git
cd ~/agv_ws
colcon build --symlink-install
source install/setup.bash
```

### 4.3 Haritalama

```bash
# Terminal 1: Gazebo + SLAM Toolbox + RViz
ros2 launch mergen_nav slam.launch.py

# Terminal 2: klavye ile sürüş (bu terminal seçiliyken w/x/a/d, s = dur)
ros2 run turtlebot3_teleop teleop_keyboard

# Terminal 3: harita tamamlanınca, SLAM açıkken kaydet
ros2 run nav2_map_server map_saver_cli -f ~/agv_ws/src/mergen-agv-navigasyon/mergen_nav/maps/turtlebot3_world
```

### 4.4 Navigasyon

```bash
ros2 launch mergen_nav navigation.launch.py
```

RViz'de önce **2D Pose Estimate** ile robotun konumunu ve yönünü ver (lazer noktaları duvarlara oturmalı), sonra **Nav2 Goal** ile hedef seç.

### 4.5 Bonus: 3 noktalı tur

```bash
# Terminal 1
ros2 launch mergen_nav navigation.launch.py
# Terminal 2 — 2D Pose Estimate gerekmez, düğüm başlangıç konumunu kendisi veriyor
ros2 run mergen_nav waypoint_gezgini
```

### 4.6 Sorun olursa

```bash
killall -9 gzserver gzclient   # arkada eski Gazebo kaldıysa
ros2 daemon stop               # ROS eski düğüm bilgilerini tutuyorsa
```

---

## 5. Adım adım yaptıklarım

### 5.1 Ortam kurulumu

Bilgisayarımda Ubuntu 26.04 kurulu. ROS 2 Humble yalnızca Ubuntu 22.04'ü (Tier 1) desteklediği için `ros-humble-*` paketleri bu sistemde yok. Ana sistemi yeniden kurmak ya da dual boot yapmak yerine **Distrobox** ile 22.04 container'ı açtım:

```bash
sudo apt install distrobox podman
distrobox create --name humble --image ubuntu:22.04 --nvidia
distrobox enter humble
```

Container'ın içinde ROS 2 Humble'ı resmi dokümandaki deb yöntemiyle (`ros2-apt-source` paketi) kurdum ve `talker` / `listener` örnekleriyle test ettim.

Container ev klasörünü ana sistemle paylaştığı için `.bashrc`'ye eklediğim ROS satırlarını dosya var mı kontrolüyle yazdım (`[ -f ... ] && source ...`). Böylece ana sistemde terminal açınca hata vermiyorlar.

### 5.2 Simülasyon

TurtleBot3 paketlerini kaynak koddan derlemek yerine apt'ten kurdum. `turtlebot3_world` dünyasını açıp teleop ile robotu sürdüm, `/scan`, `/odom`, `/tf` ve `/cmd_vel` topic'lerini kontrol ettim.

### 5.3 Haritalama (SLAM Toolbox)

SLAM Toolbox'ı `online_async` modunda `use_sim_time:=True` ile çalıştırdım. RViz'de Fixed Frame'i `map` yaptım; Map, LaserScan, TF ve RobotModel ekranlarını ekleyip ayarı `slam.rviz` olarak kaydettim.

Robotu yavaş sürüp altıgen duvarların iç kenarlarını ve 9 sütunun çevresini dolaştım, sonunda başladığım yere dönerek döngü kapanmasını (loop closure) sağladım. Haritayı `map_saver_cli` ile kaydettim.

![SLAM Toolbox ile çıkarılan harita](docs/harita.png)

Çıkan harita 112 × 103 piksel, çözünürlük 0.05 m/piksel, yani yaklaşık 5.6 m × 5.2 m. Duvarlar kesintisiz ve 9 sütunun hepsi ayrı ayrı görünüyor.

`.yaml` dosyasındaki alanlar:

| Alan | Değer | Anlamı |
| --- | --- | --- |
| `resolution` | 0.05 | Bir pikselin metre karşılığı |
| `origin` | [-2.96, -2.58, 0] | Resmin sol alt köşesinin dünya koordinatı (x, y, açı) |
| `occupied_thresh` | 0.65 | Bu olasılığın üstü "dolu" |
| `free_thresh` | 0.25 | Bu olasılığın altı "boş"; arası "bilinmiyor" (gri) |
| `mode` | trinary | Her hücre dolu / boş / bilinmiyor |

![RViz'de haritalama](docs/slam.png)

### 5.4 Navigasyon (Nav2)

SLAM'i kapatıp Nav2'yi kaydettiğim haritayla başlattım. Önce 2D Pose Estimate ile AMCL'ye robotun başlangıç konumunu verdim, sonra Nav2 Goal ile sütunların arkasındaki noktalara hedef verdim. Navigation 2 panelinde `Navigation: active`, `Localization: active`, `Feedback: reached` görüldü; robot global costmap üzerinde planlanan yolu izleyip sütunlara çarpmadan hedefe ulaştı.

![Nav2 ile hedefe gidiş](docs/navigasyon.png)

### 5.5 Paketleme

Son olarak her şeyi `mergen_nav` paketinde topladım:

- `setup.py` içindeki `data_files`, `launch/`, `config/` ve `maps/` klasörlerini paketin `share` dizinine kopyalıyor; launch dosyaları yolları `get_package_share_directory('mergen_nav')` ile buluyor.
- `slam.launch.py`, `turtlebot3_gazebo` ve `slam_toolbox` launch dosyalarını kendi parametre dosyamla çağırıyor, RViz'i `slam.rviz` ile açıyor.
- `navigation.launch.py`, `turtlebot3_gazebo` ve `turtlebot3_navigation2` launch dosyalarını kendi haritam ve `nav2_params.yaml` ile çağırıyor.
- `package.xml`'e çalışma zamanı bağımlılıklarını (`turtlebot3_gazebo`, `slam_toolbox`, `turtlebot3_navigation2`, `rviz2`, `nav2_simple_commander`) ve MIT lisansını ekledim.

---

## 6. Kararlar ve gerekçeleri

| Karar | Alternatif | Neden bunu seçtim |
| --- | --- | --- |
| Distrobox ile Ubuntu 22.04 | Dual boot, sanal makine, ROS 2 Lyrical | Ödev Humble + 22.04 istiyor. Distrobox ana sisteme dokunmadan dakikalar içinde 22.04 sağladı, GPU ve pencereleri doğrudan kullanıyor; sanal makineye göre Gazebo çok daha hızlı. |
| TurtleBot3 paketlerini apt'ten kurmak | Kaynak koddan `colcon build` | Paketleri değiştirmem gerekmiyordu; apt derleme hatası riskini ve süreyi ortadan kaldırdı. |
| Burger modeli | Waffle / Waffle Pi | Daha küçük ve kamerasız, simülasyona daha az yük bindiriyor. 360° LiDAR'ı haritalama için yeterli. |
| SLAM Toolbox `online_async` | `online_sync` | Async mod işlemci yetişemezse eski taramaları atlıyor; harita canlı oluşurken simülasyon yavaşlamıyor. |
| `max_laser_range: 3.5` | Varsayılan değer (sensör menzilinden büyük) | Burger LiDAR'ının menzili yaklaşık 3.5 m olduğu için değeri 3.5'e çektim; SLAM sensörün ölçemeyeceği mesafeleri beklemiyor. Haritalamanın başında harita seyrek göründü, robot tam bir tur atınca boşluklar doldu ve temiz bir harita çıktı. Repodaki harita bu ayarla çıkarıldı ve navigasyonda sorunsuz kullanıldı. |
| `nav2_params.yaml` için `param/humble/burger.yaml` | `param/burger.yaml` | `turtlebot3_navigation2` paketinde iki dosya var. Kökteki dosya daha yeni ROS sürümleri için yazılmış; Humble'da launch dosyası da `humble/` altındakini kullanıyor. |
| `ROS_LOCALHOST_ONLY=1` | Varsayılan (ağdaki tüm makineler) | Simülasyon ağa ihtiyaç duymuyor; aynı ağdaki başka ROS süreçlerinin karışma ihtimalini kapatıyor (bkz. Hata 4). |
| Bonus'ta `goToPose` döngüsü | `followWaypoints` | `followWaypoints` tüm noktaları tek çağrıda yapar. Döngüyle her hedefin sonucunu ayrı kontrol edip başarısız olanı loglayarak sonrakine geçebiliyorum. |
| SLAM ve Nav2'yi ayrı launch dosyalarında çalıştırmak | Tek launch | Önce harita çıkarılıp kaydediliyor, navigasyonda AMCL bu sabit haritaya göre konum buluyor. İki mod ayrı olunca hangisinin çalıştığı net. |

---

## 7. Karşılaştığım hatalar ve çözümleri

### Hata 1 – Ana sistem Ubuntu 26.04, Humble kurulamıyor
- **Belirti:** `apt` çıktısında `resolute-updates` ve `26.04` sürümleri görünüyordu.
- **Kök sebep:** ROS 2 Humble'ın deb paketleri yalnızca Ubuntu 22.04 için var.
- **Çözüm:** Distrobox ile Ubuntu 22.04 container'ı açıp ROS'u onun içine kurdum (§5.1).

### Hata 2 – Robot teleop komutlarına tepki vermiyor
- **Belirti:** Teleop terminali hız değerlerini yazıyordu, `ros2 topic echo /cmd_vel` komutların yayınlandığını gösteriyordu ama robot ne Gazebo'da ne RViz'de hareket ediyordu.
- **Teşhis:** Gazebo'nun altındaki Real Time Factor, Sim Time ve FPS kutuları boştu: pencere açıktı ama simülasyon sunucusu (`gzserver`) çökmüştü.
- **Ek not:** Açısal hız 2.8 rad/s'de kalmıştı; haritalamada 0–0.5 aralığında tutmak gerekiyor.

### Hata 3 – `gzserver` exit code 255 ve `Entity [burger] already exists`
- **Belirti:** Gazebo her açılışta `[gzserver-1]: process has died ... exit code 255` veriyor, robotu ekleyen script de `Spawn status: Entity [burger] already exists` diyerek çıkıyordu.
- **Kök sebep:** Arkada önceki oturumdan kalan bir Gazebo süreci vardı. Yeni `gzserver` portu alamayıp çöküyor, spawn isteğine de eski sunucu cevap veriyordu. `killall` ile tam temizlenemedi.
- **Çözüm:** Bilgisayarı yeniden başlattım. Aynı ağdaki başka bir ROS sürecinin karışma ihtimaline karşı `.bashrc`'ye `export ROS_LOCALHOST_ONLY=1` ekledim. Sonrasında sorun tekrarlamadı.

### Hata 4 – Container'da `nano: command not found`
- **Sebep:** `ubuntu:22.04` imajı yalnızca temel paketlerle geliyor.
- **Çözüm:** Dosyaları `cat > dosya << 'EOF' ... EOF` ve `sed -i` ile terminalden oluşturdum/düzenledim.

### Hata 5 – `git push` reddedildi: GH007
- **Belirti:** `remote: error: GH007: Your push would publish a private email address.`
- **Kök sebep:** GitHub hesabımda e-posta gizliliği açık; commit gerçek e-posta adresimle yapılmıştı.
- **Çözüm:** `git config --global user.email` ile GitHub'ın verdiği `noreply` adresini ayarladım. Mevcut commit'i `git commit --amend --reset-author --no-edit` ile yeniden yazıp push ettim (config değişikliği eski commit'i değiştirmiyor).

### Hata 6 – Haritalama modunda "2D Goal Pose" robotu hareket ettirmiyor
- **Sebep:** `slam.launch.py` yalnızca Gazebo, SLAM ve RViz'i açıyor; hedefi dinleyip robotu götürecek Nav2 çalışmıyor.
- **Çözüm:** Hedefe gitme için `navigation.launch.py` kullanılıyor. Bu, SLAM ve navigasyonun neden ayrı modlar olduğunu anlamamı sağladı.

### Hata 7 – RViz'de Docking ve Selector panelleri yüklenemiyor
- **Belirti:** `The class required for this panel, 'nav2_rviz_plugins/Docking', could not be loaded.`
- **Kök sebep:** `turtlebot3_navigation2` paketinin RViz ayarı, daha yeni Nav2 sürümlerinde olan panelleri çağırıyor; Humble'da bu paneller yok.
- **Sonuç:** Zararsız, navigasyonu etkilemiyor.

### Küçük notlar
- `ros2 pkg create` lisans uyarısı verdi → `package.xml`'de lisansı `MIT` yaptım.
- RViz'de LaserScan'in Reliability Policy'sini `Best Effort` yaptım (sensör verisi bu QoS ile yayınlanıyor).
- Gazebo'nun "end-of-life in January 2025" uyarısı Humble ile gelen Gazebo Classic'e ait; ödev için sorun değil.

---

## 8. Bonus – `waypoint_gezgini`

`mergen_nav/mergen_nav/waypoint_gezgini.py`, Nav2'nin Python API'si `nav2_simple_commander` ile robotu sırayla 3 noktaya gönderiyor.

```bash
ros2 launch mergen_nav navigation.launch.py   # Terminal 1
ros2 run mergen_nav waypoint_gezgini          # Terminal 2
```

**Akış:**

1. `BasicNavigator()` düğümü oluşturuluyor.
2. `setInitialPose()` ile AMCL'ye başlangıç konumu veriliyor: robot `turtlebot3_world`'de (-2.0, -0.5) noktasında, +x yönüne bakarak başlıyor. Bu, RViz'deki 2D Pose Estimate'in koddaki karşılığı.
3. `waitUntilNav2Active()` ile Nav2 düğümlerinin (AMCL dahil) hazır olması bekleniyor. AMCL başlangıç konumunu almadan aktif sayılmadığı için 2. adım bundan önce geliyor.
4. Her hedef için `goToPose()` çağrılıyor; `isTaskComplete()` döngüsünde `getFeedback()` ile kalan mesafe 2 saniyede bir loglanıyor.
5. `getResult()` ile sonuç kontrol ediliyor: `SUCCEEDED` ise sayaç artıyor, `CANCELED` ya da `FAILED` ise hata loglanıp sonraki hedefe geçiliyor.
6. Sonda kaç hedefe ulaşıldığı yazdırılıyor.

**Hedefler** (`map` çerçevesinde; x, y metre, yaw radyan):

| # | x | y | yaw | Konum |
| --- | --- | --- | --- | --- |
| 1 | 0.55 | -0.55 | 0.0 | Orta sütunlar arasında |
| 2 | 1.70 | 0.00 | 1.57 | Sağ sütun grubunun arkası |
| 3 | -0.55 | 1.60 | 3.14 | Üst bölge |

Koordinatları haritadan çıkardım: sütun merkezleri x ve y eksenlerinde yaklaşık -1.1, 0 ve 1.1 m'de. Noktaları sütunların ve inflation alanının dışında, boş bölgelere koydum.

**Yön (quaternion):** Düzlemde dönüşte yalnızca z ve w değişiyor: `z = sin(yaw/2)`, `w = cos(yaw/2)`.

---

## 9. Gerçek AGV'ye geçerken değişecekler

- **Robot şekli:** Yuvarlak `robot_radius` yerine forkliftin dikdörtgen `footprint`'i; yük taşırken ölçüler değişeceği için iki ayrı footprint gerekebilir.
- **Odometri:** Gazebo'nun mükemmel odometrisi yerine enkoder + IMU füzyonu (ör. `robot_localization`).
- **LiDAR:** Montaj yüksekliği ve konumu, forkun ve yükün tarama alanını kapatıp kapatmadığı.
- **Harita:** Yarışma alanının gerçek haritası; zemin ve yansıtıcı yüzeylerin LiDAR'a etkisi.
- **Parametreler:** Hız, ivme ve hedef toleransları forkliftin dinamiğine göre yeniden ayarlanmalı.

---

## 10. Kaynaklar

- [ROS 2 Humble kurulumu – Ubuntu deb paketleri](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html)
- [TurtleBot3 e-Manual – Quick Start](https://emanual.robotis.com/docs/en/platform/turtlebot3/quick-start/)
- [TurtleBot3 e-Manual – Simülasyon](https://emanual.robotis.com/docs/en/platform/turtlebot3/simulation)
- [TurtleBot3 e-Manual – Navigasyon](https://emanual.robotis.com/docs/en/platform/turtlebot3/navigation/)
- [Nav2 dokümantasyonu](https://docs.nav2.org/)
- [SLAM Toolbox](https://github.com/SteveMacenski/slam_toolbox)

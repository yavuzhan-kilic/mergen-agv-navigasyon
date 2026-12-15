import math

import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult


def pose_olustur(nav, x, y, yaw):
    """map çerçevesinde (x, y, yaw) hedefini PoseStamped'e çevirir."""
    p = PoseStamped()
    p.header.frame_id = 'map'
    p.header.stamp = nav.get_clock().now().to_msg()
    p.pose.position.x = x
    p.pose.position.y = y
    # Düzlemde dönüş: yaw açısından quaternion
    p.pose.orientation.z = math.sin(yaw / 2.0)
    p.pose.orientation.w = math.cos(yaw / 2.0)
    return p


def main():
    rclpy.init()
    nav = BasicNavigator()

    # Robot turtlebot3_world'de (-2.0, -0.5) noktasında, +x yönüne bakarak başlar
    nav.setInitialPose(pose_olustur(nav, -2.0, -0.5, 0.0))
    nav.waitUntilNav2Active()

    # (x, y, yaw) — haritada boş alanlarda, sütunlardan uzak noktalar
    hedefler = [
        (0.55, -0.55, 0.0),
        (1.7, 0.0, 1.57),
        (-0.55, 1.6, 3.14),
    ]

    basarili = 0
    for i, (x, y, yaw) in enumerate(hedefler, start=1):
        nav.get_logger().info(f'Hedef {i}/{len(hedefler)}: x={x}, y={y}')
        nav.goToPose(pose_olustur(nav, x, y, yaw))

        while not nav.isTaskComplete():
            fb = nav.getFeedback()
            if fb:
                nav.get_logger().info(
                    f'  kalan mesafe: {fb.distance_remaining:.2f} m',
                    throttle_duration_sec=2.0)

        sonuc = nav.getResult()
        if sonuc == TaskResult.SUCCEEDED:
            basarili += 1
            nav.get_logger().info(f'Hedef {i} tamam')
        elif sonuc == TaskResult.CANCELED:
            nav.get_logger().warn(f'Hedef {i} iptal edildi, sonrakine geçiliyor')
        else:
            nav.get_logger().error(f'Hedef {i} başarısız, sonrakine geçiliyor')

    nav.get_logger().info(f'Tur bitti: {basarili}/{len(hedefler)} hedefe ulaşıldı')
    rclpy.shutdown()


if __name__ == '__main__':
    main()

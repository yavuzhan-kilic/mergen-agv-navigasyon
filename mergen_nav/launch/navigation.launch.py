import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    pkg = get_package_share_directory('mergen_nav')
    tb3_gazebo = get_package_share_directory('turtlebot3_gazebo')
    tb3_nav = get_package_share_directory('turtlebot3_navigation2')

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(tb3_gazebo, 'launch', 'turtlebot3_world.launch.py')))

    nav = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(tb3_nav, 'launch', 'navigation2.launch.py')),
        launch_arguments={
            'use_sim_time': 'True',
            'map': os.path.join(pkg, 'maps', 'turtlebot3_world.yaml'),
            'params_file': os.path.join(pkg, 'config', 'nav2_params.yaml'),
        }.items())

    return LaunchDescription([gazebo, nav])

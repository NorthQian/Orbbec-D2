"""Run the D2 driver and an optional subscriber for desktop viewing."""
from pathlib import Path

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, Shutdown
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    rotation = {'rotate_cw': ParameterValue(LaunchConfiguration('rotate_cw'), value_type=bool)}
    return LaunchDescription([
        DeclareLaunchArgument('rotate_cw', default_value='true',
                              description='Rotate clockwise and correct D2 depth/IR orientation to match RGB'),
        DeclareLaunchArgument('rviz', default_value='false',
                              description='Display RGB, depth and infrared in RViz2'),
        DeclareLaunchArgument('preview', default_value='false',
                              description='Display depth in a local OpenCV window'),
        DeclareLaunchArgument('enable_rgb', default_value='false',
                              description='Publish UVC RGB and include it in the preview'),
        DeclareLaunchArgument('enable_ir', default_value='false',
                              description='Also publish the infrared stream'),
        Node(package='orbbec_d2_camera', executable='d2_node', output='screen',
             parameters=[rotation, {'enable_ir': ParameterValue(LaunchConfiguration('enable_ir'),
                                                       value_type=bool)}],
             on_exit=[Shutdown(reason='Camera node stopped')]),
        Node(package='orbbec_d2_camera', executable='d2_rgb', output='screen',
             parameters=[rotation],
             condition=IfCondition(LaunchConfiguration('enable_rgb')),
             on_exit=[Shutdown(reason='RGB camera stopped')]),
        Node(package='rviz2', executable='rviz2', output='screen',
             arguments=['-d', str(Path(__file__).resolve().parents[1] / 'config' / 'd2.rviz')],
             condition=IfCondition(LaunchConfiguration('rviz')),
             on_exit=[Shutdown(reason='RViz closed')]),
        Node(package='orbbec_d2_camera', executable='d2_viewer', output='screen',
             parameters=[rotation, {'enable_rgb': ParameterValue(LaunchConfiguration('enable_rgb'),
                                                        value_type=bool)}],
             condition=IfCondition(LaunchConfiguration('preview')),
             on_exit=[Shutdown(reason='Viewer closed')]),
    ])

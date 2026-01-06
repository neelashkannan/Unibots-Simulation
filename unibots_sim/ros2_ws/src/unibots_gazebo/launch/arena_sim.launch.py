#!/usr/bin/env python3
"""
Unibots Arena Simulation Launch File

Launches:
- Gazebo Harmonic in headless mode with the Unibots arena
- ROS-Gazebo bridge for camera topics
- Foxglove bridge for web visualization
- Static TF publishers for camera frames
"""

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # Launch arguments
    headless_arg = DeclareLaunchArgument(
        'headless',
        default_value='true',
        description='Run Gazebo in headless mode (no GUI)'
    )
    
    foxglove_port_arg = DeclareLaunchArgument(
        'foxglove_port',
        default_value='8765',
        description='Foxglove WebSocket port'
    )

    # Get configurations
    headless = LaunchConfiguration('headless')
    foxglove_port = LaunchConfiguration('foxglove_port')

    # Gazebo world file path
    world_file = '/usr/share/gz/gz-sim8/worlds/unibots_arena.sdf'
    
    # Gazebo launch command (headless mode)
    gz_sim_headless = ExecuteProcess(
        cmd=[
            'gz', 'sim', '-s', '-r',  # -s: server only (headless), -r: run immediately
            world_file
        ],
        output='screen',
        condition=IfCondition(headless)
    )
    
    # Gazebo launch command (with GUI)
    gz_sim_gui = ExecuteProcess(
        cmd=[
            'gz', 'sim', '-r',  # -r: run immediately
            world_file
        ],
        output='screen',
        condition=UnlessCondition(headless)
    )

    # ROS-Gazebo bridge for camera images
    ros_gz_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='ros_gz_bridge',
        arguments=[
            # Arena isometric camera
            '/arena_camera/image@sensor_msgs/msg/Image@gz.msgs.Image',
            # Top-down camera
            '/topdown_camera/image@sensor_msgs/msg/Image@gz.msgs.Image',
            # Clock
            '/clock@rosgraph_msgs/msg/Clock@gz.msgs.Clock',
        ],
        output='screen'
    )

    # Image bridge for compressed images (better for Foxglove)
    ros_gz_image_bridge = Node(
        package='ros_gz_image',
        executable='image_bridge',
        name='ros_gz_image_bridge',
        arguments=[
            '/arena_camera/image',
            '/topdown_camera/image',
        ],
        output='screen'
    )

    # Foxglove bridge for web visualization
    foxglove_bridge = Node(
        package='foxglove_bridge',
        executable='foxglove_bridge',
        name='foxglove_bridge',
        parameters=[{
            'port': 8765,
            'address': '0.0.0.0',
            'send_buffer_limit': 10000000,
            'use_compression': True,
        }],
        output='screen'
    )

    # Static TF for arena frame
    static_tf_world = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='world_to_arena_tf',
        arguments=['0', '0', '0', '0', '0', '0', 'world', 'arena']
    )

    # Static TF for arena camera
    static_tf_arena_cam = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='arena_camera_tf',
        arguments=['2.5', '-2.5', '3.0', '2.356', '0', '0.6', 'world', 'arena_camera_link']
    )

    # Static TF for topdown camera
    static_tf_topdown_cam = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='topdown_camera_tf',
        arguments=['0', '0', '4.0', '0', '1.5708', '0', 'world', 'topdown_camera_link']
    )

    return LaunchDescription([
        headless_arg,
        foxglove_port_arg,
        gz_sim_headless,
        gz_sim_gui,
        ros_gz_bridge,
        ros_gz_image_bridge,
        foxglove_bridge,
        static_tf_world,
        static_tf_arena_cam,
        static_tf_topdown_cam,
    ])

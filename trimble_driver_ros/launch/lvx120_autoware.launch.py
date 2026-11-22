from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import ComposableNodeContainer, Node
from launch_ros.descriptions import ComposableNode, ParameterValue


def generate_launch_description():
    package = 'trimble_driver_ros'
    config = Path(get_package_share_directory(package)) / 'config' / 'lvx120_autoware.yaml'
    use_composition = LaunchConfiguration('use_composition')
    legacy_prefix = '/applanix/lvx_client'
    rms_source = '/trimble/lvx_client/gsof/ins_solution_rms_50'
    parameters = [
        LaunchConfiguration('config'),
        {
            'ip': ParameterValue(LaunchConfiguration('ip'), value_type=str),
            'port': ParameterValue(LaunchConfiguration('port'), value_type=int),
        },
    ]
    remappings = [
        ('~/navsat', f'{legacy_prefix}/gnss/fix'),
        ('~/autoware_orientation', f'{legacy_prefix}/autoware_orientation'),
        ('~/imu_raw', f'{legacy_prefix}/imu_raw'),
        ('~/twist_with_covariance', f'{legacy_prefix}/twist_with_covariance'),
        ('~/odom', f'{legacy_prefix}/odom'),
        ('~/gsof/ins_solution_rms_50', rms_source),
    ]

    return LaunchDescription([
        DeclareLaunchArgument('ip', description='IP address of the LVX 120 GSOF TCP server'),
        DeclareLaunchArgument('port', default_value='5017'),
        DeclareLaunchArgument('config', default_value=str(config)),
        DeclareLaunchArgument('use_composition', default_value='false'),
        DeclareLaunchArgument('launch_rms_adapter', default_value='false'),
        Node(
            package=package,
            executable='gsof_client_node',
            name='lvx_client',
            parameters=parameters,
            remappings=remappings,
            output='screen',
            condition=UnlessCondition(use_composition),
        ),
        ComposableNodeContainer(
            package='rclcpp_components',
            executable='component_container',
            name='lvx_container',
            namespace='',
            output='screen',
            condition=IfCondition(use_composition),
            composable_node_descriptions=[
                ComposableNode(
                    package=package,
                    plugin='trmb_ros::GsofClientRos',
                    name='lvx_client',
                    parameters=parameters,
                    remappings=remappings,
                ),
            ],
        ),
        Node(
            package=package,
            executable='lvx_rms_adapter',
            name='lvx_rms_adapter',
            remappings=[
                ('~/input', rms_source),
                ('~/output', f'{legacy_prefix}/gsof/ins_solution_rms_50'),
            ],
            output='screen',
            condition=IfCondition(LaunchConfiguration('launch_rms_adapter')),
        ),
    ])

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.actions import RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, FindExecutable, LaunchConfiguration, PathJoinSubstitution

from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    # Launch Arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    
    # World file with proper path resolution
    world_file = PathJoinSubstitution(
        [FindPackageShare('quadruped_gz'), 'worlds', 'empty.world']
    )
    
    # Gazebo args with proper world file path
    gz_args = LaunchConfiguration(
        'gz_args',
        default=[' -r -v 1 ', world_file]
    )

    # Get URDF via xacro
    robot_description_content = Command(
        [
            PathJoinSubstitution([FindExecutable(name='xacro')]),
            ' ',
            PathJoinSubstitution(
                [FindPackageShare('quadruped_gz'),
                 'urdf', 'robodog_leg.xacro.urdf']
            ),
        ]
    )
    robot_description = {'robot_description': robot_description_content}
    
    # Controller configuration - aligned with gz_ros2_control standard
    robot_controllers = PathJoinSubstitution(
        [
            FindPackageShare('quadruped_gz'),
            'config',
            'robodog_leg_controller.yaml',
        ]
    )

    # Nodes declaration
    node_robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_description, {'use_sim_time': use_sim_time}]
    )

    # Spawn robot in Gazebo
    gz_spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=[
            '-topic', 'robot_description',
            '-name', 'robodog',
            '-allow_renaming', 'true',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.5',
            '-R', '0.0',
            '-P', '0.0',
            '-Y', '1.57',
        ],
    )

    # Spawn joint state broadcaster
    joint_state_broadcaster_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager'],
        output='screen',
    )

    # Spawn leg controller
    leg_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['leg_controller', '--controller-manager', '/controller_manager'],
        output='screen',
    )

    # Bridge für Clock
    bridge_clock = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
        output='screen'
    )

    # Event handlers for proper startup sequence
    spawner_sequence = [
        RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=gz_spawn_entity,
                on_exit=[joint_state_broadcaster_spawner],
            )
        ),
        RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=joint_state_broadcaster_spawner,
                on_exit=[leg_controller_spawner],
            )
        ),
    ]

    return LaunchDescription([
        # Launch gazebo environment
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                [PathJoinSubstitution([FindPackageShare('ros_gz_sim'),
                                       'launch',
                                       'gz_sim.launch.py'])]),
            launch_arguments=[('gz_args', gz_args)]),
        
        # Bridge for simulation clock
        bridge_clock,
        
        # Robot State Publisher
        node_robot_state_publisher,
        
        # Spawner sequence with event handlers
        *spawner_sequence,
        
        # Spawn robot in Gazebo (triggers cascading spawners)
        gz_spawn_entity,
        
        # Launch Arguments
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='If true, use simulated clock'),
        
        DeclareLaunchArgument(
            'gz_args',
            default_value=gz_args,
            description='Gazebo launch arguments'),
    ])
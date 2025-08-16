# To run it
ros2 run motor_control_node pwm_controller

# To test the node
ros2 topic pub /pwm_commands std_msgs/msg/Int32MultiArray "{data: [1600, 1600, 1600, 1600]}"
ros2 topic pub /pwm_commands std_msgs/msg/Int32MultiArray "{data: [1400, 1400, 1400, 1400]}"
ros2 topic pub /pwm_commands std_msgs/msg/Int32MultiArray "{data: [1500, 1500, 1500, 1500]}"

# force direction
force_left: 1 newton means to the front
force_right: 1 newton means to the front
force_front: 1 newton means to the right
force_back: 1 newton means to the right
teleop.send_pwm(left_pwm, right_pwm, front_pwm, back_pwm)

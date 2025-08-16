import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32MultiArray  # Changed to Int32 for PWM values
import serial
import time

# Configuration
PORT = '/dev/ttyACM0'  # Update for Windows (e.g., 'COM3')
BAUD = 115200
PWM_MIN = 1300
PWM_MAX = 1700
PWM_STOP = 1500


class ArduinoPWMNode(Node):
    def __init__(self):
        super().__init__('arduino_pwm_controller')
        
        # Serial setup
        try:
            self.ser = serial.Serial(PORT, BAUD, timeout=1)
            time.sleep(2)  # Wait for Arduino to initialize
            self.get_logger().info(f"Connected to Arduino on {PORT} at {BAUD} baud")
        except serial.SerialException as e:
            self.get_logger().error(f"Failed to connect to Arduino: {e}")
            self.ser = None

        # Subscriber: listens to "pwm_commands" topic (4-element array of integers)
        self.subscription = self.create_subscription(
            Int32MultiArray,  # Using Int32 since PWM values are integers
            'pwm_commands',   # Renamed topic to reflect PWM commands
            self.pwm_callback,
            10  # QoS profile
        )
        self.subscription  # Prevent unused variable warning

    def pwm_callback(self, msg):
        """Process incoming PWM commands and send to Arduino after validation."""
        if self.ser is None:
            self.get_logger().warn("No serial connection - cannot send PWM")
            return

        # Expecting 4 PWM values: [left, right, front, back]
        if len(msg.data) != 4:
            self.get_logger().warn(f"Expected 4 PWM values, got {len(msg.data)}")
            return

        # Extract and validate PWM values
        pwm_values = []
        for i, pwm in enumerate(msg.data):
            # Clamp values to valid range
            if pwm < PWM_MIN or pwm > PWM_MAX:
                self.get_logger().warn(f"PWM value {pwm} out of range. Clamping to {PWM_MIN}-{PWM_MAX}")
                clamped = max(PWM_MIN, min(pwm, PWM_MAX))
                pwm_values.append(clamped)
            else:
                pwm_values.append(pwm)

        left_pwm, right_pwm, front_pwm, back_pwm = pwm_values

        # Send PWM to Arduino
        self.send_pwm(left_pwm, right_pwm, front_pwm, back_pwm)

    def send_pwm(self, left, right, front, back):
        """Send PWM values to Arduino over serial."""
        msg = f"<[{left}][{right}][{front}][{back}]>"
        try:
            self.ser.write(msg.encode())
            reply = self.ser.readline().decode().strip()
            self.get_logger().info(f"Sent: {msg} | Received: {reply}")
        except serial.SerialException as e:
            self.get_logger().error(f"Serial communication error: {e}")

    def destroy_node(self):
        """Cleanup serial connection on shutdown."""
        if self.ser and self.ser.is_open:
            # Send stop command before closing
            self.send_pwm(PWM_STOP, PWM_STOP, PWM_STOP, PWM_STOP)
            self.ser.close()
            self.get_logger().info("Serial connection closed")
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = ArduinoPWMNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
    
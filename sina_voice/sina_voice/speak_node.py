"""Say out loud whatever arrives on /sina/say."""
import subprocess

import rclpy
from rclpy.node import Node
from sina_voice.speech import clean_text, fix_pronunciation, piper_command, play_command
from std_msgs.msg import Bool, String

TOOLS = '/workspaces/isaac_ros-dev/tools'
WAV_PATH = '/tmp/obi_speech.wav'


class SpeakNode(Node):
    """Speak each message from /sina/say, one at a time."""

    def __init__(self):
        super().__init__('speak_node')
        self.declare_parameter('piper_python', TOOLS + '/piper-venv/bin/python')
        self.declare_parameter('voice_dir', TOOLS + '/voices')
        self.declare_parameter('voice', 'en_US-hfc_male-medium')
        self.declare_parameter('speaker', 'plughw:CARD=HDA,DEV=3')
        self.declare_parameter('volume', 0.5)
        self.piper_python = self.get_parameter('piper_python').value
        self.voice_dir = self.get_parameter('voice_dir').value
        self.voice = self.get_parameter('voice').value
        self.speaker = self.get_parameter('speaker').value
        self.speaking = self.create_publisher(Bool, '/sina/speaking', 10)
        self.create_subscription(String, '/sina/say', self.say, 10)

    def say(self, msg):
        """Speak one message, and show on /sina/speaking that Obi is talking."""
        text = clean_text(msg.data)
        if not text:
            return
        self.get_logger().info(f'Saying: {text}')
        spoken = fix_pronunciation(text)
        volume = self.get_parameter('volume').value
        make_wav = piper_command(
            self.piper_python, self.voice_dir, self.voice, volume, WAV_PATH, spoken)
        self.speaking.publish(Bool(data=True))
        try:
            subprocess.run(make_wav, check=True)
            subprocess.run(play_command(self.speaker, WAV_PATH), check=True)
        except (OSError, subprocess.CalledProcessError) as error:
            self.get_logger().error(f'Could not speak: {error}')
        finally:
            self.speaking.publish(Bool(data=False))


def main(args=None):
    """Run the speak node."""
    rclpy.init(args=args)
    node = SpeakNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

"""Publish on /sina/heard what people say near Obi."""
import subprocess
import threading

import rclpy
from rclpy.node import Node
from sina_voice.listening import CHUNK_BYTES, record_command, to_samples
from sina_voice.speech import clean_text
from sina_voice.speech_to_text import load_recognizer, load_voice_detector, to_text
from std_msgs.msg import Bool, String

MODELS = '/workspaces/isaac_ros-dev/tools/stt-models'


class ListenNode(Node):
    """Turn each sentence the mic picks up into text on /sina/heard."""

    def __init__(self):
        super().__init__('listen_node')
        self.declare_parameter('mic', 'plughw:CARD=U0x46d0x81b,DEV=0')
        self.declare_parameter('model_dir', MODELS + '/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8')
        self.declare_parameter('voice_detector', MODELS + '/silero_vad.onnx')
        self.declare_parameter('quiet_s', 0.6)
        self.declare_parameter('threads', 4)
        self.detector = load_voice_detector(
            self.get_parameter('voice_detector').value, self.get_parameter('quiet_s').value)
        self.recognizer = load_recognizer(
            self.get_parameter('model_dir').value, self.get_parameter('threads').value)
        self.obi_is_speaking = False
        self.heard = self.create_publisher(String, '/sina/heard', 10)
        self.create_subscription(Bool, '/sina/speaking', self.note_speaking, 10)
        self.mic = subprocess.Popen(
            record_command(self.get_parameter('mic').value), stdout=subprocess.PIPE)
        threading.Thread(target=self.listen, daemon=True).start()
        self.get_logger().info('Listening.')

    def note_speaking(self, msg):
        """Remember whether Obi is talking, so he does not listen to himself."""
        self.obi_is_speaking = msg.data

    def listen(self):
        """Read the mic for as long as it runs, and publish each finished sentence."""
        while True:
            raw = self.mic.stdout.read(CHUNK_BYTES)
            if len(raw) < CHUNK_BYTES:
                self.get_logger().error('The microphone stopped. Is another program using it?')
                return
            if self.obi_is_speaking:
                self.detector.reset()
                continue
            self.detector.accept_waveform(to_samples(raw))
            while not self.detector.empty():
                text = clean_text(to_text(self.recognizer, self.detector.front.samples))
                self.detector.pop()
                if text:
                    self.get_logger().info(f'Heard: {text}')
                    self.heard.publish(String(data=text))


def main(args=None):
    """Run the listen node."""
    rclpy.init(args=args)
    node = ListenNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.mic.terminate()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

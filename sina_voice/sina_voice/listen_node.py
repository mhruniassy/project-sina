"""Publish on /sina/heard what people say to Obi."""
import subprocess
import threading
import time

import rclpy
from rclpy.node import Node
from sina_voice.listening import CHUNK_BYTES, record_command, to_samples
from sina_voice.speech import clean_text
from sina_voice.speech_to_text import load_recognizer, load_voice_detector, to_text
from sina_voice.wake import command_after_wake, ends_conversation
from std_msgs.msg import Bool, String

MODELS = '/workspaces/isaac_ros-dev/tools/stt-models'
AWAKE_S = 8.0  # after a bare "Hey Obi", how long Obi waits for the question
ECHO_S = 0.5   # after Obi stops talking, how long the mic is still ignored


class ListenNode(Node):
    """Publish what people say after the wake phrase 'Hey Obi'."""

    def __init__(self):
        super().__init__('listen_node')
        self.declare_parameter('mic', 'plughw:CARD=U0x46d0x81b,DEV=0')
        self.declare_parameter('model_dir', MODELS + '/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8')
        self.declare_parameter('voice_detector', MODELS + '/silero_vad.onnx')
        self.declare_parameter('quiet_s', 0.6)
        self.declare_parameter('longest_s', 10.0)
        self.declare_parameter('threads', 4)
        self.declare_parameter('show_ignored', False)
        self.declare_parameter('follow_up_s', 10.0)
        self.detector = load_voice_detector(
            self.get_parameter('voice_detector').value,
            self.get_parameter('quiet_s').value,
            self.get_parameter('longest_s').value)
        self.recognizer = load_recognizer(
            self.get_parameter('model_dir').value, self.get_parameter('threads').value)
        self.obi_is_speaking = False
        self.awake_until = 0.0
        self.deaf_until = 0.0
        self.heard = self.create_publisher(String, '/sina/heard', 10)
        self.create_subscription(Bool, '/sina/speaking', self.note_speaking, 10)
        self.mic = subprocess.Popen(
            record_command(self.get_parameter('mic').value), stdout=subprocess.PIPE)
        threading.Thread(target=self.listen, daemon=True).start()
        self.get_logger().info('Listening.')

    def note_speaking(self, msg):
        """Remember whether Obi is talking, so he does not listen to himself."""
        just_finished = self.obi_is_speaking and not msg.data
        self.obi_is_speaking = msg.data
        if just_finished:
            # Stay awake for a while, so a follow-up does not need "Hey Obi" again.
            now = time.monotonic()
            self.deaf_until = now + ECHO_S
            self.awake_until = now + self.get_parameter('follow_up_s').value

    def listen(self):
        """Read the mic for as long as it runs, and publish each finished sentence."""
        while True:
            raw = self.mic.stdout.read(CHUNK_BYTES)
            if len(raw) < CHUNK_BYTES:
                self.get_logger().error('The microphone stopped. Is another program using it?')
                return
            if self.obi_is_speaking or time.monotonic() < self.deaf_until:
                self.detector.reset()
                continue
            self.detector.accept_waveform(to_samples(raw))
            while not self.detector.empty():
                text = clean_text(to_text(self.recognizer, self.detector.front.samples))
                self.detector.pop()
                if text:
                    self.handle_sentence(text)

    def handle_sentence(self, text):
        """Publish the sentence if it was said to Obi; otherwise ignore it."""
        command = command_after_wake(text)
        if command is None and time.monotonic() < self.awake_until:
            if ends_conversation(text):
                self.awake_until = 0.0
                self.get_logger().info('Conversation ended.')
                return
            command = text
        if command is None:
            if self.get_parameter('show_ignored').value:
                self.get_logger().info(f'Ignored: {text}')
        elif command == '':
            self.awake_until = time.monotonic() + AWAKE_S
            self.get_logger().info('Wake phrase heard. Waiting for the question.')
        else:
            self.awake_until = 0.0
            self.get_logger().info(f'Heard: {command}')
            self.heard.publish(String(data=command))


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

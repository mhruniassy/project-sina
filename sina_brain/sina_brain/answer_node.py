"""Answer what people ask Obi: questions come from /sina/heard, answers go to /sina/say."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
import random
from zoneinfo import ZoneInfo

import rclpy
from rclpy.node import Node
from sina_brain.answers import JOKE_ENDINGS, local_answer, remember, request_body
from sina_brain.answers import text_from_response
from sina_brain.cloud import ask_openai
from std_msgs.msg import String

THINKING = 'Let me think.'
STILL_THINKING = 'I will find the answer and get back to you.'
NO_KEY = 'I cannot answer that yet. My key for the cloud is missing.'
BAD_KEY = 'I cannot answer that. My key for the cloud was not accepted.'
NO_CLOUD = 'Sorry, I cannot reach the cloud right now.'
NO_ANSWER = 'Sorry, I could not find an answer.'
# What Obi says while the cloud is slow: (seconds to wait first, what to say).
FILLERS = ((2.5, THINKING), (6.0, STILL_THINKING))


class AnswerNode(Node):
    """Answer each question, locally when possible and through the cloud AI otherwise."""

    def __init__(self):
        super().__init__('answer_node')
        self.declare_parameter('model', 'gpt-6-luna')
        self.declare_parameter('effort', 'low')
        self.declare_parameter('key_file', '/workspaces/isaac_ros-dev/tools/openai_key')
        self.declare_parameter('time_zone', 'America/Los_Angeles')
        self.time_zone = ZoneInfo(self.get_parameter('time_zone').value)
        self.history = []
        self.cloud = ThreadPoolExecutor(max_workers=1)
        self.voice = self.create_publisher(String, '/sina/say', 10)
        self.create_subscription(String, '/sina/heard', self.answer, 10)

    def say(self, text):
        """Send one sentence to Obi's voice."""
        self.voice.publish(String(data=text))

    def answer(self, msg):
        """Answer one question."""
        question = msg.data
        reply = local_answer(question, datetime.now(self.time_zone))
        if reply is None:
            reply = self.ask_cloud(question)
        self.get_logger().info(f'Question: {question} | Answer: {reply}')
        self.say(reply)

    def ask_cloud(self, question):
        """Return the cloud AI's answer, telling the person when it takes a while."""
        key_file = Path(self.get_parameter('key_file').value)
        if not key_file.exists():
            return NO_KEY
        body = request_body(
            self.get_parameter('model').value, self.get_parameter('effort').value,
            self.history, question, random.choice(JOKE_ENDINGS))
        waiting = self.cloud.submit(ask_openai, key_file.read_text().strip(), body)
        try:
            response = self.wait_for(waiting)
        except OSError as error:
            self.get_logger().error(f'The cloud request failed: {error}')
            return BAD_KEY if getattr(error, 'code', None) == 401 else NO_CLOUD
        reply = text_from_response(response)
        if not reply:
            return NO_ANSWER
        remember(self.history, question, reply)
        return reply

    def wait_for(self, waiting):
        """Return the cloud's reply, telling the person when it takes a while."""
        for wait_s, filler in FILLERS:
            try:
                return waiting.result(timeout=wait_s)
            except TimeoutError:
                self.say(filler)
        return waiting.result()


def main(args=None):
    """Run the answer node."""
    rclpy.init(args=args)
    node = AnswerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

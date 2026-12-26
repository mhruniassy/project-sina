"""Answer what people ask Obi: questions come from /sina/heard, answers go to /sina/say."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
import random
import time
from zoneinfo import ZoneInfo

import rclpy
from rclpy.node import Node
from sina_brain.answers import JOKE_ENDINGS, local_answer, remember, request_body
from sina_brain.answers import text_from_response
from sina_brain.cloud import ask_openai, worth_retrying
from std_msgs.msg import String

THINKING = 'Let me think.'
STILL_THINKING = 'I will find the answer and get back to you.'
NO_KEY = 'I cannot answer that yet. My key for the cloud is missing.'
BAD_KEY = 'I cannot answer that. My key for the cloud was not accepted.'
REFUSED = 'Sorry, the cloud did not accept my question.'
NO_ANSWER = 'Sorry, I could not find an answer.'
LOST = 'My connection was interrupted. I am trying to reconnect, and I will get back to you.'
BACK = 'I am connected again. You asked: {question} {answer}'
GAVE_UP = 'I still cannot connect, so I could not answer your question. Please ask me again later.'
# What Obi says while the cloud is slow: (seconds to wait first, what to say).
FILLERS = ((2.5, THINKING), (6.0, STILL_THINKING))
RETRY_EVERY_S = 10.0  # how often Obi tries again after the connection is lost
RETRY_FOR_S = 120.0   # how long he keeps trying before he gives up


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
        self.unanswered = ''
        self.give_up_at = 0.0
        self.retry_timer = None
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
        if not Path(self.get_parameter('key_file').value).exists():
            return NO_KEY
        waiting = self.cloud.submit(self.send, question, 30.0)
        try:
            response = self.wait_for(waiting)
        except OSError as error:
            self.get_logger().error(f'The cloud request failed: {error}')
            if worth_retrying(error):
                self.keep_trying(question)
                return LOST
            return BAD_KEY if getattr(error, 'code', None) == 401 else REFUSED
        return self.reply_from(question, response)

    def send(self, question, timeout_s):
        """Send one question to the cloud AI and return its raw reply."""
        key = Path(self.get_parameter('key_file').value).read_text().strip()
        body = request_body(
            self.get_parameter('model').value, self.get_parameter('effort').value,
            self.history, question, random.choice(JOKE_ENDINGS))
        return ask_openai(key, body, timeout_s)

    def wait_for(self, waiting):
        """Return the cloud's reply, telling the person when it takes a while."""
        for wait_s, filler in FILLERS:
            try:
                return waiting.result(timeout=wait_s)
            except TimeoutError:
                self.say(filler)
        return waiting.result()

    def reply_from(self, question, response):
        """Return the answer text from the cloud's reply, and remember the exchange."""
        reply = text_from_response(response)
        if not reply:
            return NO_ANSWER
        remember(self.history, question, reply)
        return reply

    def keep_trying(self, question):
        """Remember the question and ask it again every few seconds."""
        self.unanswered = question
        self.give_up_at = time.monotonic() + RETRY_FOR_S
        if self.retry_timer is None:
            self.retry_timer = self.create_timer(RETRY_EVERY_S, self.try_again)

    def try_again(self):
        """Ask the unanswered question again; answer it, or give up after a while."""
        try:
            response = self.send(self.unanswered, RETRY_EVERY_S)
        except OSError:
            if time.monotonic() < self.give_up_at:
                return
            reply = GAVE_UP
        else:
            answer = self.reply_from(self.unanswered, response)
            reply = BACK.format(question=self.unanswered, answer=answer)
        self.destroy_timer(self.retry_timer)
        self.retry_timer = None
        self.get_logger().info(f'After reconnecting: {reply}')
        self.say(reply)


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

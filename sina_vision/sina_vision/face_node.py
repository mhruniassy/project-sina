"""Publish who Obi sees, and where his head should turn to look at them."""
import threading
import time

import cv2
from geometry_msgs.msg import Vector3
import numpy as np
import rclpy
from rclpy.node import Node
from sina_vision.face_models import (
    find_faces, load_detector, load_recognizer, mark, sample_of, to_jpeg)
from sina_vision.people import load_people, remember, STRANGER, usable_name, who_is
from sina_vision.viewer import Viewer
from sina_vision.watching import head_angles, Steady
from std_msgs.msg import String

TOOLS = '/workspaces/isaac_ros-dev/tools'
SPOKEN = {'': 'nobody', STRANGER: 'a stranger'}


class FaceNode(Node):
    """Watch the camera, and publish the closest person's name and direction."""

    def __init__(self):
        super().__init__('face_node')
        self.declare_parameter('camera', 0)
        self.declare_parameter('models_dir', TOOLS + '/face-models')
        self.declare_parameter('faces_dir', TOOLS + '/faces')
        self.declare_parameter('looks_per_s', 5.0)
        self.declare_parameter('sure_face', 0.9)
        self.declare_parameter('same_person', 0.363)
        self.declare_parameter('looks_to_agree', 3)
        self.declare_parameter('looks_to_learn', 10)
        self.declare_parameter('camera_fov_deg', 50.0)
        self.declare_parameter('view_port', 0)

        self.camera = cv2.VideoCapture(self.get_parameter('camera').value, cv2.CAP_V4L2)
        ok, picture = self.camera.read()
        if not ok:
            raise RuntimeError('No picture from the camera. Is another program using it?')
        self.height, self.width = picture.shape[:2]
        models_dir = self.get_parameter('models_dir').value
        self.detector = load_detector(
            models_dir, self.width, self.height, self.get_parameter('sure_face').value)
        self.recognizer = load_recognizer(models_dir)
        self.people = load_people(self.get_parameter('faces_dir').value)
        self.steady = Steady(self.get_parameter('looks_to_agree').value)
        self.learning = ''  # the name being learned, or '' when not learning
        self.learned = []   # the samples collected so far for that name
        port = self.get_parameter('view_port').value
        self.viewer = Viewer(port) if port else None

        self.person = self.create_publisher(String, '/sina/person', 10)
        self.head_target = self.create_publisher(Vector3, '/sina/head/target', 10)
        self.create_subscription(String, '/sina/learn_face', self.start_learning, 10)
        threading.Thread(target=self.watch, daemon=True).start()
        self.get_logger().info(f'Watching. I know {", ".join(self.people) or "nobody yet"}.')

    def watch(self):
        """Read the camera for as long as it runs, and look at a few pictures a second."""
        gap_s = 1.0 / self.get_parameter('looks_per_s').value
        next_look = 0.0
        while True:
            # Every picture is read, so the one looked at is always fresh.
            ok, picture = self.camera.read()
            if not ok:
                self.get_logger().error('The camera stopped. Is another program using it?')
                return
            if time.monotonic() >= next_look:
                next_look = time.monotonic() + gap_s
                self.look(picture)

    def look(self, picture):
        """Find the closest face in one picture, and publish what it tells us."""
        name = ''
        faces = find_faces(self.detector, picture)
        if faces:
            face = faces[0]
            sample = sample_of(self.recognizer, picture, face)
            name, match = who_is(sample, self.people, self.get_parameter('same_person').value)
            x, y, width, height = (float(number) for number in face[:4])
            yaw, pitch = head_angles(
                x + width / 2, y + height / 2, self.width, self.height,
                self.get_parameter('camera_fov_deg').value)
            self.head_target.publish(Vector3(y=pitch, z=yaw))
            if self.learning:
                self.learn(sample)
            if self.viewer:
                mark(picture, face, f'{name} {match:.2f}', name != STRANGER)
        if self.viewer:
            self.viewer.show(to_jpeg(picture))

        changed = self.steady.update(name)
        if changed is not None:
            self.get_logger().info(f'I see {SPOKEN.get(changed, changed)}.')
            self.person.publish(String(data=changed))

    def start_learning(self, msg):
        """Begin saving the closest face under the name in the message."""
        name = usable_name(msg.data)
        if name is None:
            self.get_logger().error(f'Cannot use "{msg.data}" as a name.')
            return
        self.learned = []
        self.learning = name
        self.get_logger().info(f'Learning the face of {name}. Look at the camera.')

    def learn(self, sample):
        """Keep one more sample of the face being learned; save them when there are enough."""
        self.learned.append(sample)
        if len(self.learned) < self.get_parameter('looks_to_learn').value:
            return
        self.people[self.learning] = remember(
            self.get_parameter('faces_dir').value, self.learning, np.array(self.learned))
        self.get_logger().info(f'Saved {len(self.learned)} looks at {self.learning}.')
        self.learning = ''


def main(args=None):
    """Run the face node."""
    rclpy.init(args=args)
    node = FaceNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

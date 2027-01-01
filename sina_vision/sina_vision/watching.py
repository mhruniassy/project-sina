"""Turn quick looks at the camera into a steady answer and a direction to look in."""
import math


class Steady:
    """
    Pass an answer on only after it has been the same several times in a row.

    One bad look must not change who Obi thinks is there. In the first camera test,
    single looks failed to match Mo a few times although he never left.
    """

    def __init__(self, needed: int) -> None:
        self.needed = needed
        self.steady = ''  # the answer last passed on; '' means nobody is there
        self.latest = ''
        self.count = 0

    def update(self, answer: str) -> str | None:
        """Take the newest answer. Return it if it just became the steady one, else None."""
        if answer != self.latest:
            self.latest = answer
            self.count = 0
        self.count += 1
        if self.count >= self.needed and answer != self.steady:
            self.steady = answer
            return answer
        return None


def head_angles(
        x: float, y: float, width: int, height: int, fov_deg: float
) -> tuple[float, float]:
    """
    Return how far the head must turn to face a point in the picture, as (yaw, pitch).

    Both are in degrees. Yaw is positive when the point is to Obi's left, and pitch is
    positive when it is above the middle. fov_deg is how wide the camera sees, from the
    left edge of the picture to the right edge.
    """
    # How far the picture is from the lens, if both are measured in pixels.
    lens_to_picture = (width / 2) / math.tan(math.radians(fov_deg / 2))
    yaw = math.degrees(math.atan((width / 2 - x) / lens_to_picture))
    pitch = math.degrees(math.atan((height / 2 - y) / lens_to_picture))
    return yaw, pitch

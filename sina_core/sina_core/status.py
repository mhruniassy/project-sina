"""Status text for OB-3K."""


def build_status(robot_name: str, uptime_s: float) -> str:
    """Return a short status line for the robot."""
    minutes, seconds = divmod(int(uptime_s), 60)
    return f'{robot_name} online, uptime {minutes}m {seconds}s'

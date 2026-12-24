# sina_voice

Obi's voice. The `speak_node` says out loud any text it receives.

| Topic | Type | Meaning |
|---|---|---|
| `/sina/say` | `std_msgs/String` | Text for Obi to say. Messages are spoken one at a time, in order. |
| `/sina/speaking` | `std_msgs/Bool` | `true` while Obi is talking, so the listening side can ignore his own voice. |

## How it works

For each message the node runs two programs:

1. **Piper** turns the text into a WAV file.
2. **aplay** plays that file on the speaker.

Piper is GPL-3.0 and this repository is Apache-2.0, so Piper is installed on its
own in `tools/` and is run as a separate program. It is never imported here.

## One-time setup (inside the container)

The container image must include `alsa-utils`, which provides `aplay`. Add it to
the Isaac ROS image layer, not by hand: packages installed by hand are lost when
the container restarts.

```
mkdir -p /workspaces/isaac_ros-dev/tools && cd /workspaces/isaac_ros-dev/tools && touch COLCON_IGNORE
python3 -m venv piper-venv && piper-venv/bin/pip install piper-tts
piper-venv/bin/python -m piper.download_voices --data-dir voices en_US-hfc_male-medium
```

## Try it

```
ros2 run sina_voice speak_node
ros2 topic pub --once /sina/say std_msgs/msg/String "{data: 'Hello, I am Obi.'}"
ros2 param set /speak_node volume 0.3
```

## Settings

| Parameter | Default |
|---|---|
| `volume` | `0.5` (1.0 is Piper's full volume; can be changed while the node runs) |
| `voice` | `en_US-hfc_male-medium` |
| `speaker` | `plughw:CARD=HDA,DEV=3` (the monitor, until the chest speaker is fitted) |
| `piper_python` | `/workspaces/isaac_ros-dev/tools/piper-venv/bin/python` |
| `voice_dir` | `/workspaces/isaac_ros-dev/tools/voices` |

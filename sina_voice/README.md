# sina_voice

Obi's voice and ears.

| Node | What it does |
|---|---|
| `speak_node` | Says out loud any text it receives. |
| `listen_node` | Listens to the microphone and publishes what people say to Obi, as text. |

| Topic | Type | Meaning |
|---|---|---|
| `/sina/say` | `std_msgs/String` | Text for Obi to say. Messages are spoken one at a time, in order. |
| `/sina/speaking` | `std_msgs/Bool` | `true` while Obi is talking. The listen node ignores the mic during that time, so Obi does not hear himself. |
| `/sina/heard` | `std_msgs/String` | One message for each sentence said to Obi, without the wake phrase. Everything else is ignored. |

## How it works

**Speaking.** For each message the speak node runs two programs:

1. **Piper** turns the text into a WAV file.
2. **aplay** plays that file on the speaker.

If the text contains the mark `[laugh]`, Obi first plays his laugh sound
(`sounds/laugh.wav`), then says the rest. The laugh is two quick high notes in Obi's
own Piper voice, a pause, and a breath made from shaped noise. To change it, replace
that file with any short WAV.

**Listening.** The listen node:

1. Runs **arecord**, which streams sound from the mic.
2. Uses a voice detector (Silero VAD) to find where each sentence starts and ends.
3. Turns each sentence into text with the Parakeet speech model.
4. Keeps the sentence only if it starts with the wake phrase "Hey Obi" (also "Hello Obi",
   "Hi Obi", "Okay Obi"). After a bare "Hey Obi", the next sentence within 8 seconds is
   kept too.
5. Stays awake for 10 seconds after Obi finishes talking, so a follow-up does not need
   the wake phrase. "Thank you", "That's all", "Goodbye" or "Stop" ends the conversation.

The speech model does not know the name "Obi" and writes it in many ways ("Hey O B",
"A or B", ...). `wake.py` holds the pattern that accepts them; its tests use the
spellings seen with real voices. Add new ones there when someone's voice is missed.

Everything runs on the Jetson, with no internet.

## Licences

Piper is GPL-3.0 and this repository is Apache-2.0, so Piper is installed on its
own in `tools/` and is run as a separate program. It is never imported here.
sherpa-onnx, which runs the voice detector and the speech model, is Apache-2.0
and is imported directly.

## One-time setup

The container image must include `alsa-utils` (for `aplay` and `arecord`),
`python3-pip` and `sherpa-onnx`. Add them to the Isaac ROS image layer, not by
hand: anything installed by hand is lost when the container restarts.

Inside the container:

```
mkdir -p /workspaces/isaac_ros-dev/tools && cd /workspaces/isaac_ros-dev/tools && touch COLCON_IGNORE
python3 -m venv piper-venv && piper-venv/bin/pip install piper-tts
piper-venv/bin/python -m piper.download_voices --data-dir voices en_US-hfc_male-medium
mkdir -p stt-models && cd stt-models
curl -L https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2 | tar xj
curl -L -O https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/silero_vad.onnx
```

## Try it

```
ros2 run sina_voice speak_node
ros2 topic pub --once /sina/say std_msgs/msg/String "{data: 'Hello, I am Obi.'}"
ros2 param set /speak_node volume 0.3

ros2 run sina_voice listen_node --ros-args -p show_ignored:=true
ros2 topic echo /sina/heard
```

## Settings

| Node | Parameter | Default |
|---|---|---|
| speak | `volume` | `0.5` (1.0 is Piper's full volume; can be changed while the node runs) |
| speak | `voice` | `en_US-hfc_male-medium` |
| speak | `speaker` | `plughw:CARD=HDA,DEV=3` (the monitor, until the chest speaker is fitted) |
| speak | `piper_python` | `/workspaces/isaac_ros-dev/tools/piper-venv/bin/python` |
| speak | `voice_dir` | `/workspaces/isaac_ros-dev/tools/voices` |
| listen | `mic` | `plughw:CARD=U0x46d0x81b,DEV=0` (the webcam, until the mic ring arrives) |
| listen | `quiet_s` | `0.6` (seconds of silence that end a sentence) |
| listen | `longest_s` | `10.0` (longest sentence, in seconds, before it is cut) |
| listen | `follow_up_s` | `10.0` (seconds Obi stays awake after he finishes talking; `0.0` turns follow-ups off) |
| listen | `show_ignored` | `false` (set to `true` to also log sentences not said to Obi, for testing) |
| listen | `threads` | `4` (processor cores the speech model may use) |
| listen | `model_dir` | `/workspaces/isaac_ros-dev/tools/stt-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8` |
| listen | `voice_detector` | `/workspaces/isaac_ros-dev/tools/stt-models/silero_vad.onnx` |

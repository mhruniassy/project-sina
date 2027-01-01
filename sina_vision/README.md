# sina_vision

Obi's eyes: who is in front of him, and where.

| Node | What it does |
|---|---|
| `face_node` | Watches the camera, recognizes the closest person, and says which way the head should turn to look at them. |

| Topic | Type | Meaning |
|---|---|---|
| `/sina/person` | `std_msgs/String` | The closest person's name, `stranger` for a face Obi does not know, or empty when nobody is there. Sent only when it changes. |
| `/sina/head/target` | `geometry_msgs/Vector3` | How far the head must turn to face that person, in degrees: `z` is yaw (positive = to Obi's left), `y` is pitch (positive = up), `x` is roll (always 0 for now). Sent on every look while a face is seen. |
| `/sina/learn_face` | `std_msgs/String` | Send a name here and the node saves the closest face under that name. |

## How it works

A few times a second the node looks at one camera picture:

1. **YuNet** finds the faces. Faces it is less than 90% sure about are ignored.
2. **SFace** turns the closest (widest) face into a sample: 128 numbers that describe it.
3. The sample is compared with the samples saved for each person. The best match wins
   if it is good enough; otherwise the face is a `stranger`.
4. The answer is published only after it has been the same three looks in a row, so one
   bad look never changes who Obi thinks is there.

To learn a person, the node saves ten looks at the closest face in
`tools/faces/<name>.npy`. Learning the same name again adds to what is saved, which helps
with glasses, a hat or different light. To forget a person, delete their file and
restart the node.

Only the samples are stored, never photos, and they stay on the Jetson, outside this
repository.

The node opens the camera itself, so no other program can use the camera while it runs.

## What was measured

First test, 25 Dec 2026, Logitech webcam at 640x480, one person, about a minute of looks:

- Finding and recognizing a face takes about 47 ms on the Jetson's processor alone.
- Sitting close (face about 215 pixels wide), looks matched at 0.72 to 0.93.
- Farthest away (face 70 pixels wide), looks still matched at about 0.7.
- Two looks failed to match (0.24 and 0.25). Both had a face score near 0.8, below the
  0.9 the node now asks for. `test/test_watching.py` replays these looks.

The `same_person` value of 0.363 is the one OpenCV publishes for SFace. It has only been
checked with two people here, so treat it as provisional until more people are tested.

## Licences

YuNet is MIT and SFace is Apache-2.0 (both from the OpenCV Zoo), and OpenCV is
Apache-2.0, so they fit this repository's Apache-2.0 licence.

## One-time setup

The container image must include `opencv-python-headless` (see `docker/Dockerfile.sina`).

On the Jetson (host):

```
mkdir -p ~/workspaces/isaac_ros-dev/tools/face-models && cd ~/workspaces/isaac_ros-dev/tools/face-models
curl -L -O https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
curl -L -O https://github.com/opencv/opencv_zoo/raw/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx
printf '%s  %s\n' 8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4 face_detection_yunet_2023mar.onnx 0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79 face_recognition_sface_2021dec.onnx | sha256sum -c
```

## Try it

```
ros2 run sina_vision face_node --ros-args -p view_port:=8080
ros2 topic echo /sina/person
ros2 topic echo /sina/head/target
ros2 topic pub --once /sina/learn_face std_msgs/msg/String "{data: 'Mo'}"
```

With `view_port` set, open `http://<the Jetson's address>:8080` in a browser to see the
camera picture with a box on the closest face: green with the name for someone Obi
knows, red for a stranger. The number is how well the face matches.

## Settings

| Parameter | Default |
|---|---|
| `camera` | `0` (the first camera, `/dev/video0`) |
| `looks_per_s` | `5.0` (how many pictures are looked at each second) |
| `sure_face` | `0.9` (how sure YuNet must be that something is a face, 0 to 1) |
| `same_person` | `0.363` (how well a face must match to be that person, 0 to 1) |
| `looks_to_agree` | `3` (looks in a row that must agree before `/sina/person` changes) |
| `looks_to_learn` | `10` (looks saved each time a person is learned) |
| `camera_fov_deg` | `50.0` (how wide the camera sees, left edge to right edge; an estimate for the Logitech webcam) |
| `view_port` | `0` (the browser view is off; set a port such as `8080` to turn it on. Anyone on the same network can then watch) |
| `models_dir` | `/workspaces/isaac_ros-dev/tools/face-models` |
| `faces_dir` | `/workspaces/isaac_ros-dev/tools/faces` |

# sina_brain

Obi's answers. The `answer_node` takes each question from `/sina/heard`, finds an
answer, and sends it to `/sina/say`.

## How it works

1. **Local first.** The time, the date and Obi's own name are answered on the Jetson,
   with no internet.
2. **Cloud for the rest.** Other questions are sent as text to the OpenAI API, and the
   answer comes back as text. Obi then speaks it with his own local voice.
3. **While waiting.** If the cloud has not answered after 2.5 seconds, Obi says
   "Let me think." After 6 more seconds he says "I will find the answer and get back
   to you.", and gives the answer when it arrives.
4. **When the connection is lost.** Obi says "My connection was interrupted. I am
   trying to reconnect, and I will get back to you." He then asks again every
   10 seconds. When the connection is back he repeats the question and answers it.
   After 2 minutes without a connection he says so once and stops. Only the latest
   unanswered question is kept. Local answers keep working the whole time.

## Jokes

- When Obi tells a joke, he ends it with "Ha ha ha!", or about one time in three with
  "Bazinga!".
- When someone tells Obi a joke, the answer starts with the mark `[laugh]`, which makes
  the speak node play his laugh sound.

Both rules are in `answers.py`.

Only the question text (and the last few questions and answers, for context) leaves
the Jetson. No sound is sent, and OpenAI is asked not to store the conversation.

## One-time setup

The node needs an OpenAI API key, kept in a file outside this repository. On the host:

```
read -rsp 'Paste the key, then press Enter: ' key && printf '%s' "$key" > ~/workspaces/isaac_ros-dev/tools/openai_key && chmod 600 ~/workspaces/isaac_ros-dev/tools/openai_key && unset key
```

Never commit the key or paste it anywhere else.

## Start all of Obi

```
ros2 launch sina_brain obi.launch.xml
```

Starts the speak node, the listen node and the answer node together. Then say
"Hey Obi, what time is it?"

## Settings

| Parameter | Default |
|---|---|
| `model` | `gpt-6-luna` (OpenAI's small, low-cost model) |
| `effort` | `low` (how hard the model thinks; `none` is fastest) |
| `key_file` | `/workspaces/isaac_ros-dev/tools/openai_key` |
| `time_zone` | `America/Los_Angeles` |

To use a different AI service, replace `cloud.py` and the two request and reply
functions in `answers.py`; the node itself does not change.

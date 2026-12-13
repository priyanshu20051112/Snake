# Snake AI: Deep Q-Learning

A neural network that teaches itself to play Snake with no human input. The game is built with **Pygame**, and the agent is a **Deep Q-Network (DQN)** built with **TensorFlow/Keras**.

The snake starts out moving randomly. By getting rewarded for eating food and punished for dying, it gradually learns to avoid walls and its own body and to head for the food.

## Features

- Playable Snake game (keyboard controls) built with Pygame
- Game logic separated from rendering, so training can run without graphics
- RL wrapper around the game with `ai_reset()` and `step(action)`
- DQN agent with epsilon-greedy exploration and experience replay
- Live training graph (score and moving average) with the game rendered every N games
- Resume training from a saved model
- Playback script to watch the trained snake play

## Project structure

```
snake/
├── game/
│   ├── env.py          # Game logic (no graphics)
│   ├── renderer.py     # Pygame drawing
│   └── ai_env.py       # RL wrapper: state, actions, rewards, timeout
├── model/
│   ├── NeuralNetwork.py  # Keras model (build_model)
│   └── agent.py          # DQN agent: memory, epsilon-greedy, replay
├── main.py             # Play the game yourself with the arrow keys
├── train.py            # Train the agent
├── play.py             # Watch a trained model play
└── README.md
```

## How it works

### Actions

The agent chooses one of 3 actions, relative to the direction the snake is facing:

| Action | Meaning |
|---|---|
| 0 | Go straight |
| 1 | Turn right |
| 2 | Turn left |

### State (what the network sees)

An array of 11 values, each 0 or 1:

| Values | Meaning |
|---|---|
| 3 | Danger straight / right / left (wall or body in the next cell) |
| 4 | Current direction (left, right, up, down) |
| 4 | Food location relative to the head (left, right, up, down) |

### Rewards

| Event | Reward |
|---|---|
| Eat food | +10 |
| Die (wall or own body) | -10 |
| Win (board full) | +10 |
| Timeout (too many steps without eating) | -10 |
| Anything else | 0 |

The timeout limit is `100 * snake length` steps, which stops the snake from looping forever.

### Network

```
Input (11) -> Dense(256, ReLU) -> Dense(3)
```

The 3 outputs are Q-values, one per action. The agent plays the action with the highest value.

### Learning

- **Epsilon-greedy:** starts at 100% random moves and decays each game, so the agent moves from exploring to using what it learned.
- **Replay memory:** stores past experiences `(state, action, reward, next_state, done)` and trains on random batches of 64.
- **Bellman target:** `reward + gamma * max(Q(next_state))` (or just `reward` if the game ended), with `gamma = 0.9`.
- **Optimizer:** Adam, learning rate 0.001, MSE loss.

## Installation

Requires Python 3.9 or newer.

```bash
git clone <your-repo-url>
cd snake
pip install pygame numpy matplotlib tensorflow
```

## Usage

Run everything from the project root.

### Play the game yourself

```bash
python main.py
```

Arrow keys to move, Enter to restart, Esc to quit.

### Train the agent

```bash
python train.py
```

Settings are at the top of `train.py`:

| Setting | Meaning |
|---|---|
| `num_games` | How many games to train |
| `render_every` | Show every Nth game in a Pygame window |
| `RESUME` | `True` to continue from a saved model, `False` to start fresh |
| `LOAD_PATH` | Model file to resume from |
| `RESUME_EPSILON` | Starting exploration rate when resuming (e.g. 0.05) |

Models are saved as `best_model*.keras` (best single game) and `last_model*.keras` (saved every 50 games and at the end). `last_model` is usually the more reliable one.

### Watch a trained model play

```bash
python play.py
```

Set `MODEL_PATH` at the top of `play.py` to the model you want. The snake uses no random moves here, so the score reflects what the network actually learned. Close the window to stop; the average score is printed at the end.

## Results

Training scores look low because they include random exploration moves. With exploration turned off in `play.py`, a model trained for 200 games scored an average of about **30** food per game over 9 games (range 13 to 54).

Training was then extended to 1000 games. Scores are still inconsistent, mostly because of one failure mode: the snake traps itself inside its own body.

## Known limitation and next steps

The 11-value state only shows the three cells touching the head, so the snake cannot see how much free space is left on each side. When it gets long, it can turn into a pocket that closes behind it.

Planned improvements:

- [ ] Add free-space information using a flood fill (BFS) from each of the three possible moves
- [ ] Add danger flags several cells ahead
- [ ] Add tail awareness (a region containing the tail is safe to enter)
- [ ] Add a target network to make DQN training more stable
- [ ] Add a headless training mode for long background runs

Note: changing the state size means changing `Input(shape=...)` in `NeuralNetwork.py`, and models trained on the old state size must be retrained from scratch.

## Tips

- Add `*.keras` to `.gitignore` if you don't want to commit trained models.
- Rendering and the live graph slow training down. Increase `render_every`, or turn rendering off, for long runs.
- Calling `replay()` every 4th step (as `train.py` does) is much faster than every step, with little loss in quality.

## Tech stack

Python, Pygame, TensorFlow/Keras, NumPy, Matplotlib

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "game"))
sys.path.insert(0, os.path.join(ROOT, "model"))

import numpy as np
import pygame as pg
import tensorflow as tf
from game.ai_env import aiEnvironment
from game.renderer import Renderer

MODEL_PATH = "last_model.keras"   # try "best_model.keras" too
FPS = 15

env = aiEnvironment()
render = Renderer(env.env.HEIGHT, env.env.WIDTH, env.env.CELL_SIZE, fps=FPS)
model = tf.keras.models.load_model(MODEL_PATH)

running = True
scores = []

while running:
    state = env.ai_reset()
    done = False

    while not done and running:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False

        q_values = model(state.reshape(1, -1), training=False).numpy()
        action = int(np.argmax(q_values))

        state, reward, done = env.step(action)
        render.render(env.env.get_state())

    if running:
        scores.append(env.env.score)
        print(f"Game {len(scores)} | Score {env.env.score}")

if scores:
    print(f"Average score over {len(scores)} games: {np.mean(scores):.2f}")

pg.quit()
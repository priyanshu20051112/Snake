import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "game"))
sys.path.insert(0, os.path.join(ROOT, "model"))

import numpy as np
import matplotlib.pyplot as plt
import pygame as pg
import tensorflow as tf
from game.ai_env import aiEnvironment
from model.agent import Agent
from game.renderer import Renderer

# ---------- settings ----------
num_games = 1000
render_every = 100
RESUME = True                       
LOAD_PATH = "last_model.keras"      
RESUME_EPSILON = 0.05
START_GAME = 1000                   
BEST_PATH = "best_model_v2.keras"  
LAST_PATH = "last_model_v2.keras"

env = aiEnvironment()
agent = Agent()

if RESUME:
    agent.model = tf.keras.models.load_model(LOAD_PATH)
    agent.epsilon = RESUME_EPSILON

render = Renderer(env.env.HEIGHT, env.env.WIDTH, env.env.CELL_SIZE, fps=30)
scores = []
avg_score = []
best_score = 0
stop = False
step_count = 0

plt.ion()
fig, ax = plt.subplots()
score_line, = ax.plot([], [], label='score')
avg_line, = ax.plot([], [], label='avg')
ax.set_xlabel('game')
ax.set_ylabel('score')
ax.legend()

for game_number in range(1, num_games + 1):
    state = env.ai_reset()
    done = False
    while not done:
        action = agent.get_action(state)
        next_state, reward, done = env.step(action)
        agent.remember(state, action, reward, next_state, done)
        step_count += 1
        if step_count % 4 == 0:
            agent.replay()
        state = next_state
        if game_number % render_every == 0:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    stop = True
                    done = True
            render.render(env.env.get_state())
    if stop:
        break
    agent.decay_epsilon()
    score = env.env.score
    scores.append(score)
    avg_score.append(np.mean(scores[-20:]))
    if score > best_score:
        best_score = score
        agent.model.save(BEST_PATH)
    print(f"game {START_GAME + game_number} || score {score} || best {best_score} || epsilon {agent.epsilon:.3f}")
    score_line.set_data(range(len(scores)), scores)
    avg_line.set_data(range(len(avg_score)), avg_score)
    ax.relim()
    ax.autoscale_view()
    plt.pause(0.001)
    if game_number % 50 == 0:
        agent.model.save(LAST_PATH)

agent.model.save(LAST_PATH)
plt.ioff()
plt.show()
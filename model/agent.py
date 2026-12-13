from NeuralNetwork import build_model
from collections import deque
import random as rd
import numpy as np
gamma=0.9
memory_size=100000
epsilon = 1.0
epsilon_min = 0.01
epsilon_decay = 0.995
batch_size=64
class Agent():
    def __init__(self):
        self.gamma=gamma
        self.memory_size=memory_size
        self.batch_size = batch_size
        self.epsilon=epsilon
        self.epsilon_min=epsilon_min
        self.epsilon_decay=epsilon_decay
        self.model = build_model()
        self.memory=deque(maxlen=self.memory_size)
    def remember (self,state,action,reward,next_state,done):
        self.memory.append(
            (state,action,reward,next_state,done)
        )
    def get_action(self,state):
        if rd.random()<self.epsilon :
            return rd.randint(0,2)
        else:
            state=state.reshape(1,-1)
            Q_value=self.model(state,training=False).numpy()
            return int(np.argmax(Q_value))
    def replay(self):
        if len(self.memory)<self.batch_size:
            return
        batch=rd.sample(self.memory,self.batch_size)
        states,action,reward,next_states,dones=zip(*batch)
        states=np.array(states)
        action=np.array(action)
        reward=np.array(reward)
        next_states=np.array(next_states)
        dones=np.array(dones)
        current_q=self.model(states,training=False).numpy()
        next_q=self.model(next_states,training=False).numpy()
        targets=current_q.copy()
        for i in range(self.batch_size):
            if dones[i]:
                new_value=reward[i]
            else:
                new_value=reward[i]+self.gamma*np.max(next_q[i])
            targets[i][action[i]]=new_value
        self.model.fit(states,targets,verbose=0)

    def decay_epsilon(self):
        if self.epsilon > self.epsilon_min:
            self.epsilon*=self.epsilon_decay

if __name__ == "__main__":
    agent = Agent()
    s = np.random.rand(11).astype(np.float32)
    for _ in range(100):
        agent.remember(s, rd.randint(0, 2), rd.choice([-10, 0, 10]), s, rd.random() < 0.1)
    for _ in range(5):
        agent.replay()
        print(agent.epsilon)
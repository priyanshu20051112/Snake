from env import SnakeEnvironment
import numpy as np

class aiEnvironment :
    def __init__(self):
        self.env=SnakeEnvironment()
        self.frame_iteration=0
    def clockwise(self):
        c=self.env.CELL_SIZE
        return [(c,0),(0,c),(-c,0),(0,-c)]
    def isDanger(self,point):
        e=self.env
        return(
            point[0]<0 or point[0]>=e.WIDTH
            or point[1] <0 or point[1]>=e.HEIGHT
            or point in e.snake[:-1]
        )
    def get_state_vectors(self):
        e=self.env
        head = e.snake[0]
        cw=self.clockwise()
        idx=cw.index(e.direction)
        straight_dir = cw[idx]
        right_dir=cw[(idx+1)%4]
        left_dir=cw[(idx-1)%4]
        straight_pt=[head[0]+straight_dir[0],head[1]+straight_dir[1]]
        right_pt=[head[0]+right_dir[0],head[1]+right_dir[1]]
        left_pt=[head[0]+left_dir[0],head[1]+left_dir[1]]
        food=e.food if e.food is not None else head
        state=[
            self.isDanger(straight_pt),
            self.isDanger(right_pt),
            self.isDanger(left_pt),
            e.direction==cw[2],
            e.direction==cw[0],
            e.direction==cw[3],
            e.direction==cw[1],
            food[0]<head[0],
            food[0]>head[0],
            food[1]<head[1],
            food[1]>head[1],
        ]
        return np.array(state,dtype=np.float32)
    def ai_reset(self):
        self.state = self.env.reset()
        self.frame_iteration=0
        return self.get_state_vectors()
    def step(self,action):
        e=self.env
        self.frame_iteration+=1
        old_score=e.score
        cw=self.clockwise()
        idx=cw.index(e.direction)
        if action == 0:
            new_dir=cw[idx]
        elif action ==1:
            new_dir=cw[(idx+1)%4]
        else:
            new_dir=cw[(idx-1)%4]
        names={
            cw[0]:'RIGHT',
            cw[1]:'DOWN',
            cw[2]:'LEFT',
            cw[3]:'UP',
        }
        e.update(names[new_dir])
        reward=0
        done=False
        if e.game_over=='lost':
            reward=-10
            done=True
        elif e.game_over=='won':
            reward=10
            done=True
        elif e.score>old_score:
            reward=10
            self.frame_iteration=0
        elif self.frame_iteration>100 *len(e.snake):
            reward=-10
            done = True
        return self.get_state_vectors(),reward,done

if __name__ == "__main__":
    e = aiEnvironment()
    e.ai_reset()
    head = e.env.snake[0]
    e.env.food = [head[0] + 20, head[1]]
    print(e.step(0)[1:])   # expect (10, False)
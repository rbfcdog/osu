import gym 
from gym import spaces
import numpy as np 

from src.rulesets import beatmap as _beatmap, hitobjects as _hitobjects 

from gym.spaces.utils import flatten

from src.rulesets._util.bsearch import bsearch

path = "/home/rodrigodog/osu/beatmap_files/2279760 Fellowship - Hold Up Your Hearts (Again)/Fellowship - Hold Up Your Hearts (Again) (nebuwua) [Astronic's Insane].osu"

class OsuEnv(gym.Env):
    def __init__(self, beatmap : _beatmap.Beatmap):
        super().__init__()

        self.beatmap = beatmap

        self.multiplier = self.beatmap['SliderMultiplier']

        self.frame_rate = 1000
        self.frame_skip = 5
        self.time = 0
        self.end_time = beatmap.length()

        self.preempt, _ = self.beatmap.approach_rate()

        self.cursor = np.array([0.5, 0.5], dtype=np.float32)

        self.next_obj_i = 0 
        self.next_obj = self.beatmap.hit_objects[0]
        print(self.next_obj.anchor_times)

        beat_duration = self.beatmap.beat_duration(self.next_obj.time)

        print(self.next_obj.duration(beat_duration, self.multiplier))
        
        self.observation_space = spaces.Dict({
            "cursor": spaces.Box(low = 0, high=1.0, shape=(2, ), dtype=np.float32),
            "next_obj": spaces.Box(low = 0, high=1.0, shape=(2, ), dtype=np.float32),
            "time_till_click": spaces.Box(low=-60.0, high=60.0, shape=(), dtype=np.float32),
            "in_slider" : spaces.Discrete(n=2)
        })

        self.action_space = spaces.Box(low=np.array([-1.0, -1.0, 0.0]), high=np.array([1.0, 1.0, 1.0]))
    
    


    def _get_hitobj_obs(self):
        pass


    def step(self, action):

        
        terminated = False

        time = 0

        beat_duration = self.beatmap.beat_duration(self.time)
        # !!!!!!!!!!
        
        self.time += 1000 / self.frame_rate * self.frame_skip

        if self.time >= self.end_time:
            terminated = True

        if self.time > self.next_obj.time + self.next_obj.duration(beat_duration, self.multiplier):
            self.next_obj_i += 1
            self.next_obj = self.beatmap.hit_objects[self.next_obj_i]
            self.next_obj.configure_from_beatmap(beat_duration, self.multiplier)

        if self.time <  self.next_obj.time - self.preempt:
            pass
            # pega memoria[-1], ultimo estado (esperando aparecer o proximo objeto ainda)

        if isinstance(self.next_obj, _hitobjects.Slider):
            slider_time = self.time - self.next_obj.time

            self.next_obj.anchor_times

            next_anchor = self.anchors[self.anchor_i] 
            # isso acho q ta em array, ver se precisa np
            next_time = (self.anchor_times[self.anchor_i] - slider_time) / 1000

        # else:
        #     obj_pos = np.array([self.next_obj.x, self.next_obj.y], dtype=np.float32)
        #     time_till_click = (self.next_obj.time - self.time) / 1000

                # passar isso + cursor como env 


        # if self.next_obj_i >= len(self.beatmap.hit_objects): (acabou)
        #     terminated = True
        #     return self._get_state(), reward, terminated, truncated, info

  
        #  melhorar layout
        # fazer so se eh circulo e dentro dele faz pro caso que muda e nao 
        elif isinstance(self.next_obj, _hitobjects.HitCircle) and self.time > self.next_obj.time:
            self.next_obj_i += 1
            self.next_obj = self.beatmap.hit_objects[self.next_obj_i]

            if isinstance(self.next_obj, _hitobjects.Slider):
                self.anchors = self.next_obj.real_curve_points()
                self.anchor_i = 0
                self.beat_duration = self.beatmap.beat_duration(self.next_obj.time)
                self.anchor_times = self.get_anchor_times()

        elif isinstance(self.next_obj, _hitobjects.Spinner) and self.time > self.next_obj.end_time:
            self.next_obj_i += 1
            self.next_obj = self.beatmap.hit_objects[self.next_obj_i]

            if isinstance(self.next_obj, _hitobjects.Slider):
                self.anchors = self.next_obj.real_curve_points()
                self.anchor_i = 0
                self.beat_duration = self.beatmap.beat_duration(self.next_obj.time)
                self.anchor_times = self.get_anchor_times()






    def _get_state(self):
            

        obj_pos = np.array([self.next_obj.x, self.next_obj.y], dtype=np.float32)
        time_till_click = (self.next_obj.time - self.time) / 1000

        return {
            "cursor": np.copy(self.cursor),
            "next_obj": obj_pos,
            "time_till_click": np.float32(time_till_click)
        }



if __name__ == "__main__":
    beatmap = _beatmap.load(path)
    env = OsuEnv(beatmap=beatmap)

    # k = bsearch(env.next_obj.follow_points, 100, int)
    # print(k)

    print(env.beatmap.timing_points[0])

    # state, reward, terminated, next_state = env.step()

    # while not terminated:


    #     state, reward, terminated, next_state = env.step()



    # print(env.next_obj.real_curve_points())








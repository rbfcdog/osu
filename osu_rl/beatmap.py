import pygame  
from enum import Enum
import re

SCREEN_W = 800
SCREEN_H = 600
OSU_W = 512
OSU_H = 384

TIME_STEP = 1/60


##############################################
def get_hitobject_type(type_):
    mask = ~(1 << 3)
    type_ = type_ & mask 
    # remove o bit do 4 (new_combo)
    return HitObjectType(type_) 

 
class HitObjectType(str, Enum):
    CIRCLE = 1
    SLIDER = 2
    SPINNER = 8

# tacar o fodasse dps msm e fe 
##############################################


class HitObject:    
    
    def __init__(self, x, y, time, type_, object_params):
        self.x = x
        self.y = y
        self.time = time
        self.type : int = type_ 
        self.object_params : dict = object_params

    def _is_slider(self):
        return 


class Beatmap:

    def __init__(self, path):
        self.parsed_string = self._beatmap_parse(path)

        self.hitobjects : list[HitObject] = self._get_hitobjects()


    def _beatmap_parse(path) -> list[str]:
        with open(path, 'r') as f:
            lines = f.readlines()

        lines = [line.strip() for line in lines]

        return lines 
    
    def _get_hitobjects(self):
        hitobjects_index = next((i for i, line in enumerate(self.parsed_string) if re.match(r"\[HitObjects\]", line)), None)

        hitobjects_data = self.parsed_string[hitobjects_index+1 :]  # Skip the header line

        hitobjects_data : list[list[str]] = [line.split(',') for line in hitobjects_data] 

        hitobjects = []

        for obj_data in hitobjects_data:
            x, y, time, type_, = map(int, obj_data[:5])
            # falta hit sound e o ultimo (todo pra qnd ter som)

            object_params = {}
            
            if get_hitobject_type(type_) == HitObjectType.SLIDER:
                params_data = obj_data[5:-1]

                curve_obj = params_data[0]
                curve_obj = curve_obj.split('|')

                slides, length, = int(params_data[1]), float(params_data[2])
                # falta 2 ultimos parametros que envolvem hitsound tambem 
                curve_type = curve_obj[0]

                curve_points = curve_obj[1:]
                curve_points = [point.split(':') for point in curve_points]
                curve_points = [map(int, point) for point in curve_points]

                object_params['curve_type'] = curve_type
                object_params['curve_points'] = curve_points
                object_params['slides'] = slides
                object_params['length'] = length

            if get_hitobject_type(type_) == HitObjectType.SPINNER:
                continue
            # spinner n implementado ainda

            obj = HitObject(x, y, time, type_, object_params)

            hitobjects.append(obj)


class Render:
    def __init__(self, beatmap):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        self.clock = pygame.time.Clock()

        self.sim_time = 0.0
        
        self.beatmap = beatmap 

        self._run_beatmap()




    def _render_screen(self):
        pass

    def _render_slider
        

    def _render_slider(self, slider : HitObject):
        pass


    def _run_beatmap(self):
        pass





        

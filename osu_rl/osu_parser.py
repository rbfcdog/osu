from osrparse import Replay, parse_replay_data
import re 


osu_path = "Fellowship - Hold Up Your Hearts (Again) (nebuwua) [AnedeuwuAAa's Extreme Collab].osu"


def calculate_preempt(ar):
    if ar <= 5:
        return 1200 + 600 * (5 - ar) / 5
    else:
        return 1200 - 750 * (ar - 5) / 5


def replay_parse(path):
    replay = Replay.from_path(path)
    return replay.replay_data


def beatmap_parse(path):
    beatmap_data = {}
    # fazer classe separada depois (o outro so renderiza oq ta aq dentro)

    with open(osu_path, 'r') as f:
        lines = f.readlines()

    lines = [line.strip() for line in lines]


    hitobjects_index = next((i for i, line in enumerate(lines) if re.match(r"\[HitObjects\]", line)), None)
    # avança o indice ate achar a parte de objetos do mapa 

    hitobjects_data = lines[hitobjects_index+1 :]  # Skip the header line

    hitobjects_data = [line.split(',') for line in hitobjects_data] 

    

    print(hitobjects_data)
    # tira o \n que tem no final de todo linha e separa pelas virgulas esses atributos
    # x,y,time,type,hitSound,objectParams*,hitSample

    # for obj in hitobjects_data:
    #     x, y, time, type_ = map(int, obj[:4])

    #     if type_ & 1 == 1:
    #         pass
            
    #     elif type_ & 2 == 2:      
    #         pass

    #     elif type_ & 4 == 8:
    #         # mede se eh newcombo 
    #         pass
    #     # finge q n existe por enquanto 


beatmap_parse(osu_path)
   

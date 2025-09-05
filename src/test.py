import os
import re

import numpy as np
import pygame	
from mutagen import File as MutagenFile

from pathlib import Path 

import random 

# rodar da root com -m 

from src.rulesets import beatmap as _beatmap, hitobjects as _hitobjects, \
						replay as _replay
from src.rulesets.core import SCREEN_HEIGHT, SCREEN_WIDTH
# from osulearn import dataset

from glob import glob
from src.preview import beatmap as beatmap_preview
# NOMENCLATURA CONFUSA PRA KRL, refatorar

# mudar path pra funcionar  

beatmap_files_path = Path("/home/rodrigodog/osu/beatmap_files/")

subfolders = [f for f in beatmap_files_path.iterdir() if f.is_dir()]

random_folder = random.choice(subfolders)

difficulties = list(random_folder.rglob("*.osu"))

path = random.choice(difficulties)

beatmap = _beatmap.load(path)

# Setup audio
AUDIO = os.path.join(random_folder, beatmap["AudioFilename"])
from mutagen.mp3 import MP3

audio = MutagenFile(AUDIO)
# handle when other types

pygame.mixer.init(frequency=audio.info.sample_rate)
pygame.mixer.music.load(AUDIO)

# Load generated replay data
# REPLAY_DATA = os.path.join('.generated', replay_file)
# REPLAY_SAMPLING_RATE = dataset.FRAME_RATE

# ia_replay = np.load(REPLAY_DATA)

pygame.init()

time = 0
clock = pygame.time.Clock()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

FRAME_RATE = 1000

cx = 0
cy = 0

preview = beatmap_preview.from_beatmap(beatmap)

trail = []

pygame.mixer.music.play(start=beatmap['AudioLeadIn'] / 1000)

print(str(path))

while True:
	time = pygame.mixer.music.get_pos()

	screen.fill((0, 0, 0))

	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			exit(0)

	preview.render(screen, time)

	visible_objects : list[_hitobjects.HitObject]= beatmap.visible_objects(time)

	# if len(visible_objects) > 0:
	# 	delta = visible_objects[0].time - time
	# 	ox, oy = visible_objects[0].target_position(time, beatmap.beat_duration(time), beatmap['SliderMultiplier'])

	# 	if delta > 0:
	# 		cx += (ox - cx) / delta
	# 		cy += (oy - cy) / delta
	# 	else:
	# 		cx = ox
	# 		cy = oy


	# cx, cy, z = my_replay.frame(time)
	pygame.draw.circle(screen, (255, 0, 0), (int(cx), int(cy)), 8)




	# frame = (time - beatmap.start_offset()) // REPLAY_SAMPLING_RATE
	# if frame > 0 and frame < len(ia_replay):
	# 	x, y = ia_replay[frame]
	# 	x += 0.5
	# 	y += 0.5
	# 	x *= SCREEN_WIDTH
	# 	y *= SCREEN_HEIGHT
	# 	pygame.draw.circle(screen, (0, 255, 0), (int(x), int(y)), 8)

	# 	trail_surface = pygame.Surface((screen.get_width(), screen.get_height()))
	# 	trail_surface.set_colorkey((0, 0, 0))
	# 	for tx, ty in trail:
	# 		pygame.draw.circle(trail_surface, (0, 255, 0), (int(tx), int(ty)), 6)
	# 	trail_surface.set_alpha(127)
	# 	screen.blit(trail_surface, (0, 0))
	# 	trail.append((x, y))
	# 	if len(trail) > 64:
	# 		trail.pop(0)

	pygame.display.flip()

	clock.tick(FRAME_RATE)
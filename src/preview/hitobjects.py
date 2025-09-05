import pygame

from ..rulesets import hitobjects as hitobjects

def _render_approach_circle(posi, timeobj, time:int, screen:pygame.Surface, preempt: float, color: pygame.Color, circle_radius: int):
	elapsed = time - timeobj
	if elapsed < -preempt:
		return  # not yet visible

	progress = 1 - max(0, min(1, (time - timeobj + preempt) / preempt))  # 1 -> 0 as time passes

	# Approach radius grows from 1.5x to 1.0x
	approach_radius = circle_radius * (1 + 1.5 * progress)

	# Make surface large enough
	surface_size = int(approach_radius * 2)
	surface = pygame.Surface((surface_size, surface_size), pygame.SRCALPHA)

	# Draw transparent circle outline
	pygame.draw.circle(surface, (*color, 180), (surface_size // 2, surface_size // 2), int(approach_radius), 2)

	pos = (int(posi[0] - approach_radius), int(posi[1] - approach_radius))
	screen.blit(surface, pos)

def _render_hitcircle(hitcircle, time:int, screen:pygame.Surface, preempt: float, fade_in: float, color:pygame.Color, circle_radius:int, *args):
	surface = pygame.Surface((circle_radius * 2, circle_radius * 2))
	surface.set_colorkey((0, 0, 0))
	_render_approach_circle((hitcircle.x, hitcircle.y), hitcircle.time, time, screen, preempt, color, circle_radius)
	pygame.draw.circle(surface, color, (circle_radius, circle_radius), circle_radius)


	alpha = min([1, (time - hitcircle.time + preempt) / fade_in])
	surface.set_alpha(alpha * 127)
	
	pos = (hitcircle.x - circle_radius, hitcircle.y - circle_radius)
	screen.blit(surface, pos)

def _render_hitcircleend(posi, timeobj, time:int, screen:pygame.Surface, preempt: float, fade_in: float, color:pygame.Color, circle_radius:int, *args):
	surface = pygame.Surface((circle_radius * 2, circle_radius * 2))
	surface.set_colorkey((0, 0, 0))
	pygame.draw.circle(surface, color, (circle_radius, circle_radius), circle_radius)
	

	alpha = min([1, (time - timeobj + preempt) / fade_in])
	surface.set_alpha(alpha * 127)
	
	pos = (posi[0] - circle_radius, posi[1] - circle_radius)
	screen.blit(surface, pos)


def _render_slider(slider : hitobjects.Slider, time:int, screen:pygame.Surface, preempt: float, fade_in: float,  color:pygame.Color, circle_radius:int, beat_duration, multiplier:float=1.0):
	start_pos = (slider.x, slider.y)
	vertices = slider.follow_points
	pygame.draw.lines(screen, (255, 255, 255), False, vertices)

	# pygame.draw.lines(screen, (0, 255, 255), False, slider.anchors)

	_render_approach_circle((slider.x, slider.y), slider.time, time, screen, preempt, color, circle_radius)
	_render_hitcircle(slider, time, screen, preempt, fade_in, color, circle_radius)
	_render_hitcircleend(slider.follow_points[-1], slider.time, time, screen, preempt, fade_in, color, circle_radius)

	
	pos = slider.target_position(time, beat_duration, multiplier)
	pygame.draw.circle(screen, (255, 255, 255), list(map(int, pos)), circle_radius, 1)


SPINNER_RADIUS = 128


def _render_spinner(spinner, time:int, screen:pygame.Surface,  *args):
	pos = (spinner.x, spinner.y)
	pygame.draw.circle(screen, (255, 255, 255), pos, SPINNER_RADIUS, 2)


def render(obj:hitobjects.HitObject, time:int, screen:pygame.Surface, *args):
	if isinstance(obj, hitobjects.HitCircle):
		_render_hitcircle(obj, time, screen, *args)
	if isinstance(obj, hitobjects.Slider):
		_render_slider(obj, time, screen, *args)
	if isinstance(obj, hitobjects.Spinner):
		_render_spinner(obj, time, screen, *args)
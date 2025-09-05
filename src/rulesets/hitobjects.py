import math

from abc import ABC, abstractmethod
from enum import Enum, IntEnum, IntFlag

from . import core
from ._util import bezier


import numpy as np
from scipy.special import comb

# ver pq da certo
from scipy.special import comb
import numpy as np

def bezier_segment(segment_points, num_points=25):
	n = len(segment_points) - 1
	t = np.linspace(0, 1, num_points)
	curve = np.zeros((num_points, 2))

	for i in range(n + 1):
		binomial = comb(n, i)
		bernstein = binomial * (1 - t) ** (n - i) * t ** i
		curve += bernstein[:, np.newaxis] * np.array(segment_points[i])

	return curve

def bezier_points(points, num_points=5000):
	# Split at red anchors (adjacent repeated points)
	segments = []
	start = 0

	for i in range(1, len(points)):
		if np.allclose(points[i], points[i - 1]):
			segments.append(points[start:i])
			start = i

	# Add final segment
	if start < len(points):
		segments.append(points[start:])

	# Generate curves for each segment
	curve = []
	for seg in segments:
		segment_curve = bezier_segment(seg, num_points // len(segments))
		curve.extend(segment_curve)

	return np.array(curve)

import numpy as np

def get_circle_center(p1, p2, p3):
    # Using determinant method
    A = np.array([
        [p1[0], p1[1], 1],
        [p2[0], p2[1], 1],
        [p3[0], p3[1], 1]
    ])
    D = np.linalg.det(A)
    if abs(D) < 1e-6:
        return None  # Points are colinear

    A1 = np.array([
        [p1[0]**2 + p1[1]**2, p1[1], 1],
        [p2[0]**2 + p2[1]**2, p2[1], 1],
        [p3[0]**2 + p3[1]**2, p3[1], 1]
    ])
    A2 = np.array([
        [p1[0]**2 + p1[1]**2, p1[0], 1],
        [p2[0]**2 + p2[1]**2, p2[0], 1],
        [p3[0]**2 + p3[1]**2, p3[0], 1]
    ])
    A3 = np.array([
        [p1[0]**2 + p1[1]**2, p1[0], p1[1]],
        [p2[0]**2 + p2[1]**2, p2[0], p2[1]],
        [p3[0]**2 + p3[1]**2, p3[0], p3[1]]
    ])

    cx = 0.5 * np.linalg.det(A1) / D
    cy = -0.5 * np.linalg.det(A2) / D
    return np.array([cx, cy])

def perfect_points(points, num_points=5000):
    p1, p2, p3 = points[0], points[1], points[-1]
    center = get_circle_center(p1, p2, p3)
    if center is None:
        return [p1, p3]  # fallback to line

    # Get angles
    v1 = p1 - center
    v2 = p2 - center
    v3 = p3 - center

    angle1 = np.arctan2(v1[1], v1[0])
    angle2 = np.arctan2(v2[1], v2[0])
    angle3 = np.arctan2(v3[1], v3[0])

    # Determine arc direction using cross product
    cross = np.cross(v1, v3)
    clockwise = np.cross(v1, v2) < 0

    # Normalize angles
    if clockwise:
        if angle3 > angle1:
            angle3 -= 2 * np.pi
    else:
        if angle3 < angle1:
            angle3 += 2 * np.pi

    angles = np.linspace(angle1, angle3, num_points)
    radius = np.linalg.norm(v1)
    return [center + radius * np.array([np.cos(a), np.sin(a)]) for a in angles]


def linear_points(points, num_points=5000):
    p0, p1 = points[0], points[-1]
    return [(p0[0] + t * (p1[0] - p0[0]),
             p0[1] + t * (p1[1] - p0[1]))
            for t in [i / (num_points - 1) for i in range(num_points)]]


class HitObjectType(IntFlag):
	CIRCLE          = 0b00000001
	SLIDER          = 0b00000010
	NEW_COMBO       = 0b00000100
	SPINNER         = 0b00001000
	COMBO_SKIP      = 0b01110000
	MANIA_HOLD      = 0b10000000

class HitSounds(IntFlag):
	NORMAL  = 0b0001
	WHISTLE = 0b0010
	FINISH  = 0b0100
	CLAP    = 0b1000

class SampleSet(IntEnum):
	AUTO    = 0
	NORMAL  = 1
	SOFT    = 2
	DRUM    = 3

class HitSoundExtras:
	def __init__(self, *args):
		self.sample_set = SampleSet(int(args[0]))
		self.addition_set = SampleSet(int(args[1]))
		self.customIndex = int(args[2])
		self.sampleVolume = int(args[3])
		self.filename = args[4]

class HitObject(ABC):
	def __init__(self, *args):
		self.x = int(args[0])
		self.y = int(args[1])
		self.time = int(args[2])
		self.new_combo = bool(int(args[3]) & HitObjectType.NEW_COMBO)
		self.combo_skip = int(args[3] & HitObjectType.COMBO_SKIP) >> 4
		self.hitsounds = HitSounds(int(args[4]))
		#self.extras = HitSoundExtras(*args[-1].split(":"))

	@abstractmethod
	def duration(self, beat_duration:float, multiplier:float=1.0):
		pass

	def target_position(self, time:int, beat_duration, multiplier:float=1.0):
		return (self.x, self.y)


class HitCircle(HitObject):
	def __init__(self, *args):
		super().__init__(*args)

	def duration(self, *args):
		return 0

class SliderType(Enum):
	LINEAR  = "L"
	BEZIER  = "B"
	PERFECT = "P"
	CATMUL  = "C"

class Slider(HitCircle):
	def __init__(self, *args):
		super().__init__(*args)

		slider_info = args[5].split("|")
		self.slider_type = SliderType(slider_info[0])
		self.curve_points = list(map(lambda p: tuple(map(int, p)), [p.split(':') for p in slider_info[1:]]))

		self.repeat = int(args[6])
		self.pixel_length = int(args[7])
		#self.edge_hitsounds = [HitSounds(int(h)) for h in args[8].split('|')]

		#additions = [e.split(":") for e in args[9].split('|')]
		#self.edge_additions = [(SampleSet(int(s)), SampleSet(int(a))) for s, a in additions]

		if len(args) == 11:
			self.beat_duration = args[8]
			self.sv = args[9]
			self.multiplier = args[10]		

		else:
			self.beat_duration = args[11]
			self.sv = args[12]
			self.multiplier = args[13]

		if self.slider_type == SliderType.LINEAR:
			func = linear_points

		elif self.slider_type == SliderType.BEZIER:
			func = bezier_points
		
		elif self.slider_type == SliderType.PERFECT:
			func = perfect_points

		else:
			raise ValueError("apareceu catmul")
		
		self.follow_points = func([(self.x, self.y)] + self.curve_points)

		self.segment_lengths = [
			self._dist(p1, p2)
			for p1, p2 in zip(self.follow_points[:-1], self.follow_points[1:])
		]

		capped_points = [self.follow_points[0]]
		tot = 0

		for i in range(1, len(self.follow_points)):
			seg_len = self.segment_lengths[i - 1]
			if tot + seg_len > self.pixel_length:
				break
			tot += seg_len
			capped_points.append(self.follow_points[i])

		self.follow_points = capped_points

		orig = self.follow_points
		self.follow_points = []

		for i in range(self.repeat):
			if i % 2 == 0:
				self.follow_points += orig
			else:
				self.follow_points += list(reversed(orig))

		self.anchors = self.real_curve_points()
		self.anchor_i = 0
		self.anchor_times = self._get_follow_point_t()


		self.segment_times = [
			self.get_time(p1, p2)
			for p1, p2 in zip(self.follow_points[:-1], self.follow_points[1:])
		]

		self.total_duration = sum(self.segment_times)

		# if abs(self.duration(1,1,1) - self.total_duration) > 10:
		print(self.time, self.total_duration, self.duration(1,1,1), self.slider_type)
		print(self.time, tot, self.pixel_length)

	@staticmethod
	def _dist(p1, p2):
		return ((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2) ** 0.5
	
	def _get_follow_point_t(self):
		follow_point_t = []
		follow_point_t.append(0)
		for i in range(1, len(self.follow_points)):
			dist = self._dist(self.follow_points[i-1], self.follow_points[i])
			edge_time = self.beat_duration * dist / (100 * self.sv * self.multiplier)
			# errado cpa 
			follow_point_t.append(follow_point_t[-1] + edge_time)

		return follow_point_t 

	def duration(self, beat_duration:float, sv, multiplier:float=1.0):
		return self.beat_duration * self.pixel_length / (100 * self.sv * self.multiplier) * self.repeat
	
	def get_time(self, p1, p2):
		return self.beat_duration * self._dist(p1, p2) / (100 * self.sv * self.multiplier) 

	def real_curve_points(self):
		points = []
		for i in range(1, self.repeat + 1):
			l = ([(self.x, self.y)] + self.curve_points)
			if i % 2 == 0:
				l = list(reversed(l))
			points += l
		return points

	class _Patch:
		def __init__(self, start_position, length:float=0.0, angle:float=0.0):
			self.x, self.y = start_position
			self.length = length
			self.angle = angle

	@staticmethod
	def _get_patches(curve_points):
		processed = []
		for i in range(len(curve_points) - 1):
			x, y = curve_points[i]
			next_x, next_y = curve_points[i + 1]

			dx = next_x - x
			dy = next_y - y
			distance = math.hypot(dx, dy)
			angle = math.atan2(dy, dx)

			processed.append(Slider._Patch((x, y), distance, angle))

		processed.append(Slider._Patch(curve_points[-1], 0, 0))
		return processed

	@staticmethod
	def _traverse_patches(elapsed, step, slider_track):
		while elapsed > 0:
			slider_track[0].length -= step
			if slider_track[0].length <= 0:
				if len(slider_track) > 2:
					slider_track.pop(0)
				else:
					break
			elapsed -= 1



	def current_curve_point(self, time:int, beat_duration, multiplier:float=1.0):
		elapsed = time - self.time
		if elapsed <= 0 or len(self.follow_points) == 0:
			return (self.x, self.y)

		duration = self.duration(beat_duration[0], beat_duration[1], multiplier)
		if elapsed >= duration:
			return self.follow_points[-1]

		acc_time = 0
		for i in range(len(self.segment_times)):
			next_time = acc_time + self.segment_times[i]
			if next_time > elapsed:
				t = (elapsed - acc_time) / self.segment_times[i]  # 0..1
				x1, y1 = self.follow_points[i]
				x2, y2 = self.follow_points[i + 1]
				return (
					x1 + t * (x2 - x1),
					y1 + t * (y2 - y1)
				)
			acc_time = next_time

		return self.follow_points[-1]



		# curve_points = self.real_curve_points()
		# slider_track = Slider._get_patches(curve_points)

		# duration = self.duration(beat_duration, self.sv, multiplier) 

		# self.pixel_length

		# step = self.pixel_length / duration * self.repeat
		# self._traverse_patches(elapsed, step, slider_track)

		# if len(slider_track) < 2:
		# 	return self.curve_points[-1]

		# x = slider_track[1].x - math.cos(slider_track[0].angle) * slider_track[0].length
		# y = slider_track[1].y - math.sin(slider_track[0].angle) * slider_track[0].length
		# return (x, y)

	def target_position(self, time:int, beat_duration, multiplier:float=1.0):
		return self.current_curve_point(time, beat_duration, multiplier)

class Spinner(HitObject):
	def __init__(self, *args):
		super().__init__(*args)
		self.end_time = int(args[5])
		
	def duration(self, *args):
		return self.end_time - self.time

def create(obj):
	if obj[3] & HitObjectType.CIRCLE:
		return HitCircle(*obj)
	elif obj[3] & HitObjectType.SLIDER:
		return Slider(*obj)
	elif obj[3] & HitObjectType.SPINNER:
		return Spinner(*obj)
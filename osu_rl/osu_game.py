import pygame
import random

from osu_parser import replay_parse

path = "lordtetas13 playing Tim Follin - Title Screen (Mekadon) [Extreme] (2025-03-18_00-32).osr"

replay_data = replay_parse(path)
# converter em classe de beatmap antes tb, pq ai daria certo tanto pra replay qnt pra mapa no pelo 

pygame.init()
screen = pygame.display.set_mode((800, 600))
clock = pygame.time.Clock()


class Circle:
    def __init__(self):
        self.x = random.randint(100, 700)
        self.y = random.randint(100, 500)
        self.radius = 50
        self.color = (255, 0, 0)
        self.hit = False

    def draw(self):
        if not self.hit:
            pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius, 3)

circles = [Circle() for _ in range(5)]
running = True

while running:
    screen.fill((0, 0, 0))
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            for circle in circles:
                if (mx - circle.x) ** 2 + (my - circle.y) ** 2 <= circle.radius ** 2:
                    circle.hit = True

    for circle in circles:
        circle.draw()
    pygame.display.flip()
    clock.tick(60)

pygame.quit()

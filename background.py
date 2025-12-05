import random
import pygame

class Starfield:
    def __init__(self, width, height, num_stars=200):
        self.width = width
        self.height = height
        self.stars = []

        for _ in range(num_stars):
            x = random.randint(0, width)
            y = random.randint(0, height)
            speed = random.uniform(0.5, 3)  # әр жұлдыздың жылдамдығы әртүрлі
            size = random.randint(1, 3)     # әртүрлі өлшем — тереңдік эффект
            self.stars.append([x, y, speed, size])

    def update(self):
        for star in self.stars:
            star[1] += star[2]
            if star[1] > self.height:
                star[0] = random.randint(0, self.width)
                star[1] = 0
                star[2] = random.uniform(0.5, 3)
                star[3] = random.randint(1, 3)

    def draw(self, screen):
        for x, y, speed, size in self.stars:
            brightness = 150 + int(speed * 30)  # жылдам жұлдыз жарығырақ
            color = (brightness, brightness, brightness)
            pygame.draw.circle(screen, color, (int(x), int(y)), size)

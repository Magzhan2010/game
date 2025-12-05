import pygame, random
from background import Starfield

pygame.init()

# ----------- ЭКРАН -----------
WIDTH, HEIGHT = 800, 800            # Размер окна
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Asteroid Attack")  # Заголовок окна
clock = pygame.time.Clock()                     # Контроль FPS

# ----------- ФОН (ЗВЁЗДЫ) -----------
starfield = Starfield(WIDTH, HEIGHT)  # Анимация звёздного поля

# ----------- ЗАГРУЗКА СПРАЙТОВ -----------
player_img = pygame.image.load("player.png").convert_alpha()       # Игрок
player_img = pygame.transform.smoothscale(player_img, (60, 60))

asteroid_img = pygame.image.load("asteroid_my.png").convert_alpha() # Астероиды
asteroid_img = pygame.transform.smoothscale(asteroid_img, (70, 70))

boss_img = pygame.image.load("boss_1-removebg-preview.png").convert_alpha()  # Босс
boss_img = pygame.transform.smoothscale(boss_img, (180, 120))

# ----------- ЗВУКИ -----------
shoot_sound = pygame.mixer.Sound("shoot.mp3")        # Выстрел игрока
boom_sound = pygame.mixer.Sound("boom.mp3")          # Взрыв
player_hit_sound = pygame.mixer.Sound("player_hit.mp3")  # Урон игроку

# ----------- МУЗЫКА ФОНА -----------
pygame.mixer.music.load("main_sound.mp3")
pygame.mixer.music.set_volume(1)
pygame.mixer.music.play(-1)   # Бесконечное воспроизведение

# ----------- ИГРОК -----------
player = pygame.Rect(370, 700, 60, 60)  # Хитбокс игрока
player_speed = 6                        # Скорость движения
bullets = []                             # Список пуль игрока
bullet_speed = -10                       # Скорость выстрела
player_hp = 3                            # Жизни игрока

# ----------- КЛАСС АСТЕРОИДА -----------
class Asteroid(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = asteroid_img                 # Спрайт астероида
        self.rect = self.image.get_rect()         # Хитбокс
        self.rect.x = random.randrange(0, WIDTH - self.rect.width)
        self.rect.y = random.randrange(-500, -50)  # Стартует сверху экрана
        self.speed = random.randint(2, 6)          # Случайная скорость

    def update(self):
        self.rect.y += self.speed                  # Падение вниз

        # Если астероид вышел за экран — появляется снова сверху
        if self.rect.y > HEIGHT:
            self.rect.x = random.randrange(0, WIDTH - self.rect.width)
            self.rect.y = random.randrange(-500, -50)
            self.speed = random.randint(2, 6)

# Создание группы астероидов
asteroids = pygame.sprite.Group()
for _ in range(5):
    asteroids.add(Asteroid())

# ----------- БОСС -----------
boss = pygame.Rect(310, 50, 180, 120)  # Хитбокс босса
boss_hp = 30                            # Здоровье босса
boss_speed = 3                          # Скорость движения
boss_bullets = []                       # Пули босса
boss_bullet_speed = 6
boss_active = False                     # Активен ли босс

# ----------- СЧЁТ И СОСТОЯНИЯ ИГРЫ -----------
score = 0
game_over = False
game_win = False

# ----------- ГЛАВНЫЙ ИГРОВОЙ ЦИКЛ -----------
running = True
while running:
    clock.tick(60)   # FPS = 60

    # ----- ОБРАБОТКА СОБЫТИЙ -----
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Выстрел игрока
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not game_over:
                bullets.append(pygame.Rect(player.x+25, player.y, 10, 20))
                shoot_sound.play()

    # ----- ДВИЖЕНИЕ ИГРОКА -----
    keys = pygame.key.get_pressed()
    if not game_over:
        if keys[pygame.K_LEFT] and player.x > 0:
            player.x -= player_speed
        if keys[pygame.K_RIGHT] and player.x < WIDTH - player.width:
            player.x += player_speed

    # ----- ОБНОВЛЕНИЕ ПУЛЬ -----
    for b in bullets[:]:
        b.y += bullet_speed
        if b.y < -10:
            bullets.remove(b)

    # ----- ЛОГИКА АСТЕРОИДОВ -----
    if not boss_active:
        asteroids.update()  # Двигаем астероиды

        for a in asteroids:
            # Попадание по астероиду
            for b in bullets[:]:
                if a.rect.colliderect(b):
                    bullets.remove(b)
                    boom_sound.play()
                    score += 1

                    # Астероид перерождается сверху
                    a.rect.y = random.randrange(-500, -50)
                    a.rect.x = random.randrange(0, WIDTH - a.rect.width)

            # Столкновение астероида с игроком
            if a.rect.colliderect(player):
                player_hp -= 1
                player_hit_sound.play()

                a.rect.y = random.randrange(-500, -50)
                a.rect.x = random.randrange(0, WIDTH - a.rect.width)

                if player_hp <= 0:
                    game_over = True

    # ----- ПОЯВЛЕНИЕ БОССА -----
    if score >= 20:
        boss_active = True  # Босс разблокирован

    # ----- ЛОГИКА БОССА -----
    if boss_active and not game_over:
        boss.x += boss_speed  # Движение босса слева направо

        # Отскок босса от краёв экрана
        if boss.left <= 0 or boss.right >= WIDTH:
            boss_speed *= -1

        # Босс случайно стреляет
        if random.randint(1, 40) == 1:
            boss_bullets.append(pygame.Rect(boss.x+80, boss.y+110, 15, 25))

        # Движение пуль босса
        for bb in boss_bullets[:]:
            bb.y += boss_bullet_speed

            if bb.y > HEIGHT:
                boss_bullets.remove(bb)

            # Попадание по игроку
            if bb.colliderect(player):
                player_hp -= 1
                player_hit_sound.play()
                boss_bullets.remove(bb)

                if player_hp <= 0:
                    game_over = True

        # Попадание игрока по боссу
        for b in bullets[:]:
            if boss.colliderect(b):
                bullets.remove(b)
                boom_sound.play()
                boss_hp -= 1

                if boss_hp <= 0:
                    game_win = True
                    game_over = True

    # ----------- ОТРИСОВКА ЭКРАНА -----------
    screen.fill((0,0,0))
    starfield.update()
    starfield.draw(screen)

    # Игрок
    screen.blit(player_img, player)

    # Астероиды
    for a in asteroids:
        screen.blit(a.image, a.rect)

    # Пули игрока
    for b in bullets:
        pygame.draw.rect(screen, (255,255,0), b)

    # Босс
    if boss_active:
        screen.blit(boss_img, boss)
        for bb in boss_bullets:
            pygame.draw.rect(screen, (255,0,0), bb)

    # Текст интерфейса
    font = pygame.font.SysFont("arial", 32)
    screen.blit(font.render(f"Score: {score}", True, (255,255,255)), (10,10))
    screen.blit(font.render(f"HP: {player_hp}", True, (255,255,255)), (10,50))

    # ----------- КОНЕЦ ИГРЫ -----------
    if game_over:
        big = pygame.font.SysFont("arial", 70)
        if game_win:
            text = big.render("YOU WIN!", True, (0,255,0))   # Победа
        else:
            text = big.render("GAME OVER", True, (255,0,0)) # Поражение

        screen.blit(text, (WIDTH//2-150, HEIGHT//2-50))

    pygame.display.update()

pygame.quit()

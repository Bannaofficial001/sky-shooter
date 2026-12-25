import array
import math
import os
import random
import sys
import pygame

# Initialize Pygame and Mixer
pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=1)

# Dynamic Screen Settings (Landscape Fullscreen)
info = pygame.display.Info()
WIDTH = info.current_w if info.current_w > 0 else 800
HEIGHT = info.current_h if info.current_h > 0 else 480
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("Sky Shooter: Space Vanguard")
clock = pygame.time.Clock()

# Colors
BG_COLOR = (10, 10, 25)
WHITE = (255, 255, 255)
PLAYER_COLOR = (52, 152, 219)
ALIEN_COLOR = (231, 76, 60)
LASER_COLOR = (46, 204, 113)
EXPLOSION_COLOR = (230, 126, 34)
BTN_COLOR = (40, 40, 70)
GOLD = (241, 196, 15)


# --- SOUND ENGINE ---
def generate_sound(frequency_list, duration_ms=100, wave_type="sine"):
    sample_rate = 22050
    num_samples = int(sample_rate * (duration_ms / 1000.0))
    buf = array.array("h", [0] * num_samples)
    for i in range(num_samples):
        t = float(i) / sample_rate
        freq_idx = int((t / (duration_ms / 1000.0)) * len(frequency_list))
        freq_idx = min(freq_idx, len(frequency_list) - 1)
        freq = frequency_list[freq_idx]
        val = (
            math.sin(2.0 * math.pi * freq * t)
            if wave_type == "sine"
            else (0.5 if math.sin(2.0 * math.pi * freq * t) > 0 else -0.5)
        )
        buf[i] = int(val * 16383)
    return pygame.mixer.Sound(buffer=buf)


LASER_SOUND = generate_sound([900, 600, 300], duration_ms=120, wave_type="sine")
BLAST_SOUND = generate_sound(
    [random.randint(80, 200) for _ in range(15)],
    duration_ms=250,
    wave_type="square",
)
START_SOUND = generate_sound([400, 600, 800], duration_ms=200, wave_type="sine")


# --- HELPER: DRAW SPACESHIP LOGO ---
def draw_ship_graphic(surface, cx, cy, w, h):
    x = cx - w // 2
    y = cy - h // 2
    points = [
        (x + w // 2, y),
        (x, y + h),
        (x + w // 4, y + h - int(h * 0.25)),
        (x + 3 * w // 4, y + h - int(h * 0.25)),
        (x + w, y + h),
    ]
    pygame.draw.polygon(surface, PLAYER_COLOR, points)
    pygame.draw.polygon(surface, WHITE, points, 2)
    pygame.draw.circle(
        surface, GOLD, (x + w // 2, y + h), random.randint(4, max(5, int(w * 0.15)))
    )


# --- GAME OBJECTS ---
class Player:
    def __init__(self):
        self.width = int(WIDTH * 0.065)
        self.height = int(self.width * 0.85)
        self.x = WIDTH // 2 - self.width // 2
        self.y = HEIGHT - int(HEIGHT * 0.28)
        self.speed = max(7, int(WIDTH * 0.011))

    def draw(self, surface):
        draw_ship_graphic(
            surface,
            self.x + self.width // 2,
            self.y + self.height // 2,
            self.width,
            self.height,
        )

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Laser:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = max(4, int(WIDTH * 0.005))
        self.speed = max(10, int(HEIGHT * 0.02))

    def draw(self, surface):
        pygame.draw.circle(surface, LASER_COLOR, (self.x, self.y), self.radius)
        pygame.draw.circle(
            surface, (200, 255, 200), (self.x, self.y), self.radius + 2, 1
        )

    def update(self):
        self.y -= self.speed

    def get_rect(self):
        return pygame.Rect(
            self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2
        )


class Alien:
    def __init__(self):
        self.width = int(WIDTH * 0.055)
        self.height = int(self.width * 0.7)
        self.x = random.randint(0, max(1, WIDTH - self.width))
        self.y = random.randint(-150, -40)
        self.speed = random.uniform(HEIGHT * 0.004, HEIGHT * 0.008)

    def draw(self, surface):
        pygame.draw.ellipse(
            surface, ALIEN_COLOR, (self.x, self.y, self.width, self.height)
        )
        pygame.draw.ellipse(
            surface,
            WHITE,
            (
                self.x + self.width * 0.25,
                self.y + self.height * 0.18,
                self.width * 0.5,
                self.height * 0.35,
            ),
        )

    def update(self):
        self.y += self.speed

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Particle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.uniform(-4, 4)
        self.vy = random.uniform(-4, 4)
        self.lifetime = 20

    def draw(self, surface):
        if self.lifetime > 0:
            pygame.draw.circle(
                surface,
                EXPLOSION_COLOR,
                (int(self.x), int(self.y)),
                max(1, int(self.lifetime // 4)),
            )

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1


# --- HIGH SCORE SYSTEM ---
SCORE_FILE = "highscore.txt"


def get_high_score():
    try:
        if os.path.exists(SCORE_FILE):
            with open(SCORE_FILE, "r") as f:
                return int(f.read().strip())
    except Exception:
        pass
    return 0


def save_high_score(new_score):
    try:
        if new_score > get_high_score():
            with open(SCORE_FILE, "w") as f:
                f.write(str(new_score))
    except Exception:
        pass


# --- HELPER: DRAW BUTTON ---
def draw_button(surface, rect, text, font, bg=BTN_COLOR, border=WHITE, text_color=WHITE):
    pygame.draw.rect(surface, bg, rect, border_radius=12)
    pygame.draw.rect(surface, border, rect, 2, border_radius=12)
    label = font.render(text, True, text_color)
    surface.blit(label, label.get_rect(center=rect.center))


# --- MAIN GAME LOOP ---
def main():
    game_state = "MENU"  # MENU, PLAYING, GAME_OVER

    player = Player()
    lasers = []
    aliens = []
    particles = []

    # Landscape Touch Controls
    btn_w = int(WIDTH * 0.13)
    btn_h = int(HEIGHT * 0.15)
    btn_y = HEIGHT - btn_h - int(HEIGHT * 0.04)

    left_btn = pygame.Rect(int(WIDTH * 0.04), btn_y, btn_w, btn_h)
    right_btn = pygame.Rect(int(WIDTH * 0.06) + btn_w, btn_y, btn_w, btn_h)
    fire_btn = pygame.Rect(
        WIDTH - int(btn_w * 1.3) - int(WIDTH * 0.04),
        btn_y,
        int(btn_w * 1.3),
        btn_h,
    )

    # Play / Restart Button (Center Screen)
    play_btn = pygame.Rect(
        WIDTH // 2 - int(WIDTH * 0.14),
        HEIGHT // 2 + int(HEIGHT * 0.12),
        int(WIDTH * 0.28),
        int(HEIGHT * 0.14),
    )

    stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT)) for _ in range(60)]

    score = 0
    high_score = get_high_score()
    lives = 3
    alien_spawn_timer = 0
    active_touches = {}

    # Fonts
    title_font = pygame.font.Font(None, int(HEIGHT * 0.13))
    big_font = pygame.font.Font(None, int(HEIGHT * 0.11))
    font = pygame.font.Font(None, int(HEIGHT * 0.06))
    sub_font = pygame.font.Font(None, int(HEIGHT * 0.048))

    def reset_game():
        nonlocal player, lasers, aliens, particles, score, lives, alien_spawn_timer, active_touches
        player = Player()
        lasers = []
        aliens = []
        particles = []
        score = 0
        lives = 3
        alien_spawn_timer = 0
        active_touches = {}
        START_SOUND.play()

    while True:
        screen.fill(BG_COLOR)
        keys = pygame.key.get_pressed()

        # Background Stars Animation
        for i in range(len(stars)):
            x, y = stars[i]
            y += 1.5
            if y > HEIGHT:
                y = 0
                x = random.randint(0, WIDTH)
            stars[i] = (x, y)
            pygame.draw.circle(screen, (150, 150, 200), (int(x), int(y)), 1)

        # --- EVENT HANDLING ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Keyboard Controls (PC testing)
            if event.type == pygame.KEYDOWN:
                if game_state == "MENU" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    reset_game()
                    game_state = "PLAYING"
                elif game_state == "PLAYING" and event.key == pygame.K_SPACE:
                    lasers.append(Laser(player.x + player.width // 2, player.y))
                    LASER_SOUND.play()
                elif game_state == "GAME_OVER" and event.key in (pygame.K_r, pygame.K_RETURN):
                    reset_game()
                    game_state = "PLAYING"

            # Touch Controls (Mobile)
            if event.type == pygame.FINGERDOWN:
                tx = int(event.x * WIDTH)
                ty = int(event.y * HEIGHT)
                active_touches[event.finger_id] = (tx, ty)

                if game_state in ("MENU", "GAME_OVER") and play_btn.collidepoint((tx, ty)):
                    reset_game()
                    game_state = "PLAYING"
                elif game_state == "PLAYING" and fire_btn.collidepoint((tx, ty)):
                    lasers.append(Laser(player.x + player.width // 2, player.y))
                    LASER_SOUND.play()

            if event.type == pygame.FINGERMOTION:
                tx = int(event.x * WIDTH)
                ty = int(event.y * HEIGHT)
                active_touches[event.finger_id] = (tx, ty)

            if event.type == pygame.FINGERUP:
                active_touches.pop(event.finger_id, None)

            # Mouse Click Support (PC)
            if event.type == pygame.MOUSEBUTTONDOWN and not active_touches:
                mx, my = event.pos
                if game_state in ("MENU", "GAME_OVER") and play_btn.collidepoint((mx, my)):
                    reset_game()
                    game_state = "PLAYING"
                elif game_state == "PLAYING" and fire_btn.collidepoint((mx, my)):
                    lasers.append(Laser(player.x + player.width // 2, player.y))
                    LASER_SOUND.play()

        # ==========================
        # 1. START / MENU SCREEN
        # ==========================
        if game_state == "MENU":
            logo_cx, logo_cy = WIDTH // 2, int(HEIGHT * 0.25)
            pygame.draw.circle(screen, (25, 25, 55), (logo_cx, logo_cy), int(HEIGHT * 0.14))
            pygame.draw.circle(screen, PLAYER_COLOR, (logo_cx, logo_cy), int(HEIGHT * 0.14), 3)
            draw_ship_graphic(
                screen,
                logo_cx,
                logo_cy,
                int(HEIGHT * 0.13),
                int(HEIGHT * 0.11),
            )

            title = title_font.render("SKY SHOOTER", True, WHITE)
            screen.blit(title, title.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.46))))

            hs_text = sub_font.render(f"HIGH SCORE: {high_score}", True, GOLD)
            screen.blit(hs_text, hs_text.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.55))))

            draw_button(screen, play_btn, "PLAY", font, bg=PLAYER_COLOR, border=WHITE)

        # ==========================
        # 2. PLAYING STATE
        # ==========================
        elif game_state == "PLAYING":
            move_left = keys[pygame.K_LEFT] or keys[pygame.K_a]
            move_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]

            for pos in active_touches.values():
                if left_btn.collidepoint(pos):
                    move_left = True
                if right_btn.collidepoint(pos):
                    move_right = True

            if move_left:
                player.x = max(0, player.x - player.speed)
            if move_right:
                player.x = min(WIDTH - player.width, player.x + player.speed)

            # Spawn Aliens
            alien_spawn_timer += 1
            spawn_rate = max(25, 65 - score // 10)
            if alien_spawn_timer >= spawn_rate:
                aliens.append(Alien())
                alien_spawn_timer = 0

            # Update Lasers
            for laser in lasers[:]:
                laser.update()
                if laser.y < -20:
                    lasers.remove(laser)

            # Update Aliens & Collisions
            player_rect = player.get_rect()
            for alien in aliens[:]:
                alien.update()
                alien_rect = alien.get_rect()

                hit = False
                for laser in lasers[:]:
                    if alien_rect.colliderect(laser.get_rect()):
                        lasers.remove(laser)
                        aliens.remove(alien)
                        score += 1
                        BLAST_SOUND.play()
                        for _ in range(12):
                            particles.append(
                                Particle(
                                    alien.x + alien.width // 2,
                                    alien.y + alien.height // 2,
                                )
                            )
                        hit = True
                        break

                if hit:
                    continue

                if alien_rect.colliderect(player_rect) or alien.y > HEIGHT:
                    aliens.remove(alien)
                    lives -= 1
                    BLAST_SOUND.play()
                    for _ in range(15):
                        particles.append(
                            Particle(
                                player.x + player.width // 2,
                                player.y + player.height // 2,
                            )
                        )
                    if lives <= 0:
                        save_high_score(score)
                        high_score = max(high_score, score)
                        game_state = "GAME_OVER"

            # Update Particles
            for p in particles[:]:
                p.update()
                if p.lifetime <= 0:
                    particles.remove(p)

            # Draw Game Objects
            player.draw(screen)
            for laser in lasers:
                laser.draw(screen)
            for alien in aliens:
                alien.draw(screen)
            for p in particles:
                p.draw(screen)

            # Draw HUD
            score_surf = font.render(f"SCORE: {score}", True, WHITE)
            lives_surf = font.render(f"LIVES: {lives}", True, ALIEN_COLOR)
            screen.blit(score_surf, (int(WIDTH * 0.03), int(HEIGHT * 0.03)))
            screen.blit(
                lives_surf,
                lives_surf.get_rect(topright=(WIDTH - int(WIDTH * 0.03), int(HEIGHT * 0.03))),
            )

            # Draw Touch Buttons
            draw_button(screen, left_btn, "<", big_font, bg=BTN_COLOR, border=PLAYER_COLOR)
            draw_button(screen, right_btn, ">", big_font, bg=BTN_COLOR, border=PLAYER_COLOR)
            draw_button(screen, fire_btn, "FIRE", font, bg=ALIEN_COLOR, border=GOLD)

        # ==========================
        # 3. GAME OVER SCREEN
        # ==========================
        elif game_state == "GAME_OVER":
            over_text = title_font.render("GAME OVER", True, ALIEN_COLOR)
            screen.blit(over_text, over_text.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.30))))

            sc_text = big_font.render(f"SCORE: {score}", True, WHITE)
            screen.blit(sc_text, sc_text.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.44))))

            hs_text = sub_font.render(f"BEST: {high_score}", True, GOLD)
            screen.blit(hs_text, hs_text.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.54))))

            draw_button(screen, play_btn, "RETRY", font, bg=PLAYER_COLOR, border=WHITE)

        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()

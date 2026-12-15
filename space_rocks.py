# Space Rocks Game
import pygame, random, sys

# Constants
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
FPS = 60

# Trail settings (fire color)
TRAIL_LENGTH = 20
TRAIL_COLOR = (255, 140, 0)  # Fire-like orange

# Asteroid image setup
PERFECT_ASTEROID_SIZE = 64
ASTEROID_PATHS = [f'Asteroid{i}.png' for i in range(1, 7)]

class Explosion:
    def __init__(self, pos, max_radius=60, max_frames=15):
        self.pos = pos
        self.frame = 0
        self.max_frames = max_frames
        self.max_radius = max_radius

    def update(self):
        self.frame += 1

    def draw(self, surface):
        ratio = self.frame / self.max_frames
        radius = int(ratio * self.max_radius)
        alpha = max(255 - int(ratio * 255), 0)
        surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (255, 165, 0, alpha), (radius, radius), radius)
        surface.blit(surf, (self.pos[0] - radius, self.pos[1] - radius))

    def done(self):
        return self.frame >= self.max_frames


def draw_text(text, font, color, surface, x, y):
    img = font.render(text, True, color)
    surface.blit(img, (x, y))


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Space Rocks")
    clock = pygame.time.Clock()

    # Load background
    bg_img = pygame.transform.scale(
        pygame.image.load("SpaceBackground.png").convert(),
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )

    # Load & scale asteroid images
    asteroid_imgs = []
    for path in ASTEROID_PATHS:
        img = pygame.image.load(path).convert_alpha()
        w, h = img.get_size()
        scale = PERFECT_ASTEROID_SIZE / max(w, h)
        asteroid_imgs.append(pygame.transform.scale(img, (int(w*scale), int(h*scale))))

    # Load and scale rocket image
    rocket_img = pygame.transform.scale(
        pygame.image.load("rocket.png").convert_alpha(),
        (50, 75)
    )

    # Load sounds
    crash_sound = pygame.mixer.Sound("crash.wav")
    blast_sound = pygame.mixer.Sound("blast.wav")

    # Fonts
    font = pygame.font.SysFont(None, 30)
    big_font = pygame.font.SysFont(None, 72)
    WHITE = (255, 255, 255)

    # Player setup
    player = rocket_img.get_rect(midbottom=(SCREEN_WIDTH//2, SCREEN_HEIGHT - 10))

    # Game state
    trail = []
    rocks = []
    explosions = []
    score = 0
    lives = 3
    game_over = False

    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if not game_over and event.type == pygame.MOUSEMOTION:
                player.centerx = event.pos[0]
                player.clamp_ip(screen.get_rect())

        # Spawn rate increases with score
        spawn_rate = min(0.2, 0.02 + score * 0.0001)

        # Spawn asteroids if game active
        if not game_over and random.random() < spawn_rate:
            img = random.choice(asteroid_imgs).copy()
            rect = img.get_rect(midbottom=(random.randint(0, SCREEN_WIDTH), 0))
            speed = 3 + score / 200  # slow speed increase
            rocks.append({'img': img, 'rect': rect, 'angle': 0, 'spin': random.uniform(-3, 3), 'speed': speed})

        # Update rocks & collisions
        if not game_over:
            for rock in rocks[:]:
                rock['rect'].y += rock['speed']
                if rock['rect'].colliderect(player):
                    lives -= 1
                    if lives > 0:
                        crash_sound.play()
                        explosions.append(Explosion(rock['rect'].center, max_radius=30, max_frames=10))
                    else:
                        blast_sound.play()
                        explosions.append(Explosion(rock['rect'].center, max_radius=200, max_frames=40))
                        game_over = True
                    rocks.remove(rock)
                elif rock['rect'].top > SCREEN_HEIGHT:
                    rocks.remove(rock)
                    score += 10

        # Update explosions
        for exp in explosions[:]:
            exp.update()
            if exp.done():
                explosions.remove(exp)

        # Draw background image
        screen.blit(bg_img, (0, 0))

        # Draw trail from rocket bottom
        if not game_over:
            trail.insert(0, player.midbottom)
            if len(trail) > TRAIL_LENGTH:
                trail.pop()
            for i, pos in enumerate(trail):
                alpha = max(255 - (255 * i // TRAIL_LENGTH), 0)
                surf = pygame.Surface((10, 10), pygame.SRCALPHA)
                pygame.draw.circle(surf, (*TRAIL_COLOR, alpha), (5, 5), 5)
                screen.blit(surf, (pos[0] - 5, pos[1] - 5))

        # Draw player
        screen.blit(rocket_img, player)

        # Draw & rotate asteroids
        for rock in rocks:
            rock['angle'] += rock['spin']
            rot = pygame.transform.rotate(rock['img'], rock['angle'])
            rrect = rot.get_rect(center=rock['rect'].center)
            screen.blit(rot, rrect)
            rock['rect'] = rrect

        # Draw explosions
        for exp in explosions:
            exp.draw(screen)

        # Draw UI
        draw_text(f"Score: {score}", font, WHITE, screen, 10, 10)
        draw_text(f"Lives: {lives}", font, WHITE, screen, 10, 40)

                # Handle game over display
        if game_over and not explosions:
            # Display GAME OVER
            msg = big_font.render("GAME OVER", True, WHITE)
            msg_rect = msg.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
            screen.blit(msg, msg_rect)
            # Display final score below
            score_msg = font.render(f"Score: {score}", True, WHITE)
            score_rect = score_msg.get_rect(center=(SCREEN_WIDTH//2, msg_rect.bottom + 20))
            screen.blit(score_msg, score_rect)
            pygame.display.flip()
            pygame.time.wait(2000)
            break

        pygame.display.flip()

    pygame.quit()
    print(f"Game Over! Final Score: {score}")
    sys.exit()

if __name__ == "__main__":
    main()

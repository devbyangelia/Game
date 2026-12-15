import pygame
import random
import sys
import math
from pygame.locals import *

# Initialize pygame
pygame.init()
pygame.mixer.init()  # Initialize the mixer for sound

# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (150, 150, 150)

# Available colors for squares
COLORS = [
    (255, 0, 0),    # Red
    (0, 255, 0),    # Green
    (0, 0, 255),    # Blue
    (255, 255, 0),  # Yellow
    (255, 0, 255),  # Magenta
    (0, 255, 255),  # Cyan
    (255, 165, 0),  # Orange
    (128, 0, 128)   # Purple
]

# Game settings
SQUARE_SIZE = 50
INITIAL_SPEED = 2
SPEED_INCREASE_FACTOR = 0.8  # Increased for more dramatic level changes
MAX_SPEED = 20  # Higher maximum speed
SPAWN_RATE = 60  # Initial frames between spawns
INITIAL_LIVES = 3
TARGET_PULSE_SPEED = 0.1  # Speed of the pulse effect

class Square:
    def __init__(self, color, speed):
        self.x = random.randint(0, SCREEN_WIDTH - SQUARE_SIZE)
        self.y = -SQUARE_SIZE
        self.color = color
        self.speed = speed
        self.width = SQUARE_SIZE
        self.clicked = False

    def update(self):
        self.y += self.speed

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.width))
        pygame.draw.rect(screen, BLACK, (self.x, self.y, self.width, self.width), 2)

    def is_clicked(self, mouse_pos):
        mx, my = mouse_pos
        return (self.x <= mx <= self.x + self.width and
                self.y <= my <= self.y + self.width)

    def is_out_of_bounds(self):
        return self.y > SCREEN_HEIGHT

class Game2:
    def __init__(self, screen):
        self.screen = screen
        pygame.display.set_caption("Color Catch Challenger")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)

        self.running = False
        self.squares = []
        self.score = 0
        self.colors_collected = 0  # Track colors collected for leveling up
        self.colors_needed_for_level = 7  # Number of colors needed to level up
        self.lives = INITIAL_LIVES
        self.spawn_counter = 0
        self.current_speed = INITIAL_SPEED
        self.target_color = random.choice(COLORS)
        self.level = 1
        self.spawn_rate = SPAWN_RATE
        self.game_over = False
        self.pulse_value = 0
        self.pulse_direction = 1

        try:
            self.lose_life_sound = pygame.mixer.Sound("sound/pluck.wav")
            print("Sound loaded successfully:", self.lose_life_sound)
        except pygame.error as e:
            print(f"Error loading sound: {e}")
            self.lose_life_sound = None

    def reset_game(self):
        self.squares = []
        self.score = 0
        self.colors_collected = 0  # Track colors collected for leveling up
        self.colors_needed_for_level = 7  # Number of colors needed to level up
        self.lives = INITIAL_LIVES
        self.spawn_counter = 0
        self.current_speed = INITIAL_SPEED
        self.target_color = random.choice(COLORS)
        self.level = 1
        self.spawn_rate = SPAWN_RATE
        self.game_over = False
        self.pulse_value = 0
        self.pulse_direction = 1

    def update_target_color_pulse(self):
        # Update pulse value for target color pulse effect
        self.pulse_value += TARGET_PULSE_SPEED * self.pulse_direction
        if self.pulse_value >= 1:
            self.pulse_value = 1
            self.pulse_direction = -1
        elif self.pulse_value <= 0:
            self.pulse_value = 0
            self.pulse_direction = 1

    def get_pulsed_color(self):
        # Create a pulsed version of the target color
        r, g, b = self.target_color
        pulse_factor = 0.7 + 0.3 * self.pulse_value  # Pulse between 70% and 100% intensity
        return (
            min(255, int(r * pulse_factor)),
            min(255, int(g * pulse_factor)),
            min(255, int(b * pulse_factor))
        )

    def spawn_square(self):
        # Make target color more common as difficulty increases
        # The higher the level, the more likely the target color will appear
        if random.random() < 0.3 + (self.level * 0.05):  # Increasing probability with level
            color = self.target_color
        else:
            # Choose a different color
            available_colors = [c for c in COLORS if c != self.target_color]
            color = random.choice(available_colors)

        self.squares.append(Square(color, self.current_speed))

    def update_game_difficulty(self):
        # Speed increases with level
        self.current_speed = min(MAX_SPEED, INITIAL_SPEED + (self.level - 1) * 0.8)
        # Decrease spawn rate with level (with a minimum)
        self.spawn_rate = max(10, SPAWN_RATE - (self.level - 1) * 5)

    def handle_input(self, event):
        if event.type == QUIT:
            self.running = False
            return False # Signal to quit the entire application
        elif event.type == MOUSEBUTTONDOWN and not self.game_over:
            self.handle_click(event.pos)
        elif event.type == KEYDOWN:
            if event.key == K_r and self.game_over:
                self.reset_game()
            elif event.key == K_ESCAPE:
                self.running = False
                return True # Signal to go back to the main menu
        return False

    def handle_click(self, mouse_pos):
        clicked_correct = False
        for square in self.squares[:]:
            if square.is_clicked(mouse_pos):
                square.clicked = True
                if square.color == self.target_color:
                    self.score += 1
                    self.colors_collected += 1

                    # Check if player should level up
                    if self.colors_collected >= self.colors_needed_for_level:
                        self.level += 1
                        self.colors_collected = 0  # Reset collected colors

                    clicked_correct = True
                else:
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_over = True
                    if self.lose_life_sound:
                        self.lose_life_sound.play()
                self.squares.remove(square)
                break

    def update(self):
        if not self.running:
            return

        if self.game_over:
            return

        # Update difficulty
        self.update_game_difficulty()

        # Spawn new squares
        self.spawn_counter += 1
        if self.spawn_counter >= self.spawn_rate:
            self.spawn_square()
            self.spawn_counter = 0

        # Update existing squares
        for square in self.squares[:]:
            square.update()
            if square.is_out_of_bounds():
                self.squares.remove(square)
                if square.color == self.target_color:
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_over = True
                    if self.lose_life_sound:
                        self.lose_life_sound.play()

        # Update target color pulse effect
        self.update_target_color_pulse()

        # Occasionally change the target color - more frequent at higher levels
        if random.random() < 0.0008 * self.level:
            new_color = random.choice(COLORS)
            while new_color == self.target_color:
                new_color = random.choice(COLORS)
            self.target_color = new_color

        # In higher levels, sometimes spawn multiple squares at once
        if self.level >= 3 and self.spawn_counter >= self.spawn_rate:
            # Spawn additional squares based on level
            extra_squares = min(self.level - 2, 3)  # Maximum 3 extra squares
            for _ in range(extra_squares):
                if random.random() < 0.7:  # 70% chance for each extra square
                    self.spawn_square()

    def draw(self):
        self.screen.fill(WHITE)

        # Draw all squares
        for square in self.squares:
            square.draw(self.screen)

        # Draw UI
        # Score display
        score_text = self.font.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(score_text, (20, 20))

        # Lives display
        lives_text = self.font.render(f"Lives: {self.lives}", True, BLACK)
        self.screen.blit(lives_text, (20, 60))

        # Level display
        level_text = self.font.render(f"Level: {self.level}", True, BLACK)
        self.screen.blit(level_text, (20, 100))

        # Colors collected display
        progress_text = self.font.render(f"Colors: {self.colors_collected}/{self.colors_needed_for_level}", True, BLACK)
        self.screen.blit(progress_text, (20, 140))

        # Progress bar for level up
        progress_bar_width = 200
        progress_bar_height = 20
        progress_bar_x = 20
        progress_bar_y = 180

        # Draw background bar
        pygame.draw.rect(self.screen, GRAY, (progress_bar_x, progress_bar_y, progress_bar_width, progress_bar_height))

        # Draw progress
        if self.colors_needed_for_level > 0:  # Avoid division by zero
            progress_width = int((self.colors_collected / self.colors_needed_for_level) * progress_bar_width)
            progress_width = max(0, min(progress_width, progress_bar_width))  # Ensure within bounds
            pygame.draw.rect(self.screen, self.target_color, (progress_bar_x, progress_bar_y, progress_width, progress_bar_height))

        # Draw border
        pygame.draw.rect(self.screen, BLACK, (progress_bar_x, progress_bar_y, progress_bar_width, progress_bar_height), 2)

        # Target color display with pulse effect
        pulsed_color = self.get_pulsed_color()
        pygame.draw.rect(self.screen, pulsed_color, (SCREEN_WIDTH // 2 - 75, SCREEN_HEIGHT - 100, 150, 50))
        pygame.draw.rect(self.screen, BLACK, (SCREEN_WIDTH // 2 - 75, SCREEN_HEIGHT - 100, 150, 50), 2)
        target_text = self.font.render("Target Color", True, BLACK)
        self.screen.blit(target_text, (SCREEN_WIDTH // 2 - 70, SCREEN_HEIGHT - 140))

        # Game over message
        if self.game_over:
            game_over_text = self.font.render("Game Over! Press R to restart", True, BLACK)
            self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT // 2 - 18))

        pygame.display.flip()

    def level_up_effect(self):
        """Visual effect when leveling up"""
        self.screen.fill(self.target_color)
        level_text = self.font.render(f"LEVEL {self.level}!", True, WHITE)
        text_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(level_text, text_rect)
        pygame.display.flip()
        pygame.time.delay(500)  # Flash for half a second

    def run(self):
        self.running = True
        previous_level = 1
        while self.running:
            for event in pygame.event.get():
                if self.handle_input(event):
                    self.running = False # Set running to False if ESC is pressed
            self.update()

            # Check if level increased
            if self.level > previous_level and not self.game_over:
                self.level_up_effect()
                previous_level = self.level

            self.draw()
            self.clock.tick(FPS)
        return False

if __name__ == "__main__":
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT)) #initialize the screen.
    game = Game2(screen) # Pass the screen into the Game2 object.
    game.run()
    pygame.quit()

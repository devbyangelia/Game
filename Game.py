import pygame
import pygame.freetype  # Added missing import
import sys
import os
import random
import time
from pygame.locals import *

# Initialize Pygame 
pygame.init()
pygame.mixer.init()  # Initialize mixer once here

# Screen settings for the launcher
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Game Launcher")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (150, 150, 150)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
MAGENTA = (255, 0, 255)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
LIGHTGREY = (220, 220, 220)
DARK_BLUE = (30, 144, 255)
LIGHT_BLUE = (173, 216, 230)
CLICKED_COLOR = (150, 150, 150)
DARK_GRAY = (100, 100, 100)
BLUE_HOVER = (0, 120, 215)
BUTTON_HOVER = (180, 10, 40)
# Available colors for squares
COLORS = [RED, GREEN, BLUE, YELLOW, MAGENTA, CYAN, ORANGE, PURPLE]

# Font
font_large = pygame.font.SysFont("Arial", 50)
font_medium = pygame.font.SysFont("Arial", 30)
MATH_FONT = pygame.freetype.SysFont("times new roman", 24)
MATH_BIG_FONT = pygame.freetype.SysFont("times new roman", 32)

# Load background or fallback color (simplified to one method)
def load_background():
    try:
        bg = pygame.image.load("images/Background.jpg").convert()
        return pygame.transform.scale(bg, (WIDTH, HEIGHT))
    except pygame.error:
        try:
            bg = pygame.image.load("images/back.png").convert()
            return pygame.transform.scale(bg, (WIDTH, HEIGHT))
        except pygame.error as e:
            print(f"Error loading background image: {e}")
            bg_surface = pygame.Surface((WIDTH, HEIGHT))
            pygame.draw.rect(bg_surface, LIGHTGREY, (0, 0, WIDTH, HEIGHT))
            return bg_surface

background_image = load_background()

# Define Button class (modified to handle both rectangle and square buttons)
class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, action=None, image_path=None, text_color=WHITE, border_radius=10):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action  # Store the action (function)
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.is_hovered = False
        self.border_radius = border_radius
        self.font = font_small
        self.image = None
        if image_path:
            try:
                self.image = pygame.image.load(image_path).convert_alpha()
                self.image = pygame.transform.scale(self.image, (width + 20, height + 20))
            except pygame.error as e:
                print(f"Could not load image: {image_path}: {e}")
        self.text_surface = self.font.render(text, True, text_color)
        self.text_rect = self.text_surface.get_rect(center=self.rect.center)

    def check_hover(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)

    def handle_event(self, event):
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            if self.is_hovered and self.action:
                return self.action()  # Execute the stored action
        return False

    def draw(self, screen):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=self.border_radius)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=self.border_radius)
        if self.image:
            img_rect = self.image.get_rect(center=self.rect.center)
            screen.blit(self.image, img_rect)
        else:
            screen.blit(self.text_surface, self.text_rect)

    def is_clicked(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)
    
    def draw(self, surface):
        color = DARK_GRAY
        if self.is_clicked and pygame.time.get_ticks() - self.click_time < self.click_duration:
            color = CLICKED_COLOR
        elif self.is_hovered:
            color = self.hover_color
        else:
            color = self.color

        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, BLACK, self.rect, 2, border_radius=8)

        if self.image:
            surface.blit(self.image, self.image_rect)
        else:
            text_surf = font_medium.render(self.text, True, BLACK)
            text_rect = text_surf.get_rect(center=self.rect.center)
            surface.blit(text_surf, text_rect)

    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        return self.is_hovered

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.is_hovered:
            self.is_clicked = True
            self.click_time = pygame.time.get_ticks()
            if self.action:
                return self.action()
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.is_clicked = False
        return False
class MemoryGame:
    def __init__(self, screen):
        self.screen = screen
        self.running = False
        self.gameWidth = 840
        self.gameHeight = 640
        self.picSize = 128
        self.gameColumns = 5
        self.gameRows = 2  # Only 2 rows for 10 cards (5x2)
        self.padding = 10
        self.leftMargin = (self.gameWidth - (self.gameColumns * (self.picSize + self.padding) - self.padding)) // 2
        self.topMargin = (self.gameHeight - (self.gameRows * (self.picSize + self.padding) - self.padding)) // 2
        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)
        self.RED = (220, 20, 60)
        self.BLUE = BLUE
        self.BLUE_HOVER = BLUE_HOVER
        self.BUTTON_HOVER = (180, 10, 40)
        self.selection1 = None
        self.selection2 = None
        self.return_to_menu = False  # Flag to indicate returning to menu
        self.paused = False # Add pause functionality if needed
        self.game_over = False # Add game over state if needed
        self.restart_game = False  # Flag to indicate if the game should restart
        
        # Rules display
        self.show_rules = True  # Initially show the rules
        self.rules_start_time = pygame.time.get_ticks()
        self.rules_duration = 10000  # 10 seconds in milliseconds
        self.rules_font = pygame.font.Font(None, 30)
        self.game_rules = [
            "Welcome to Memory Game!",
            "1.Click on two cards to reveal them.",
            "2.If the pictures match, they stay revealed.",
            "3.If they don't match, they flip back over.",
            "4.Try to find all the matching pairs.",
            "5.Click 'Back to Main Menu' or press 'ESC' to return."
        ]
        
        # Fixed continue button
        self.continue_button = Button(
            WIDTH // 2 - 100,
            HEIGHT - 80,
            200,
            50,
            "Continue",
            color=BLUE,
            hover_color=BLUE_HOVER,
            action=self.skip_rules
        )

        # Create back button (now with correct parameters)
        self.button_font = pygame.font.SysFont(None, 36)
        self.back_button = Button(
            20, 20, 180, 50, 
            "Back to Menu", 
            color=self.RED, 
            hover_color=self.BUTTON_HOVER, 
            action=self.set_return_to_menu
        )
        self.is_back_button_visible = False # Initially hidden

        # Load background with error handling
        try:
            self.backgroundImg = pygame.image.load("images/game2_bg.jpg")
            self.backgroundImg = pygame.transform.scale(self.backgroundImg, (self.gameWidth, self.gameHeight))
        except pygame.error:
            print("Error loading game background, using fallback")
            self.backgroundImg = pygame.Surface((self.gameWidth, self.gameHeight))
            self.backgroundImg.fill(LIGHTGREY)
        self.backgroundImgRect = self.backgroundImg.get_rect()

        # Load sound effects with error handling
        self.correct_sound = None
        self.wrong_sound = None
        try:
            self.correct_sound = pygame.mixer.Sound("sound/bloop_x.wav")
            self.wrong_sound = pygame.mixer.Sound("sound/boing_x.wav")
        except pygame.error as e:
            print(f"Error loading sound effects: {e}")

        # Initialize the game board
        self.init_game_board()

    def init_game_board(self):
        """Initialize or reset the game board"""
        # Load card images
        self.memoryPictures = []
        self.load_cards()
        self.memoryPictures = self.memoryPictures[:5] * 2  # Only 5 pairs = 10 cards
        random.shuffle(self.memoryPictures)

        self.memPics = []
        self.memPicsRect = []
        self.hiddenImg = []
        self.setup_card_images()
        
        # Reset game state
        self.selection1 = None
        self.selection2 = None
        self.game_over = False
        self.restart_game = False

    def load_cards(self):
        """Load card identifiers from the images/card directory"""
        if not os.path.exists("images/card"):
            print("Card directory not found!")
            return
            
        for item in os.listdir("images/card/"):
            if item.endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                self.memoryPictures.append(item.split(".")[0])

    def setup_card_images(self):
        """Set up the card images and their rectangles"""
        for item in self.memoryPictures:
            img_path = os.path.join("images/card", item + ".jpg")
            if not os.path.exists(img_path):
                img_path = os.path.join("images/card", item + ".png")
                if not os.path.exists(img_path):
                    # Use fallback if image doesn't exist
                    pic = pygame.Surface((self.picSize, self.picSize))
                    pic.fill(GRAY)
                    self.memPics.append(pic)
                    continue
                    
            try:
                pic = pygame.image.load(img_path)
                pic = pygame.transform.scale(pic, (self.picSize, self.picSize))
                self.memPics.append(pic)
                rect = pic.get_rect()
                self.memPicsRect.append(rect)
                self.hiddenImg.append(False)
            except pygame.error as e:
                print(f"Error loading card image {img_path}: {e}")
                # Use fallback
                pic = pygame.Surface((self.picSize, self.picSize))
                pic.fill(GRAY)
                self.memPics.append(pic)
                rect = pic.get_rect()
                self.memPicsRect.append(rect)
                self.hiddenImg.append(False)

        # Position the cards
        for i in range(len(self.memPicsRect)):
            self.memPicsRect[i].topleft = (
                self.leftMargin + ((self.picSize + self.padding) * (i % self.gameColumns)),
                self.topMargin + ((self.picSize + self.padding) * (i // self.gameColumns))
            )

    def skip_rules(self):
        self.show_rules = False

    def set_return_to_menu(self):
        self.return_to_menu = True
        self.running = False
        
    def setup_game(self):
    # All initial setup logic should go here
     self.selection1 = None
     self.selection2 = None
     self.score = 0
     self.game_over = False
     self.show_rules = True
     self.hiddenImg = [False] * len(self.memPics)
     self.running = True
     # Add any other setup/reset logic you had at the beginning of the game


    def restart(self):
    # Reset all necessary game variables here directly
     self.selection1 = None
     self.selection2 = None
     self.score = 0
     self.game_over = False
     self.show_rules = True  # or False, depending on your logic
     self.hiddenImg = [False] * len(self.memPics)
     self.running = True
     self.setup_game()
     # If you need to reshuffle or reload images, add that here too



    def flip_animation(self, card_rect, hidden, image, bg_color=None):
        """Improved flip animation that doesn't block the main thread"""
        bg_color = bg_color if bg_color is not None else self.WHITE
        x, y = card_rect.topleft
        
        # Shrink phase
        for scale in range(self.picSize, 0, -16):
            pygame.draw.rect(self.screen, bg_color, (x, y, self.picSize, self.picSize))
            if hidden:
                pygame.draw.rect(self.screen, self.WHITE, (x + (self.picSize - scale) // 2, y, scale, self.picSize))
            else:
                scaled_img = pygame.transform.scale(image, (scale, self.picSize))
                self.screen.blit(scaled_img, (x + (self.picSize - scale) // 2, y))
            pygame.display.update(card_rect)
            
            # Non-blocking delay
            current_time = pygame.time.get_ticks()
            while pygame.time.get_ticks() - current_time < 15:
                pygame.event.pump()  # Process events during the wait

        # Grow phase
        for scale in range(0, self.picSize + 1, 16):
            pygame.draw.rect(self.screen, bg_color, (x, y, self.picSize, self.picSize))
            if hidden:
                scaled_img = pygame.transform.scale(image, (scale, self.picSize))
                self.screen.blit(scaled_img, (x + (self.picSize - scale) // 2, y))
            else:
                pygame.draw.rect(self.screen, self.WHITE, (x + (self.picSize - scale) // 2, y, scale, self.picSize))
            pygame.display.update(card_rect)
            
            # Non-blocking delay
            current_time = pygame.time.get_ticks()
            while pygame.time.get_ticks() - current_time < 15:
                pygame.event.pump()  # Process events during the wait

    def shake_card(self, image, rect, bg_color=None, intensity=5, shakes=6):
        """Improved shake animation that doesn't block the main thread"""
        bg_color = bg_color if bg_color is not None else self.WHITE
        x, y = rect.topleft
        for i in range(shakes):
            offset = intensity if i % 2 == 0 else -intensity
            pygame.draw.rect(self.screen, bg_color, rect)
            self.screen.blit(image, (x + offset, y))
            pygame.display.update(rect)
            
            # Non-blocking delay
            current_time = pygame.time.get_ticks()
            while pygame.time.get_ticks() - current_time < 50:
                pygame.event.pump()  # Process events during the wait
                
        self.screen.blit(image, (x, y))
        pygame.display.update(rect)

    def highlight_match(self, rect1, rect2, color=(0, 255, 0), thickness=5):
        """Highlight matching cards"""
        pygame.draw.rect(self.screen, color, rect1, thickness)
        pygame.draw.rect(self.screen, color, rect2, thickness)
        pygame.display.update([rect1, rect2])
        
        # Non-blocking delay
        current_time = pygame.time.get_ticks()
        while pygame.time.get_ticks() - current_time < 500:
            pygame.event.pump()  # Process events during the wait

    def handle_input(self, event):
     """Handle user input"""
     mouse_pos = pygame.mouse.get_pos()
     self.back_button.check_hover(mouse_pos)
     self.continue_button.check_hover(mouse_pos)

     if event.type == pygame.QUIT:
        self.running = False
        return False  # Signals the main loop to quit

     elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        if self.show_rules:
            if self.continue_button.rect.collidepoint(mouse_pos):
                self.skip_rules()
        elif self.game_over:
            if self.back_button.rect.collidepoint(mouse_pos):
                self.set_return_to_menu()
        else:
            for idx, rect in enumerate(self.memPicsRect):
                if rect.collidepoint(event.pos) and not self.hiddenImg[idx]:
                    if self.selection1 is None:
                        self.selection1 = idx
                        self.flip_animation(self.memPicsRect[self.selection1], True, self.memPics[self.selection1])
                        self.hiddenImg[self.selection1] = True
                    elif self.selection2 is None and idx != self.selection1:
                        self.selection2 = idx
                        self.flip_animation(self.memPicsRect[self.selection2], True, self.memPics[self.selection2])
                        self.hiddenImg[self.selection2] = True

            if self.back_button.rect.collidepoint(mouse_pos):
                self.set_return_to_menu()

     elif event.type == pygame.KEYDOWN:
        if event.key == pygame.K_ESCAPE:
            self.set_return_to_menu()
        elif event.key == pygame.K_r and self.game_over:
            self.restart()  # Properly resets the game
            self.game_over = False
            self.show_rules = False  # Optional: restart without rules
            self.selection1 = None
            self.selection2 = None

     return True  # Keep running the game



    def update(self):
        """Update game state"""
        if self.show_rules:
            if pygame.time.get_ticks() - self.rules_start_time >= self.rules_duration:
                self.show_rules = False
            return # Don't update game logic while showing rules

        if not self.running or self.paused or self.game_over:
            return

        if self.selection1 is not None and self.selection2 is not None:
            # Use a non-blocking delay
            current_time = pygame.time.get_ticks()
            while pygame.time.get_ticks() - current_time < 1000:
                pygame.event.pump()  # Process events during the wait

            if self.memoryPictures[self.selection1] == self.memoryPictures[self.selection2]:
                if self.correct_sound:
                    self.correct_sound.play()
                self.highlight_match(self.memPicsRect[self.selection1], self.memPicsRect[self.selection2])
                self.selection1, self.selection2 = None, None
            else:
                if self.wrong_sound:
                    self.wrong_sound.play()
                self.shake_card(self.memPics[self.selection1], self.memPicsRect[self.selection1])
                self.shake_card(self.memPics[self.selection2], self.memPicsRect[self.selection2])
                self.hiddenImg[self.selection1] = False
                self.hiddenImg[self.selection2] = False
                self.flip_animation(self.memPicsRect[self.selection1], False, self.memPics[self.selection1])
                self.flip_animation(self.memPicsRect[self.selection2], False, self.memPics[self.selection2])
                self.selection1, self.selection2 = None, None

        if all(self.hiddenImg) and len(self.hiddenImg) > 0:
            self.game_over = True
            self.show_end_screen()

    def show_end_screen(self):
        """Show the end game screen with replay option"""
        # Clear screen with background
        self.screen.blit(self.backgroundImg, self.backgroundImgRect)
        
        # Draw all cards in their current state
        for i in range(len(self.memoryPictures)):
            if i < len(self.memPics) and i < len(self.memPicsRect):
                self.screen.blit(self.memPics[i], self.memPicsRect[i])
        
        # Create semi-transparent overlay
        overlay = pygame.Surface((self.gameWidth, self.gameHeight), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))  # Black with 70% opacity
        self.screen.blit(overlay, (0, 0))
        
        # Draw the win message
        title_font = pygame.font.SysFont(None, 80)
        message_font = pygame.font.SysFont(None, 42)
        
        win_text = title_font.render("🎉 You Win! 🎉", True, (255, 215, 0))
        replay_text = message_font.render("Press 'R' to play again", True, (255, 255, 255))
        exit_text = message_font.render("Press ESC to return to menu", True, (255, 255, 255))
        
        win_rect = win_text.get_rect(center=(self.gameWidth // 2, self.gameHeight // 2 - 60))
        replay_rect = replay_text.get_rect(center=(self.gameWidth // 2, self.gameHeight // 2 + 20))
        exit_rect = exit_text.get_rect(center=(self.gameWidth // 2, self.gameHeight // 2 + 70))
        
        self.screen.blit(win_text, win_rect)
        self.screen.blit(replay_text, replay_rect)
        self.screen.blit(exit_text, exit_rect)
        
        pygame.display.flip()

    def draw(self):
        """Draw the game"""
        if self.game_over:
            return  # Don't redraw if showing end screen
            
        self.screen.blit(self.backgroundImg, self.backgroundImgRect)
        
        if self.show_rules:
            # Set a white background for the rules section
            rules_background_rect = pygame.Rect(0, 0, WIDTH, HEIGHT)
            pygame.draw.rect(self.screen, WHITE, rules_background_rect)

            rules_y = 100
            for i, line in enumerate(self.game_rules):
                rule_text = self.rules_font.render(line, True, BLACK)
                rule_rect = rule_text.get_rect(center=(WIDTH // 2, rules_y + i * 30))
                self.screen.blit(rule_text, rule_rect)
            self.continue_button.draw(self.screen)
        else:
            for i in range(len(self.memoryPictures)):
                if i < len(self.memPics) and i < len(self.memPicsRect):  # Ensure indices are valid
                    if self.hiddenImg[i]:
                        self.screen.blit(self.memPics[i], self.memPicsRect[i])
                    else:
                        pygame.draw.rect(self.screen, self.WHITE, self.memPicsRect[i])

        # Draw the back button only if not showing rules and not game over
        if self.back_button and not self.show_rules and not self.game_over:
            self.back_button.draw(self.screen)

        pygame.display.flip()

    def run(self):
        """Main game loop"""
        self.running = True
        clock = pygame.time.Clock()
        
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    return False  # Exit the game entirely
                self.handle_input(event)
                
            self.update()
            if not self.game_over:  # Only draw if not showing end screen
                self.draw()
            clock.tick(60)  # Limit to 60 FPS

        # Clean up resources
        if self.correct_sound:
            self.correct_sound = None
        if self.wrong_sound:
            self.wrong_sound = None
        
        # Return appropriate flag
        if self.restart_game:
            # Need to reinitialize the game before restarting
            self.init_game_board()
            return True  # Continue running the game
        else:
            return not self.return_to_menu  # Return False if going back to menu, True if exiting game
    
    
# -----------game 2 color catch game---------------



# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
WIDTH = SCREEN_WIDTH
HEIGHT = SCREEN_HEIGHT

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (150, 150, 150)
BLUE_HOVER = (0, 120, 215)
BUTTON_HOVER = (180, 10, 40)
RED = (220, 20, 60)
BLUE = (30, 144, 255)
SEMI_TRANSPARENT = (0, 0, 0, 128)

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

# Define font_small globally before the Button class
font_small = pygame.font.Font(None, 24)
font_medium = pygame.font.Font(None, 36)
font_large = pygame.font.Font(None, 74)

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, action=None, image_path=None, text_color=WHITE, border_radius=10):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action  # Store the action (function)
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.is_hovered = False
        self.border_radius = border_radius
        self.font = font_small
        self.image = None
        if image_path:
            try:
                self.image = pygame.image.load(image_path).convert_alpha()
                self.image = pygame.transform.scale(self.image, (width + 20, height + 20))
            except pygame.error as e:
                print(f"Could not load image: {image_path}: {e}")
        self.text_surface = self.font.render(text, True, text_color)
        self.text_rect = self.text_surface.get_rect(center=self.rect.center)

    def check_hover(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)

    def handle_event(self, event):
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            if self.is_hovered and self.action:
                return self.action()  # Execute the stored action
        return False

    def draw(self, screen):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=self.border_radius)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=self.border_radius)
        if self.image:
            img_rect = self.image.get_rect(center=self.rect.center)
            screen.blit(self.image, img_rect)
        else:
            screen.blit(self.text_surface, self.text_rect)

    def is_clicked(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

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
    def skip_rules(self):
        self.show_rules = False
        
    def __init__(self, screen):
        self.screen = screen
        pygame.display.set_caption("Color Catch Challenger")
        self.clock = pygame.time.Clock()
        self.font = font_medium

        self.running = False
        self.paused = False
        self.return_to_menu = False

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
        self.show_rules=True
        self.rules_start_time = pygame.time.get_ticks()
        self.rules_duration=10000
        self.rules_font=pygame.font.Font(None,30)
        self.game_rules = [
            "Welcome to Color Catch!",
            "1.Click on the squares that match the target color.",
            "2.Score points for each correct catch.",
            "3.Avoid clicking on wrong colors - you lose a life!",
            "4.Collect enough correct colors to level up.",
            "5.The game gets faster and more challenging as you progress.",
            "6.Press 'P' to pause the game and 'P' to continue playing.",
            "7.Click 'Back to Menu' or press 'ESC' to return to the main menu."
        ]
        
        self.continue_button = Button(
            SCREEN_WIDTH // 2 - 100,
            SCREEN_HEIGHT - 100,
            200,
            50,
            "Continue",
            BLUE,
            BLUE_HOVER,
            action=self.skip_rules  # Define the action to skip rules
        )

        # Create back button (removed pause button)
        self.back_button = Button(20, 20, 160, 40, "Back to Menu", RED, BUTTON_HOVER, self.set_return_to_menu)

        # Create overlay for pause screen
        self.overlay_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self.overlay_surface.fill((0, 0, 0, 150))  # Semi-transparent black

        # Load button sound
        try:
            self.lose_life_sound = pygame.mixer.Sound("sound/pluck.wav")
            print("Sound loaded successfully")
        except pygame.error as e:
            print(f"Error loading sound: {e}")
            self.button_sound = None
            self.lose_life_sound = None

    def set_return_to_menu(self):
        self.return_to_menu = True
        self.running = False

    def toggle_pause(self):
        self.paused = not self.paused
        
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
        self.paused = False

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
        mouse_pos = pygame.mouse.get_pos()

        # Update button hover states
        self.back_button.check_hover(mouse_pos)
        if self.show_rules:
            self.continue_button.check_hover(mouse_pos)

        if event.type == QUIT:
            self.running = False
            return False

        elif event.type == MOUSEBUTTONDOWN and event.button == 1:
            if self.show_rules:
                self.continue_button.handle_event(event)  # Check if continue button is clicked
            else:
                # Handle game clicks if not paused and not game over
                if not self.paused and not self.game_over:
                    self.handle_click(mouse_pos)
            self.back_button.handle_event(event)

        elif event.type == KEYDOWN:
            if event.key == K_p:
                self.toggle_pause()
            elif event.key == K_r and self.game_over:
                self.reset_game()
            elif event.key == K_ESCAPE:
                self.set_return_to_menu()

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
        if self.show_rules:
            if pygame.time.get_ticks() - self.rules_start_time >= self.rules_duration:
                self.show_rules = False
            return  # Don't update game elements while showing rules

        if not self.running or self.paused or self.game_over:
            return
        if not self.running or self.paused or self.game_over:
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

    def draw_ui(self):
        # Score display
        score_text = self.font.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(score_text, (20, 70))

        # Lives display
        lives_text = self.font.render(f"Lives: {self.lives}", True, BLACK)
        self.screen.blit(lives_text, (20, 110))

        # Level display
        level_text = self.font.render(f"Level: {self.level}", True, BLACK)
        self.screen.blit(level_text, (20, 150))

        # Colors collected display
        progress_text = self.font.render(f"Colors: {self.colors_collected}/{self.colors_needed_for_level}", True, BLACK)
        self.screen.blit(progress_text, (20, 190))

        # Progress bar for level up
        progress_bar_width = 200
        progress_bar_height = 20
        progress_bar_x = 20
        progress_bar_y = 230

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
        pygame.draw.rect(self.screen, pulsed_color, (SCREEN_WIDTH // 2 - 75, SCREEN_HEIGHT - 100,150, 50))
        pygame.draw.rect(self.screen, BLACK, (SCREEN_WIDTH // 2 - 75, SCREEN_HEIGHT - 100, 150, 50), 2)
        target_text = self.font.render("Target Color", True, BLACK)
        self.screen.blit(target_text, (SCREEN_WIDTH // 2 - 70, SCREEN_HEIGHT - 140))

    def draw(self):
        self.screen.fill(WHITE)

        if self.show_rules:
            rules_y = 100
            for line in self.game_rules:
                rule_text = self.rules_font.render(line, True, BLACK)
                rule_rect = rule_text.get_rect(center=(SCREEN_WIDTH // 2, rules_y))
                self.screen.blit(rule_text, rule_rect)
                rules_y += 30
            self.continue_button.draw(self.screen)  # Draw the continue button
        else:
            # Draw all squares
            for square in self.squares:
                square.draw(self.screen)

            # Draw UI elements
            self.draw_ui()

            # Draw back button (removed pause button)
            self.back_button.draw(self.screen)

            # Game over message
            if self.game_over:
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 150))  # Semi-transparent black
                self.screen.blit(overlay, (0, 0))

                game_over_text = self.font.render("Game Over!", True, WHITE)
                game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
                self.screen.blit(game_over_text, game_over_rect)

                score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
                score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                self.screen.blit(score_text, score_rect)

                restart_text = self.font.render("Press R to restart", True, WHITE)
                restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40))
                self.screen.blit(restart_text, restart_rect)

            # Pause overlay
            elif self.paused:
                self.screen.blit(self.overlay_surface, (0, 0))
                pause_text = self.font.render("GAME PAUSED", True, WHITE)
                pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                self.screen.blit(pause_text, pause_rect)

                instruction_text = self.font.render("Press 'P' to resume", True, WHITE)
                instruction_rect = instruction_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40))
                self.screen.blit(instruction_text, instruction_rect)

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
                action = self.handle_input(event)
                if action and self.return_to_menu:
                    return True  # Return to menu

            # Only update game state if not paused
            if not self.paused:
                self.update()

                # Check if level increased
                if self.level > previous_level and not self.game_over:
                    self.level_up_effect()
                    previous_level = self.level

            # Always draw the game state
            self.draw()
            self.clock.tick(FPS)

        return not self.return_to_menu  # False if quitting game, True if returning to menu

#---------------------- Constants for the Math Game----------------------





WIDTH, HEIGHT = 800, 600
MAX_QUESTIONS = 15
QUESTION_TIME = 10

# Colors
WHITE = (255, 255, 255)
BLUE = (30, 144, 255)
YELLOW = (255, 255, 102)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BUTTON_HOVER = (200, 200, 200)
DARK_BLUE = (0, 0, 255)
BLUE_HOVER = (0, 120, 215)

# Initialize Pygame
pygame.init()
pygame.freetype.init()
pygame.mixer.init()

FONT = pygame.freetype.SysFont("times new roman", 24, bold=True)
BIG_FONT = pygame.freetype.SysFont("times new roman", 32, bold=True)

screen = pygame.display.set_mode((WIDTH, HEIGHT))

try:
    sound_correct = pygame.mixer.Sound("sound/Correct.wav")
    sound_wrong = pygame.mixer.Sound("sound/wrong.wav")
except pygame.error:
    sound_correct = pygame.mixer.Sound(buffer=bytearray(1))
    sound_wrong = pygame.mixer.Sound(buffer=bytearray(1))

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, action=None, image_path=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.action = action
        self.font = pygame.font.Font(None, 30)
        self.text_surf = self.font.render(text, True, BLACK)
        self.text_rect = self.text_surf.get_rect(center=self.rect.center)
        self.hovered = False
        self.image = None
        if image_path:
            try:
                self.image = pygame.image.load(image_path).convert_alpha()
                self.image = pygame.transform.scale(self.image, (width + 20, height + 20))
                self.image_rect = self.image.get_rect(center=self.rect.center)
            except pygame.error as e:
                print(f"Error loading image: {e}")

    def draw(self, surface):
        current_color = self.hover_color if self.hovered else self.color
        pygame.draw.rect(surface, current_color, self.rect)
        pygame.draw.rect(surface, BLACK, self.rect, 2)  # Border
        if self.image:
            surface.blit(self.image, self.image_rect)
        else:
            surface.blit(self.text_surf, self.text_rect)

    def check_hover(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.hovered and self.action:
                return self.action()
        return False

class MathGame:
    def __init__(self, screen, main_menu):
        self.screen = screen
        self.main_menu = main_menu
        self.menu_button = Button(600, HEIGHT - 90, 150, 40, "Back to Menu", RED, BUTTON_HOVER, self.go_to_menu)
        self.continue_button = Button(WIDTH // 2 - 100, HEIGHT - 100, 200, 50, "Continue", BLUE, BLUE_HOVER, self.hide_rules)

        self.score = 0
        self.qn_num = 0
        self.selected_idx = None
        self.feedback = None
        self.feedback_timer = None
        self.start_time = 0
        self.question_active = False
        self.q_text = ""
        self.options = []
        self.correct_answer = None
        self.running = True
        self.game_over = False
        self.game_over_timer = None
        self.show_rules = True  # Control showing rules

    def go_to_menu(self):
        self.running = False
        self.game_over = False
        self.show_rules = False

    def hide_rules(self):
        self.show_rules = False

    def generate_question(self):
        # Randomly choose operation type
        operation = random.choice(['+', '-', '×', '÷'])
        
        if operation == '+':
            # Addition: 1-10 + 1-10
            n1, n2 = random.randint(1, 10), random.randint(1, 10)
            self.correct_answer = n1 + n2
            self.q_text = f"{n1} + {n2}"
            
        elif operation == '-':
            # Subtraction: ensure result is positive
            n1 = random.randint(5, 15)
            n2 = random.randint(1, n1)
            self.correct_answer = n1 - n2
            self.q_text = f"{n1} - {n2}"
            
        elif operation == '×':
            # Multiplication: keep numbers smaller for easier calculation
            n1, n2 = random.randint(1, 8), random.randint(1, 8)
            self.correct_answer = n1 * n2
            self.q_text = f"{n1} × {n2}"
            
        else:  # Division
            # Division: ensure whole number result
            n2 = random.randint(2, 8)
            self.correct_answer = random.randint(1, 10)
            n1 = self.correct_answer * n2
            self.q_text = f"{n1} ÷ {n2}"

        # Generate options
        self.options = [self.correct_answer]
        while len(self.options) < 4:
            if operation == '+':
                fake = random.randint(max(1, self.correct_answer - 8), self.correct_answer + 8)
            elif operation == '-':
                fake = random.randint(max(0, self.correct_answer - 5), self.correct_answer + 5)
            elif operation == '×':
                fake = random.randint(max(1, self.correct_answer - 15), self.correct_answer + 15)
            else:  # Division
                fake = random.randint(max(1, self.correct_answer - 5), self.correct_answer + 5)
                
            if fake not in self.options and fake >= 0:
                self.options.append(fake)
        random.shuffle(self.options)

    def start_question(self):
        self.generate_question()
        self.selected_idx = None
        self.feedback = None
        self.feedback_timer = None
        self.start_time = time.time()
        self.question_active = True

    def check_answer(self):
        if self.selected_idx is not None:
            selected_answer = self.options[self.selected_idx]
            self.feedback = "correct" if selected_answer == self.correct_answer else "wrong"
            if self.feedback == "correct":
                self.score += 1
                sound_correct.play()
            else:
                sound_wrong.play()
            self.feedback_timer = time.time()

    def update(self, events, dt):
        if not self.running:
            return

        mouse_pos = pygame.mouse.get_pos()
        self.menu_button.check_hover(mouse_pos)

        # Check ESC key regardless of state (rules, game, or game over)
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.go_to_menu()

        if self.show_rules:
            # While showing rules, just return here to avoid game updates
            return

        if self.game_over:
            if self.game_over_timer is None:
                self.game_over_timer = time.time()
                self.running = False
            return

        if not self.question_active:
            if self.qn_num < MAX_QUESTIONS:
                self.start_question()
            else:
                self.game_over = True
                self.game_over_timer = time.time()
            return

        elapsed = time.time() - self.start_time
        self.remaining_time = max(0, QUESTION_TIME - int(elapsed))

        if self.feedback and time.time() - self.feedback_timer > 1:
            self.qn_num += 1
            self.question_active = False
            return

        if self.remaining_time <= 0 and not self.feedback:
            self.feedback = "wrong"
            sound_wrong.play()
            self.feedback_timer = time.time()

        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
                return True
            self.menu_button.handle_event(event)
            if not self.feedback:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.selected_idx = (self.selected_idx - 1) % 4 if self.selected_idx is not None else 0
                    elif event.key == pygame.K_DOWN:
                        self.selected_idx = (self.selected_idx + 1) % 4 if self.selected_idx is not None else 0
                    elif event.key == pygame.K_RETURN and self.selected_idx is not None:
                        self.check_answer()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    for i, opt in enumerate(self.options):
                        rect = pygame.Rect(120, 110 + i * 70, 400, 50)
                        if rect.collidepoint(mouse_pos):
                            self.selected_idx = i
                            self.check_answer()

        return None

    def draw(self):
        self.screen.fill(WHITE)

        if self.show_rules:
            self.draw_game_rules()
        elif self.game_over:
            result_text_surface, _ = BIG_FONT.render(f"Your Score: {self.score}/{MAX_QUESTIONS}", BLACK)
            result_rect = result_text_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30))
            self.screen.blit(result_text_surface, result_rect)
            menu_instruction_surface, _ = FONT.render("Click anywhere to return to Menu or Press 'R' to repeat the game", BLACK)
            menu_rect = menu_instruction_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30))
            self.screen.blit(menu_instruction_surface, menu_rect)
        else:
            FONT.render_to(self.screen, (20, 20), f"Question {self.qn_num + 1}/{MAX_QUESTIONS}", BLACK)
            question_text = f"{self.q_text} = ?"
            text_surface, _ = BIG_FONT.render(question_text, BLACK)
            text_rect = text_surface.get_rect() # Get the initial rect
            text_rect.centerx = WIDTH // 2.5      # Center horizontally
            text_rect.y = 60                   # Set the vertical position
            self.screen.blit(text_surface, text_rect)
            mouse_pos = pygame.mouse.get_pos()

            for i, opt in enumerate(self.options):
                rect = pygame.Rect(120, 110 + i * 70, 400, 50)
                color = BLUE
                if rect.collidepoint(mouse_pos):
                    color = (35, 105, 178)
                if i == self.selected_idx:
                    color = YELLOW
                if self.feedback and i == self.selected_idx:
                    color = GREEN if self.feedback == "correct" else RED
                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, BLACK, rect, 2)
                FONT.render_to(self.screen, (rect.x + 170, rect.y + 12), str(opt), BLACK)

            pygame.draw.circle(self.screen, DARK_BLUE, (580, 60), 25)
            FONT.render_to(self.screen, (570, 50), str(self.remaining_time if hasattr(self, 'remaining_time') else QUESTION_TIME), WHITE)

            self.menu_button.draw(self.screen)

        pygame.display.flip()

    def draw_game_rules(self):
        rules = [
            "Welcome to the Math Quiz Game!",
            "",
            "Rules:",
            "- You will be asked 15 math questions.",
            "- Questions include addition, subtraction, multiplication, and division.",
            "- Each question has four possible answers.",
            "- You have 10 seconds to answer each question.",
            "- Use UP/DOWN arrows or click to select.",
            "- Press ENTER to confirm your answer.",
            "",
            "Try to get as many correct as possible!"
        ]

        y = 40
        for line in rules:
            FONT.render_to(self.screen, (40, y), line, BLACK)
            y += 30

        self.continue_button.draw(self.screen)
        self.continue_button.check_hover(pygame.mouse.get_pos())

    def run(self, screen, main_menu):
        self.screen = screen
        self.main_menu = main_menu
        self.running = True
        self.game_over = False
        self.show_rules = True
        self.rules_start_time = time.time()
        self.score = 0
        self.qn_num = 0
        self.selected_idx = None
        self.feedback = None
        self.feedback_timer = None
        self.start_time = 0
        self.question_active = False

        clock = pygame.time.Clock()
        while self.running:
            dt = clock.tick(60) / 1000.0
            events = pygame.event.get()

            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
                    return True

                # ESC returns to main menu from anywhere
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                        return False
                    # R to repeat game after it ends
                    if self.game_over and event.key == pygame.K_r:
                        return self.run(self.screen, self.main_menu)

                if self.game_over and event.type == pygame.MOUSEBUTTONDOWN:
                    self.running = False
                    return False

                if self.show_rules:
                    self.continue_button.handle_event(event)
                else:
                    self.menu_button.handle_event(event)

            if self.show_rules and time.time() - self.rules_start_time >= 10:
                self.show_rules = False

            self.update(events, dt)
            self.draw()

        return False

            
# ---------- Game 4 Space Rock -----------------


# Constants
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
FPS = 60
TRAIL_LENGTH = 20
TRAIL_COLOR = (255, 140, 0)  # Orange

# Assets
ASTEROID_PATHS = [f"images/Asteroid{i}.png" for i in range(1, 7)]

# High Score File
HIGHSCORE_FILE = "highscore.txt"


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
        surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (255, 165, 0, alpha), (radius, radius), radius)
        surface.blit(surf, (self.pos[0] - radius, self.pos[1] - radius))

    def done(self):
        return self.frame >= self.max_frames


def draw_text(text, font, color, surface, x, y):
    img = font.render(text, True, color)
    surface.blit(img, (x, y))


class SpaceRockGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Space Rocks")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 30)
        self.big_font = pygame.font.SysFont(None, 72)
        self.WHITE = (255, 255, 255)
        self.running = True
        self.pause_font = pygame.font.SysFont("Arial", 30, bold=False)

        # Load images
        self.bg_img = pygame.transform.scale(
            pygame.image.load("images/SpaceBackground.png").convert(),
            (SCREEN_WIDTH, SCREEN_HEIGHT),
        )
        self.rocket_img = pygame.transform.scale(
            pygame.image.load("images/rocket.png").convert_alpha(), (50, 75)
        )

        self.asteroid_imgs = [
            pygame.transform.scale(pygame.image.load(path).convert_alpha(), (64, 64))
            for path in ASTEROID_PATHS
        ]

        # Load sounds
        self.crash_sound = pygame.mixer.Sound("sound/crash.wav")
        self.blast_sound = pygame.mixer.Sound("sound/blast.wav")

        self.high_score = self.load_high_score()

    def load_high_score(self):
        """Loads the high score from a file."""
        if os.path.exists(HIGHSCORE_FILE):
            try:
                with open(HIGHSCORE_FILE, "r") as f:
                    return int(f.read().strip())
            except (IOError, ValueError):
                return 0  # Return 0 if file is corrupted or empty
        return 0

    def save_high_score(self):
        """Saves the current high score to a file."""
        with open(HIGHSCORE_FILE, "w") as f:
            f.write(str(self.high_score))

    def show_rules_screen(self):
        start_time = pygame.time.get_ticks()
        showing = True

        continue_button_width, continue_button_height = 200, 50
        continue_button_x = (SCREEN_WIDTH - continue_button_width) // 2
        continue_button_y = SCREEN_HEIGHT - 100
        continue_button_rect = pygame.Rect(
            continue_button_x, continue_button_y, continue_button_width, continue_button_height
        )
        button_color = (30, 144, 255)
        button_hover_color = (0, 120, 215)
        button_text_color = (255, 255, 255)

        while showing:
            self.screen.fill((255, 255, 255))
            text_color = (0, 0, 0)
            title_color = (0, 0, 128)

            draw_text("Welcome to Space Rocks!", self.big_font, title_color, self.screen, 100, 100)
            draw_text("Rules:", self.font, text_color, self.screen, 100, 200)
            draw_text("1. Move the rocket with your mouse.", self.font, text_color, self.screen, 100, 240)
            draw_text("2. Avoid the asteroids.", self.font, text_color, self.screen, 100, 270)
            draw_text("3. Survive as long as possible to score!", self.font, text_color, self.screen, 100, 300)
            draw_text("4. Press P to Pause and Continue", self.font, text_color, self.screen, 100, 330)
            draw_text("5. Press ESC to go to Main Menu", self.font, text_color, self.screen, 100, 360)
            draw_text(f"High Score: {self.high_score}", self.font, text_color, self.screen, 100, 400)

            mouse_pos = pygame.mouse.get_pos()

            current_button_color = (
                button_hover_color if continue_button_rect.collidepoint(mouse_pos) else button_color
            )
            pygame.draw.rect(self.screen, current_button_color, continue_button_rect, border_radius=10)
            pygame.draw.rect(self.screen, (0, 0, 0), continue_button_rect, 2, border_radius=10)

            button_font = pygame.font.SysFont(None, 36)
            button_text = button_font.render("Continue", True, button_text_color)
            text_rect = button_text.get_rect(center=continue_button_rect.center)
            self.screen.blit(button_text, text_rect)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        return True
                    elif event.key == pygame.K_ESCAPE:
                        return False  # ESC to main menu
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if continue_button_rect.collidepoint(mouse_pos):
                        return True  # CONTINUE clicked

            if pygame.time.get_ticks() - start_time >= 10000:
                return True  # Auto-continue after 10 seconds

            pygame.display.flip()
            self.clock.tick(FPS)

    def run(self):
        proceed = self.show_rules_screen()
        if not proceed:
            return  # return to main menu if you entered ESC

        while True:  # Outer loop for restarting the game
            player = self.rocket_img.get_rect(midbottom=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 10))
            trail, rocks, explosions = [], [], []
            score, lives = 0, 3
            paused, game_over = False, False

            # Inner loop for active gameplay
            while self.running:
                self.clock.tick(FPS)
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                        # If quitting from the game, save high score
                        if score > self.high_score:
                            self.high_score = score
                            self.save_high_score()
                        pygame.quit()
                        sys.exit()
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_p:
                            paused = not paused
                        elif event.key == pygame.K_ESCAPE:
                            # Check and save high score before returning to main menu
                            if score > self.high_score:
                                self.high_score = score
                                self.save_high_score()
                            return  # Go back to main menu
                    elif not paused and not game_over and event.type == pygame.MOUSEMOTION:
                        player.centerx = event.pos[0]
                        player.clamp_ip(self.screen.get_rect())

                if paused:
                    draw_text(
                        "Game Paused - Press P to Resume",
                        self.pause_font,
                        self.WHITE,
                        self.screen,
                        SCREEN_WIDTH // 2 - 220,
                        SCREEN_HEIGHT // 2,
                    )
                    pygame.display.flip()
                    continue

                # Spawn rocks
                spawn_rate = min(0.2, 0.02 + score * 0.0001)
                if not game_over and random.random() < spawn_rate:
                    img = random.choice(self.asteroid_imgs).copy()
                    rect = img.get_rect(midbottom=(random.randint(0, SCREEN_WIDTH), 0))
                    speed = 3 + score / 200
                    rocks.append({'img': img, 'rect': rect, 'angle': 0, 'spin': random.uniform(-3, 3), 'speed': speed})

                # Update rocks
                if not game_over:
                    for rock in rocks[:]:
                        rock['rect'].y += rock['speed']
                        if rock['rect'].colliderect(player):
                            lives -= 1
                            if lives > 0:
                                self.crash_sound.play()
                                explosions.append(Explosion(rock['rect'].center, max_radius=30, max_frames=10))
                            else:
                                self.blast_sound.play()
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

                # Draw everything
                self.screen.blit(self.bg_img, (0, 0))

                # Rocket trail
                if not game_over:
                    trail.insert(0, player.midbottom)
                    if len(trail) > TRAIL_LENGTH:
                        trail.pop()
                    for i, pos in enumerate(trail):
                        alpha = max(255 - (255 * i // TRAIL_LENGTH), 0)
                        surf = pygame.Surface((10, 10), pygame.SRCALPHA)
                        pygame.draw.circle(surf, (*TRAIL_COLOR, alpha), (5, 5), 5)
                        self.screen.blit(surf, (pos[0] - 5, pos[1] - 5))

                self.screen.blit(self.rocket_img, player)

                for rock in rocks:
                    rock['angle'] += rock['spin']
                    rot = pygame.transform.rotate(rock['img'], rock['angle'])
                    rrect = rot.get_rect(center=rock['rect'].center)
                    self.screen.blit(rot, rrect)
                    # Update rock['rect'] with the rotated rect's properties for accurate collision
                    rock['rect'] = rrect.copy()


                for exp in explosions:
                    exp.draw(self.screen)

                draw_text(f"Score: {score}", self.font, self.WHITE, self.screen, 10, 10)
                draw_text(f"Lives: {lives}", self.font, self.WHITE, self.screen, 10, 40)
                draw_text(f"High Score: {self.high_score}", self.font, self.WHITE, self.screen, 10, 70)

                # Game Over Screen and Options
                if game_over and not explosions:
                    # Check and update high score
                    if score > self.high_score:
                        self.high_score = score
                        self.save_high_score()

                    # Display Game Over and Score
                    msg = self.big_font.render("GAME OVER", True, self.WHITE)
                    msg_rect = msg.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
                    self.screen.blit(msg, msg_rect)

                    score_msg = self.font.render(f"Final Score: {score}", True, self.WHITE)
                    score_rect = score_msg.get_rect(center=(SCREEN_WIDTH // 2, msg_rect.bottom + 10))
                    self.screen.blit(score_msg, score_rect)

                    # Display New High Score message if applicable
                    if score == self.high_score and score > 0: # Only show if a new high score was set
                        new_high_score_msg = self.font.render("NEW HIGH SCORE!", True, (255, 255, 0))  # Yellow color
                        new_high_score_rect = new_high_score_msg.get_rect(
                            center=(SCREEN_WIDTH // 2, score_rect.bottom + 30)
                        )
                        self.screen.blit(new_high_score_msg, new_high_score_rect)

                    # Display Restart/Main Menu options
                    restart_msg = self.font.render("Press R to Restart", True, self.WHITE)
                    restart_rect = restart_msg.get_rect(
                        center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100)
                    )
                    self.screen.blit(restart_msg, restart_rect)

                    main_menu_msg = self.font.render("Press ESC for Main Menu", True, self.WHITE)
                    main_menu_rect = main_menu_msg.get_rect(
                        center=(SCREEN_WIDTH // 2, restart_rect.bottom + 20)
                    )
                    self.screen.blit(main_menu_msg, main_menu_rect)

                    pygame.display.flip()

                    # Wait for R or ESC input
                    waiting_for_input = True
                    while waiting_for_input:
                        for event in pygame.event.get():
                            if event.type == pygame.QUIT:
                                self.running = False
                                pygame.quit()
                                sys.exit()
                            if event.type == pygame.KEYDOWN:
                                if event.key == pygame.K_r:
                                    waiting_for_input = False
                                    break # Break from inner event loop
                                elif event.key == pygame.K_ESCAPE:
                                    waiting_for_input = False
                                    return # Return to main menu (breaks outer while True loop too)
                        self.clock.tick(FPS) # Keep the loop running smoothly

                    # If R was pressed, the outer while True loop will restart the game
                    break # Break from inner gameplay loop to restart the game
                pygame.display.flip()

class MainMenu:
    def __init__(self, screen):
        self.screen = screen
        self.running = True

        # --- Button layout ---
        button_size = 100  # All buttons are square
        num_buttons = 4 # Corrected to 4 games
        spacing = 60  # Space between buttons
        total_spacing = (num_buttons - 1) * spacing
        total_button_width = num_buttons * button_size
        left_margin = (WIDTH - (total_button_width + total_spacing)) // 2 # Calculate left margin for centering.

        button_y = HEIGHT // 2 - button_size // 2  # Center buttons vertically

        self.game1_button = Button(
            left_margin,
            button_y,
            button_size,
            button_size,
            "Memory Game",
            BLUE,
            BLUE_HOVER,
            action=self.start_game1,
            image_path="images/download.png",
        )
        self.game2_button = Button(
            left_margin + button_size + spacing,
            button_y,
            button_size,
            button_size,
            "Color Catch",
            BLUE,
            BLUE_HOVER,
            action=self.start_game2,
            image_path="images/images.png",
        )
        self.math_game_button = Button( # Corrected x-coordinate
            left_margin + 2 * (button_size + spacing),
            button_y,
            button_size,
            button_size,
            "Math game",
            BLUE,
            BLUE_HOVER,
            action=self.start_game3,
            image_path="images/unnamed.png",
            )

        self.game4_button = Button( # Corrected x-coordinate
            left_margin + 3 * (button_size + spacing),
            button_y,
            button_size,
            button_size,
            "Space rock",
            BLUE,
            BLUE_HOVER,
            action=self.start_game4,
            image_path="images/space_rock_icon.jpeg",
            )

        self.quit_button = Button(
            WIDTH // 2 - button_size // 2,
            HEIGHT - button_size - 40,  # 40 pixels from bottom
            button_size,
            button_size,
            "Quit",
            RED,
            BUTTON_HOVER,
            action=self.quit_game,
)

        self.buttons = [self.game1_button, self.game2_button, self.math_game_button, self.game4_button, self.quit_button] # Added math_game_button

    def start_game1(self):
        game = MemoryGame(self.screen)
        game_return = game.run()
        return game_return

    def start_game2(self):
        game = Game2(self.screen)
        game_return = game.run()
        return game_return

    def start_game3(self):
        game = MathGame(self.screen, self)
        game_return = game.run(self.screen, self)
        self.running = True
        return False


    def start_game4(self):
        game = SpaceRockGame()
        game.screen = self.screen
        game_return = game.run()
        return False # Assuming SpaceRockGame doesn't have a specific return to menu

    def quit_game(self):
        self.running = False
        return True

    def handle_events(self):
     for event in pygame.event.get():
        if event.type == pygame.QUIT:
            self.running = False
            return True
        mouse_pos = pygame.mouse.get_pos()
        for button in self.buttons:
            button.check_hover(mouse_pos)
            if button.handle_event(event) == True: # Only if the button's action returns True (quit)
                return True
     return False

    def run(self):
        clock = pygame.time.Clock()
        print("Entering MainMenu run() method")
        while self.running:
            print("Inside MainMenu running loop")
            quit_launcher = self.handle_events()
            if quit_launcher:
                print("handle_events returned True")
                return True
            print("Calling MainMenu draw()")
            self.draw()
            print("MainMenu draw() finished")
            clock.tick(60)
        print("Exiting MainMenu run() method (self.running is False)")
        return True

    def draw(self):
        if background_image:
            self.screen.blit(background_image, (0, 0))
        else:
            self.screen.fill(WHITE)
        title_surf = font_large.render("Game Launcher", True, BLACK)
        title_rect = title_surf.get_rect(center=(WIDTH // 2, 100))
        self.screen.blit(title_surf, title_rect)
        for button in self.buttons:
            button.draw(self.screen)
        pygame.display.flip()

# Main function
def main():
    print("Starting main function")
    # Initialize the main menu
    menu = MainMenu(screen)
    print("MainMenu instance created")

    # Run the game
    quit_game = False
    while not quit_game:
        print("Entering MainMenu run loop")
        quit_game = menu.run() # menu.run() will now return True only on explicit quit
        print("Exited MainMenu run loop")

    # Clean up
    print("Quitting Pygame")
    pygame.quit()
    sys.exit()

# Run the main function
if __name__ == "__main__":
    main()

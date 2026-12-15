# ---------- Import required libraries ----------
import pygame
import pygame.freetype
import random
import sys
import time

# ---------- Game Constants ----------
WIDTH, HEIGHT = 640, 480
MAX_QUESTIONS = 15
QUESTION_TIME = 10  # seconds

# ---------- Colors set up ----------
WHITE = (255, 255, 255)
LIGHTGREY = (220, 220, 220)
DARK_BLUE = (30, 144, 255)
YELLOW = (255, 255, 102)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)

# ---------- Initialize Pygame modules ----------
pygame.init()
pygame.freetype.init()
pygame.mixer.init()

# ---------- Fonts ----------
FONT = pygame.freetype.SysFont("times new roman", 24)
BIG_FONT = pygame.freetype.SysFont("times new roman", 32)

# ---------- Load Sound Effects ----------
try:
    sound_correct = pygame.mixer.Sound("Correct.wav")
    sound_wrong = pygame.mixer.Sound("wrong.wav")
except pygame.error:
    sound_correct = pygame.mixer.Sound(buffer=bytearray(1))
    sound_wrong = pygame.mixer.Sound(buffer=bytearray(1))

# ---------- Generate a New Math Question ----------
def generate_question():
    operations = ['+', '-', '×', '÷']
    operation = random.choice(operations)

    if operation == '+':
        n1, n2 = random.randint(1, 10), random.randint(1, 10)
        answer = n1 + n2
    elif operation == '-':
        n1 = random.randint(5, 15)
        n2 = random.randint(1, n1)
        answer = n1 - n2
    elif operation == '×':
        n1, n2 = random.randint(1, 8), random.randint(1, 8)
        answer = n1 * n2
    else:  # Division
        n2 = random.randint(2, 8)
        answer = random.randint(1, 10)
        n1 = answer * n2

    question_text = f"{n1} {operation} {n2}"

    options = [answer]
    while len(options) < 4:
        fake = random.randint(max(0, answer - 5), answer + 5)
        if fake not in options:
            options.append(fake)
    random.shuffle(options)

    return question_text, options, answer
# ---------- Display Instructions Screen ----------
def show_instructions(screen):
    while True:
        # Fill with white background
        screen.fill(WHITE)

        # Display game title and instructions
        BIG_FONT.render_to(screen, (80, 100), "Welcome to Math Challenge!", BLACK)
        FONT.render_to(screen, (80, 150), "1. You must complete 15 questions to finish the game.", BLACK)
        FONT.render_to(screen, (80, 180), "2. You have 10 seconds to answer each question.", BLACK)
        FONT.render_to(screen, (80, 210), "3. Choose the correct answer from 4 options.", BLACK)
        FONT.render_to(screen, (80, 240), "4. Earn points for every correct answer.", BLACK)
        FONT.render_to(screen, (80, 270), "5. Use arrow keys or mouse to select your answer.", BLACK)
        FONT.render_to(screen, (80, 310), "Click 'Continue' to start.", BLACK)

        # Draw the Continue button
        button_rect = pygame.Rect(220, 360, 200, 50)
        pygame.draw.rect(screen, DARK_BLUE, button_rect)
        FONT.render_to(screen, (button_rect.x + 40, button_rect.y + 15), "Continue", WHITE)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and button_rect.collidepoint(event.pos):
                return  # Exit instructions

        pygame.display.flip()

# ---------- Game Loop ----------
def game_loop(screen):
    score = 0
    question_num = 1
    q_text, options, correct = generate_question()
    selected_idx = 0
    feedback = None
    feedback_timer = None

    while question_num <= MAX_QUESTIONS:
        start_time = time.time()

        while True:
            elapsed = time.time() - start_time
            remaining_time = max(0, QUESTION_TIME - int(elapsed))

            # Fill background with white
            screen.fill(WHITE)

            FONT.render_to(screen, (20, 20), f"Question {question_num}/{MAX_QUESTIONS}", BLACK)
            FONT.render_to(screen, (20, 60), f"{q_text} = ?", BLACK)

            mouse_pos = pygame.mouse.get_pos()
            hover_idx = None

            # Draw answer options
            for i, opt in enumerate(options):
                rect = pygame.Rect(120, 110 + i * 70, 400, 50)
                color = DARK_BLUE
                if rect.collidepoint(mouse_pos):
                    color = tuple(min(255, int(c * 1.1)) for c in color)
                    hover_idx = i
                if i == selected_idx:
                    color = YELLOW
                if feedback and i == selected_idx:
                    color = GREEN if feedback == "correct" else RED

                pygame.draw.rect(screen, color, rect)
                pygame.draw.rect(screen, BLACK, rect, 2)
                FONT.render_to(screen, (rect.x + 170, rect.y + 12), str(opt), BLACK)

            # Draw timer circle
            pygame.draw.circle(screen, DARK_BLUE, (580, 60), 25)
            FONT.render_to(screen, (570, 50), str(remaining_time), WHITE)

            pygame.display.flip()

            if feedback and time.time() - feedback_timer > 1:
                question_num += 1
                if question_num > MAX_QUESTIONS:
                    return score
                q_text, options, correct = generate_question()
                selected_idx = 0
                feedback = None
                feedback_timer = None
                break

            if remaining_time <= 0 and not feedback:
                feedback = "wrong"
                sound_wrong.play()
                feedback_timer = time.time()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if not feedback:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_UP:
                            selected_idx = (selected_idx - 1) % 4
                        elif event.key == pygame.K_DOWN:
                            selected_idx = (selected_idx + 1) % 4
                        elif event.key == pygame.K_RETURN:
                            if options[selected_idx] == correct:
                                feedback = "correct"
                                score += 1
                                sound_correct.play()
                            else:
                                feedback = "wrong"
                                sound_wrong.play()
                            feedback_timer = time.time()

                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and hover_idx is not None:
                        selected_idx = hover_idx
                        if options[selected_idx] == correct:
                            feedback = "correct"
                            score += 1
                            sound_correct.play()
                        else:
                            feedback = "wrong"
                            sound_wrong.play()
                        feedback_timer = time.time()

# ---------- Final Score Screen ----------
def show_final_score(screen, score):
    while True:
        # Fill background with white
        screen.fill(WHITE)

        BIG_FONT.render_to(screen, (200, 150), f"Your Score: {score}/{MAX_QUESTIONS}", BLACK)
        FONT.render_to(screen, (180, 220), "Press R to Restart or Q to Quit", BLACK)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return True
                if event.key == pygame.K_q:
                    pygame.quit()
                    sys.exit()

        pygame.display.flip()

# ---------- Main Function ----------
def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Math Challenge")

    while True:
        show_instructions(screen)
        score = game_loop(screen)
        if not show_final_score(screen, score):
            break

# ---------- Run Game ----------
if __name__ == "__main__":
    main()

import os
import random
import pygame

# Initialize Pygame
pygame.init()

# Game Variables Settings
gameWidth = 840
gameHeight = 640
picSize = 128  # Width and height of each card
gameColumns = 5
gameRows = 2  # Total of 10 cards (5 pairs)
padding = 10  # Space between cards

# Calculate margins to center the board
leftMargin = (gameWidth - (gameColumns * (picSize + padding) - padding)) // 2
topMargin = (gameHeight - (gameRows * (picSize + padding) - padding)) // 2

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Variables to store player's selections
selection1 = None
selection2 = None

# ==== Set up the display ====
screen = pygame.display.set_mode((gameWidth, gameHeight))
pygame.display.set_caption("Memory Game")

# ==== Load background image ====
backgroundImg = pygame.image.load("images/background/game2_bg.jpg")
backgroundImg = pygame.transform.scale(backgroundImg, (gameWidth, gameHeight))
backgroundImgRect = backgroundImg.get_rect()

# ==== Load card images ====
memoryPictures = []
# List all image filenames (without extension) in 'images/card/'
all_cards = [item.split(".")[0] for item in os.listdir("images/card/")
             if item.endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif'))]

# Randomly pick 5 unique images for 5 pairs
memoryPictures = random.sample(all_cards, 5)
memoryPictures *= 2  # Duplicate for matching pairs
random.shuffle(memoryPictures)

# ==== Load images into pygame Surfaces ====
memPics = []         # Stores loaded images
memPicsRect = []     # Stores rectangles (position and size) for each image
hiddenImg = []       # Boolean: True if card is revealed

# Load each image
for item in memoryPictures:
    img_path = os.path.join("images/card", item + ".jpg")
    if not os.path.exists(img_path):
        img_path = os.path.join("images/card", item + ".png")

    pic = pygame.image.load(img_path)
    pic = pygame.transform.scale(pic, (picSize, picSize))
    memPics.append(pic)

    picRect = pic.get_rect()
    memPicsRect.append(picRect)

# ==== Set card positions and initial states ====
for i in range(len(memPicsRect)):
    memPicsRect[i][0] = leftMargin + ((picSize + padding) * (i % gameColumns))
    memPicsRect[i][1] = topMargin + ((picSize + padding) * (i // gameColumns))
    hiddenImg.append(False)

# ==== Animations ====
def flip_animation(screen, card_rect, hidden, image, bg_color=WHITE):
    x, y = card_rect.topleft
    for scale in range(picSize, 0, -16):
        pygame.draw.rect(screen, bg_color, (x, y, picSize, picSize))
        if hidden:
            pygame.draw.rect(screen, WHITE, (x + (picSize - scale)//2, y, scale, picSize))
        else:
            scaled_img = pygame.transform.scale(image, (scale, picSize))
            screen.blit(scaled_img, (x + (picSize - scale)//2, y))
        pygame.display.update()
        pygame.time.delay(15)

    for scale in range(0, picSize + 1, 16):
        pygame.draw.rect(screen, bg_color, (x, y, picSize, picSize))
        if hidden:
            scaled_img = pygame.transform.scale(image, (scale, picSize))
            screen.blit(scaled_img, (x + (picSize - scale)//2, y))
        else:
            pygame.draw.rect(screen, WHITE, (x + (picSize - scale)//2, y, scale, picSize))
        pygame.display.update()
        pygame.time.delay(15)

def shake_card(screen, image, rect, bg_color=WHITE, intensity=5, shakes=6):
    x, y = rect.topleft
    for i in range(shakes):
        offset = intensity if i % 2 == 0 else -intensity
        pygame.draw.rect(screen, bg_color, rect)
        screen.blit(image, (x + offset, y))
        pygame.display.update()
        pygame.time.delay(50)
    screen.blit(image, (x, y))
    pygame.display.update()

def highlight_match(screen, rect1, rect2, color=(0, 255, 0), thickness=5):
    pygame.draw.rect(screen, color, rect1, thickness)
    pygame.draw.rect(screen, color, rect2, thickness)
    pygame.display.update()
    pygame.time.delay(500)

# ==== Game Loop ====
gameLoop = True
while gameLoop:
    screen.blit(backgroundImg, backgroundImgRect)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            gameLoop = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for idx, rect in enumerate(memPicsRect):
                if rect.collidepoint(event.pos) and not hiddenImg[idx]:
                    if selection1 is None:
                        selection1 = idx
                        flip_animation(screen, memPicsRect[selection1], True, memPics[selection1])
                        hiddenImg[selection1] = True
                    elif selection2 is None and idx != selection1:
                        selection2 = idx
                        flip_animation(screen, memPicsRect[selection2], True, memPics[selection2])
                        hiddenImg[selection2] = True

    # Draw cards
    for i in range(len(memoryPictures)):
        if hiddenImg[i]:
            screen.blit(memPics[i], memPicsRect[i])
        else:
            pygame.draw.rect(screen, WHITE, (memPicsRect[i][0], memPicsRect[i][1], picSize, picSize))

    # Match checking
    if selection1 is not None and selection2 is not None:
        pygame.display.update()
        pygame.time.wait(1000)

        if memoryPictures[selection1] == memoryPictures[selection2]:
            highlight_match(screen, memPicsRect[selection1], memPicsRect[selection2])
            selection1, selection2 = None, None
        else:
            shake_card(screen, memPics[selection1], memPicsRect[selection1])
            shake_card(screen, memPics[selection2], memPicsRect[selection2])
            hiddenImg[selection1] = False
            hiddenImg[selection2] = False
            flip_animation(screen, memPicsRect[selection1], False, memPics[selection1])
            flip_animation(screen, memPicsRect[selection2], False, memPics[selection2])
            selection1, selection2 = None, None

    # Win condition
    if all(hiddenImg):
        print("You win!")
        font = pygame.font.SysFont(None, 80)
        win_text = font.render("🎉 You Win! 🎉", True, (255, 215, 0))
        text_rect = win_text.get_rect(center=(gameWidth // 2, gameHeight // 2))

        screen.blit(backgroundImg, backgroundImgRect)
        for i in range(len(memoryPictures)):
            screen.blit(memPics[i], memPicsRect[i])
        screen.blit(win_text, text_rect)
        pygame.display.update()

        pygame.time.wait(3000)
        gameLoop = False

    pygame.display.update()

# Quit Pygame
pygame.quit()

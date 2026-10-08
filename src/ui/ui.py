import pygame as py 
import sys
import pygame

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
WHITE = (255, 255, 255) 
BLACK = (0, 0, 0)
INPUT_BOX_WIDTH = SCREEN_WIDTH // 8
INPUT_BOX_HEIGHT = SCREEN_HEIGHT // 12
INPUT_BOX=pygame.Rect(SCREEN_WIDTH // 2 - INPUT_BOX_WIDTH // 2, SCREEN_HEIGHT // 2 - INPUT_BOX_HEIGHT // 2, INPUT_BOX_WIDTH, INPUT_BOX_HEIGHT)

# 1. Initialize Pygame
pygame.init()

# 2. Game Constants & Window Setup


# Set up the display surface
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("My Pygame Window")
clock = pygame.time.Clock()

def draw_item(rect, color):
    pygame.draw.rect(screen, color, rect)  # Draw rectangle border


# 4. Main Game Loop
running = True
while running:
    # --- A. Event Handling (Input Checking) ---

    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type==pygame.MOUSEBUTTONDOWN:
            if INPUT_BOX.collidepoint(event.pos):
                print("Input box clicked!")
            else:
                print("Clicked outside the input box.")
        

   
    # --- C. Rendering / Drawing ---
    # Clear the screen with a background color first
    draw_item(INPUT_BOX, WHITE)


    # Update the actual window display
    pygame.display.flip()
    #pygame.display.update()
    # --- D. Frame Rate Cap ---
    clock.tick(FPS)

# 5. Clean up and exit
pygame.quit()
sys.exit()

import pygame as pg
import random
from sys import exit

# Initializing Pygame
pg.init()

# Creating Window
width, height = 600, 600
win = pg.display.set_mode((width, height))

# --- Assets ---
board_img = pg.image.load("assets/board.png").convert_alpha()
cross_img = pg.image.load("assets/cross.png").convert_alpha()
circle_img = pg.image.load("assets/circle.png").convert_alpha()
button_img = pg.image.load("assets/button.png").convert_alpha()
font = pg.font.Font("assets/arial.ttf", 24)

button_img_rect = button_img.get_rect(center=(300, 550))

# --- Global Variables ---
block_size = 120
is_player1_chance = True
someone_won = False
pos = (0, 0)
chance_count = 0
pieces = []
matrix = [['-', '-', '-'],
          ['-', '-', '-'],
          ['-', '-', '-']]
clock = pg.time.Clock()

# --- Menu Logic Variables ---
game_mode = None  # Will be 1 or 2
rect_1p = pg.Rect(200, 200, 200, 60)
rect_2p = pg.Rect(200, 300, 200, 60)

def checkClickedPosition(pos):
    if (pos[0] > 120 and pos[0] < 480) and (pos[1] > 120 and pos[1] < 480):
        # Math to find grid index based on your 120px offset
        col = (pos[0] - 120) // 120
        row = (pos[1] - 120) // 120
        return (row + 1, col + 1)
    return None

def checkCompletion(matrix):
    # Rows and Columns
    for i in range(3):
        if matrix[i][0] == matrix[i][1] == matrix[i][2] != '-':
            return ("Player 1" if matrix[i][0] == 'x' else "Player 2") + " Wins", (120, 120*(i+1)+60), (480, 120*(i+1)+60)
        if matrix[0][i] == matrix[1][i] == matrix[2][i] != '-':
            return ("Player 1" if matrix[0][i] == 'x' else "Player 2") + " Wins", (120*(i+1)+60, 120), (120*(i+1)+60, 480)
    # Diagonals
    if matrix[0][0] == matrix[1][1] == matrix[2][2] != '-':
        return ("Player 1" if matrix[0][0] == 'x' else "Player 2") + " Wins", (120, 120), (480, 480)
    if matrix[0][2] == matrix[1][1] == matrix[2][0] != '-':
        return ("Player 1" if matrix[1][1] == 'x' else "Player 2") + " Wins", (480, 120), (120, 480)
    return None, (0, 0), (0, 0)

def restart():
    global is_player1_chance, someone_won, pos, chance_count, pieces, matrix, game_mode
    is_player1_chance = True
    someone_won = False
    pos = (0, 0)
    chance_count = 0
    pieces = []
    matrix = [['-', '-', '-'],
              ['-', '-', '-'],
              ['-', '-', '-']]
    game_mode = None

# --- Main Game Loop ---
while True:
    win.fill((18, 18, 18))
    mouse_pos = pg.mouse.get_pos()

    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            exit()
        if event.type == pg.MOUSEBUTTONDOWN:
            if game_mode is None:
                if rect_1p.collidepoint(mouse_pos): game_mode = 1
                if rect_2p.collidepoint(mouse_pos): game_mode = 2
            else:
                if button_img_rect.collidepoint(mouse_pos):
                    restart()
                elif not someone_won:
                    pos = mouse_pos

    # --- MENU SCREEN ---
    if game_mode is None:
        pg.draw.rect(win, (50, 50, 50), rect_1p, border_radius=10)
        pg.draw.rect(win, (50, 50, 50), rect_2p, border_radius=10)
        win.blit(font.render("1 Player (AI)", True, (255, 255, 255)), (230, 215))
        win.blit(font.render("2 Player (Local)", True, (255, 255, 255)), (220, 315))

    # --- GAMEPLAY SCREEN ---
    else:
        win.blit(board_img, (120, 120))
        
        # Player 1 Move (Always Human)
        if is_player1_chance and pos != (0, 0):
            res = checkClickedPosition(pos)
            if res and matrix[res[0]-1][res[1]-1] == "-":
                matrix[res[0]-1][res[1]-1] = "x"
                pieces.append([cross_img, 120*res[1]+20, 120*res[0]+20])
                is_player1_chance = False
                chance_count += 1
            pos = (0, 0)

        # Player 2 Move: 2 Player Mode (Human)
        if not is_player1_chance and game_mode == 2 and not someone_won and pos != (0, 0):
            res = checkClickedPosition(pos)
            if res and matrix[res[0]-1][res[1]-1] == "-":
                matrix[res[0]-1][res[1]-1] = "o"
                pieces.append([circle_img, 120*res[1]+20, 120*res[0]+20])
                is_player1_chance = True
                chance_count += 1
            pos = (0, 0)

        # Player 2 Move: 1 Player Mode (AI Random)
        if not is_player1_chance and game_mode == 1 and not someone_won and chance_count < 9:
            pg.time.delay(300) # Small delay for AI "thinking"
            empty = [(r, c) for r in range(3) for c in range(3) if matrix[r][c] == '-']
            if empty:
                r, c = random.choice(empty)
                matrix[r][c] = "o"
                pieces.append([circle_img, 120*(c+1)+20, 120*(r+1)+20])
                is_player1_chance = True
                chance_count += 1

        # Check Win Conditions
        win_msg, start_line, end_line = checkCompletion(matrix)
        if win_msg:
            someone_won = True
            win.blit(font.render(win_msg, True, (255, 255, 255)), (240, 50))
            pg.draw.line(win, (255, 255, 255), start_line, end_line, 5)

        for p in pieces:
            win.blit(p[0], (p[1], p[2]))

        if someone_won or chance_count == 9:
            if not someone_won:
                win.blit(font.render("Draw!", True, (255, 255, 255)), (270, 50))
            win.blit(button_img, button_img_rect)

    pg.display.update()
    clock.tick(60)
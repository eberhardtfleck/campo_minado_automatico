import pyautogui
import keyboard
import os
import threading
import time

region_easy = (780, 400, 390, 390) # easy 12x12
region_medium = (670, 293, 390, 390) # medium
region_hard = (670, 293, 730, 390) # hard

ROW_EASY = 12
COL_EASY = 12

ROW_MEDIUM = 16
COL_MEDIUM = 16

ROW_HARD = 16
COL_HARD = 30

cell_1 = 0, 0, 255
cell_2 = 0, 128, 0
cell_3 = 255, 0, 0
cell_4 = 0, 0, 128
cell_5 = 128, 0, 0
cell_6 = 128, 0, 128
cell_unopened = 174, 189, 223
cell_unopened2 = 130, 189, 223
cell_opened = 192, 192, 192
flag = 0, 0, 0

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def printGrid(grid, row, col):
    for i in range(row):
        for k in range(col):
            print(f"{grid[i][k]} ", end='')
        print()

def checkPrint(ROW, COL,region_grid):
    screen = pyautogui.screenshot(region=region_grid)
    x, y = 23, 26
    for i in range(ROW):
        for j in range(COL):
            pixel = screen.getpixel((x, y))
            if (pixel == cell_1): 
                print('1')
            elif (pixel == cell_2):
                print('2')
            elif (pixel == cell_3):
                print('3')
            elif (pixel == cell_4):
                print('4')
            else:
                print('E')
            x += 32
        x = 23
        y += 32

def checkCellContent(row, col, region_grid):
    x, y = 23, 26
    screen = pyautogui.screenshot(region=region_grid)
    grid = []
    for _ in range(row):
        row_level = []
        for _ in range(col):
            pixel = screen.getpixel((x, y))
            if pixel == cell_1: 
                row_level.append('1')
            elif pixel == cell_2: 
                row_level.append('2')
            elif pixel == cell_3: 
                row_level.append('3')
            elif pixel == cell_4: 
                row_level.append('4')
            elif pixel == (cell_5): 
                row_level.append('5')
            elif pixel == cell_6:
                row_level.append('6')
            elif pixel == flag: 
                row_level.append('F')
            elif pixel == cell_opened: 
                row_level.append('0')
            elif pixel == cell_unopened: 
                row_level.append('-')
            elif pixel == cell_unopened2: 
                row_level.append('-')
            else: 
                row_level.append('E')
            x += 32
        grid.append(row_level)
        x = 23
        y += 32
    return grid

def getNeighbors(r, c, grid, ROWS, COLS):
    neighbors = []
    for nr in range(r-1, r+2):
        for nc in range(c-1, c+2):
            if nr == r and nc == c:
                continue
            if 0 <= nr < ROWS and 0 <= nc < COLS:
                neighbors.append((nr, nc, grid[nr][nc]))
    return neighbors

def lookForBombs(grid, row, col): 
    changed = False
    for x in range(row):
        for y in range(col):
            if grid[x][y].isdigit() and grid[x][y] != '0':
                unopened_count = 0
                flags_count = 0
                neighbors = getNeighbors(x, y, grid, row, col)
                for _, _, value in neighbors:
                    if (value == '-'):
                        unopened_count += 1
                    if (value == 'F'):
                        flags_count += 1
                
                #regra 1 quantida de celulas fechadas = numero na celula
                if flags_count == 0 and unopened_count == int(grid[x][y]):
                    for nx, ny, value in neighbors:
                        if (value == '-'):
                            flagCell(nx, ny)
                            changed = True
                
                #regra 2 celulas fechadas + flags = numero da celula
                if (unopened_count + flags_count) == int(grid[x][y]):
                    for nx, ny, value in neighbors:
                        if (value == '-'):
                            flagCell(nx, ny)
                            changed = True
    return changed

def rule3_subset_inference(grid, ROWS, COLS):
    changed = False
    for r in range(ROWS):
        for c in range(COLS):

            # A must be a number > 0
            if not (grid[r][c].isdigit() and grid[r][c] != '0'):
                continue

            numA = int(grid[r][c])
            neighborsA = getNeighbors(r, c, grid, ROWS, COLS)
            unopenedA = {(nr, nc) for nr, nc, v in neighborsA if v == '-'}
            flagsA    = {(nr, nc) for nr, nc, v in neighborsA if v == 'F'}
            needA = numA - len(flagsA)

            for r2, c2, v2 in neighborsA:

                if not (v2.isdigit() and v2 != '0'):
                    continue

                numB = int(v2)
                neighborsB = getNeighbors(r2, c2, grid, ROWS, COLS)
                unopenedB = {(nr, nc) for nr, nc, v in neighborsB if v == '-'}
                flagsB    = {(nr, nc) for nr, nc, v in neighborsB if v == 'F'}
                needB = numB - len(flagsB)

                if unopenedA < unopenedB:
                    extra = unopenedB - unopenedA
                    extra_need = needB - needA

                    if len(extra) == extra_need and extra_need > 0:
                        for (x, y) in extra:
                            flagCell(x, y)
                            changed = True

                    if extra_need == 0:
                        for (x, y) in extra:
                            clickCell(x, y)
                            changed = True

                if unopenedB < unopenedA:
                    extra = unopenedA - unopenedB
                    extra_need = needA - needB

                    if len(extra) == extra_need and extra_need > 0:
                        for (x, y) in extra:
                            flagCell(x, y)
                            changed = True

                    if extra_need == 0:
                        for (x, y) in extra:
                            clickCell(x, y)
                            changed = True
    return changed

def clearCells(grid, row, col):
    changed = False
    for x in range(row):
        for y in range(col):
            if grid[x][y].isdigit() and grid[x][y] != '0':
                flag_count = 0
                neighbors = getNeighbors(x, y, grid, row, col)
                for _, _, value in neighbors:
                    if value == 'F':
                        flag_count += 1
                if flag_count == int(grid[x][y]):
                    for nx, ny, value in neighbors:
                        if value == '-':
                            clickCell(nx, ny)
                            grid = checkCellContent(row, col, REGION_USED)
                            return grid
    grid = checkCellContent(row, col, REGION_USED)
    return grid

def clickCell(x, y):
    grid_x, grid_y = gridToScreen(x, y)
    pyautogui.click(grid_x, grid_y, button="left")
    time.sleep(0.01) 

def flagCell(x, y):
    grid_x, grid_y = gridToScreen(x, y)
    if (pyautogui.pixelMatchesColor(grid_x, grid_y, cell_unopened) == True or pyautogui.pixelMatchesColor(grid_x, grid_y, cell_unopened2) == True):
        pyautogui.moveTo(grid_x, grid_y)
        pyautogui.click(button="right")
        time.sleep(0.01)

def gridToScreen(row, col):
    x = 800 + (col * 32)
    y = 420 + (row * 32)
    x -= 5  # Adjust for pixel offset
    y += 7
    return x, y
    
def winOrLose():
    if pyautogui.pixelMatchesColor(964, 315, (3, 3, 3)):
        return 1 #win
    elif pyautogui.pixelMatchesColor(1048, 329, (249, 0, 10)):
        return 0 #lose 
    return -1 #keep going

kill_switch_triggered = False

def kill_switch_listener():
    global kill_switch_triggered
    keyboard.wait('esc') 
    kill_switch_triggered = True
    print("\n[Kill Switch Activated] Stopping bot...")

def isStuck():
    return 1

x, y = 800, 450 #starting point

listener_thread = threading.Thread(target=kill_switch_listener, daemon=True)
listener_thread.start()

ROW_USED = ROW_EASY
COL_USED = COL_EASY
REGION_USED = region_easy

TOGGLE_KEY = '-'

def main_loop():
    while True:
        if kill_switch_triggered:
            break
        if (winOrLose() != -1):
            break
        if (keyboard.is_pressed('-')):
            while True:
                if kill_switch_triggered:
                    break
                if (winOrLose() != -1):
                    break   
                # executa regra 1 e 2 ate nao haver mais mudancas
                while True:
                    grid = checkCellContent(ROW_USED, COL_USED, REGION_USED)
                    time.sleep(0.01)
                    changed_1 = lookForBombs(grid, ROW_USED, COL_USED)
                    changed_2 = clearCells(grid, ROW_USED, COL_USED)
                    if (winOrLose() != -1):
                        break
                    if kill_switch_triggered:
                        break
                    if not changed_1 and not changed_2:
                        break

                # executa regra 3 se estiver preso
                grid = checkCellContent(ROW_USED, COL_USED, REGION_USED)
                changed_3 = rule3_subset_inference(grid, ROW_USED, COL_USED)
                if changed_3:
                    time.sleep(0.01)
                    continue

main_loop()
if (winOrLose() == 1):
    print("You Win!")
elif (winOrLose() == 0):
    print("You Lose!")
elif(kill_switch_triggered):
    print("Bot Stopped by User.")
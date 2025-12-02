import pyautogui
import keyboard
import os
import threading
import time

region_easy = (670, 293, 220, 220) # easy
region_medium = (670, 293, 390, 390) # medium
region_hard = (670, 293, 730, 390) # hard
# cada celula tem 24x24 pixels
ROW_EASY = 9
COL_EASY = 9

ROW_MEDIUM = 16
COL_MEDIUM = 16

ROW_HARD = 16
COL_HARD = 30

cell_1 = 124, 199, 255
cell_2 = 102, 194, 102
cell_3 = 255, 119, 136
cell_4 = 238, 136, 255
cell_5 = 221, 170, 34
cell_6 = 102, 204, 204
cell_unopened = 76, 84, 92
cell_opened = 56, 64, 72
flag = 216, 224, 232
bomb = 0, 0, 0

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def printGrid(grid, row, col):
    for i in range(row):
        for k in range(col):
            print(f"{grid[i][k]} ", end='')
        print()

def movemouse(x, y):
    for _ in range(16):
        for _ in range(16):
            pyautogui.moveTo(x, y)
            x += 24
        x = 682
        y += 24

def checkCellContent(row, col, region_grid):
    x, y = 16, 20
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
            else: 
                row_level.append('E')
            x += 24
        grid.append(row_level)
        x = 16
        y += 24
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




def clickCell(x, y):
    grid_x, grid_y = gridToScreen(x, y)
    pyautogui.click(grid_x, grid_y, button="left")
    time.sleep(0.05)

def flagCell(x, y):
    grid_x, grid_y = gridToScreen(x, y)
    if (pyautogui.pixelMatchesColor(grid_x, grid_y, cell_unopened)):
        pyautogui.click(grid_x, grid_y, button="right")
        time.sleep(0.05)

def gridToScreen(row, col):
    x = 680 + (col * 24)
    y = 315 + (row * 24)
    return x, y

def takeScreenshot(region_grid):
    screenshot = pyautogui.screenshot(region=region_grid)
    return screenshot
    
def winOrLose():
    if pyautogui.pixelMatchesColor(776, 259, (47, 48, 10)):
        return 1 #win
    if pyautogui.pixelMatchesColor(776, 265, (0, 0, 0)):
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

x, y = 685, 322 #starting point
gameStatus = -1

listener_thread = threading.Thread(target=kill_switch_listener, daemon=True)
listener_thread.start()

ROW_USED = ROW_MEDIUM
COL_USED = COL_MEDIUM
REGION_USED = region_medium

def main_loop():
    while True:
        if kill_switch_triggered:
            break
        if (keyboard.is_pressed('-')):
            while True:
                if kill_switch_triggered:
                    break   
                # gameStatus = winOrLose()
                # if (gameStatus != -1):
                #     break
                
                # executa regra 1 e 2 ate nao haver mais mudancas
                while True:
                    grid = checkCellContent(ROW_USED, COL_USED, REGION_USED)
                    time.sleep(0.1)
                    changed_1 = lookForBombs(grid, ROW_USED, COL_USED)
                    changed_2 = clearCells(grid, ROW_USED, COL_USED)
                    if not changed_1 and not changed_2:
                        break

                # executa regra 3 se estiver preso
                grid = checkCellContent(ROW_USED, COL_USED, REGION_USED)
                changed_3 = rule3_subset_inference(grid, ROW_USED, COL_USED)
                if changed_3:
                    time.sleep(0.08)
                    continue
        if (gameStatus == 1):
            print("You win!")
            break
        elif (gameStatus == 0):
            main_loop()

main_loop()
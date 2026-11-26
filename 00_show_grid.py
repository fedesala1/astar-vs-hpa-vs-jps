"""
Script 0: Visualizza griglia con cluster
Mostra solo la griglia con i confini dei cluster, start e goal
"""

import pygame
import numpy as np

# Parametri
ROWS, COLS = 40, 40
CLUSTER_SIZE = 10
CELL_SIZE = 20
START = (0, 18)
GOAL = (0, 20)

# Colori
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
DARK_GRAY = (100, 100, 100)
BLUE = (0, 0, 255)
RED = (255, 0, 0)

def main():
    print("=" * 50)
    print("VISUALIZZAZIONE GRIGLIA CON CLUSTER")
    print("=" * 50)
    
    # Crea labirinto
    print("\nCreazione labirinto...")
    maze = np.zeros((ROWS, COLS), dtype=int)
    maze[1, 1:39] = 1
    maze[19, 1:19] = 1
    maze[38, 1:39] = 1
    maze[0:38, 19] = 1
    maze[7:13, 3] = 1
    maze[START] = 0
    maze[GOAL] = 0
    
    # Celle da evidenziare in grigio
    highlighted_cells = [
        (9, 1), (10, 1),
        (9, 4), (10, 4),
        (9, 9), (10, 9)
    ]
    
    # Inizializza pygame
    pygame.init()
    width = COLS * CELL_SIZE
    height = ROWS * CELL_SIZE
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Griglia con Cluster")
    
    # Disegna
    screen.fill(WHITE)
    
    # Celle
    print("Disegno griglia...")
    for r in range(ROWS):
        for c in range(COLS):
            rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if maze[r][c] == 1:
                pygame.draw.rect(screen, BLACK, rect)
    
    # Celle evidenziate in grigio chiaro
    LIGHT_GRAY = (220, 220, 220)
    for r, c in highlighted_cells:
        rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, LIGHT_GRAY, rect)
    
    # Linee verticali
    for c in range(COLS + 1):
        x = c * CELL_SIZE
        color = DARK_GRAY if c % CLUSTER_SIZE == 0 else GRAY
        thickness = 2 if c % CLUSTER_SIZE == 0 else 1
        if c == COLS:
            x -= 1
        pygame.draw.line(screen, color, (x, 0), (x, height), thickness)
    
    # Linee orizzontali
    for r in range(ROWS + 1):
        y = r * CELL_SIZE
        color = DARK_GRAY if r % CLUSTER_SIZE == 0 else GRAY
        thickness = 2 if r % CLUSTER_SIZE == 0 else 1
        if r == ROWS:
            y -= 1
        pygame.draw.line(screen, color, (0, y), (width, y), thickness)
    
    # Start e goal
    pygame.draw.rect(screen, BLUE, 
                    (START[1] * CELL_SIZE, START[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE))
    pygame.draw.rect(screen, RED, 
                    (GOAL[1] * CELL_SIZE, GOAL[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE))
    
    # Salva e mostra
    pygame.display.flip()
    pygame.image.save(screen, '00_grid_with_clusters.png')
    
    print(f"\n✅ Griglia creata!")
    print(f"   Dimensioni: {ROWS}x{COLS}")
    print(f"   Cluster: {CLUSTER_SIZE}x{CLUSTER_SIZE}")
    print(f"   Numero cluster: {(ROWS//CLUSTER_SIZE) * (COLS//CLUSTER_SIZE)}")
    print(f"   START: {START}")
    print(f"   GOAL: {GOAL}")
    print(f"   Celle evidenziate: {len(highlighted_cells)}")
    print(f"   Immagine salvata: 00_grid_with_clusters.png")
    print("\nChiudi la finestra per terminare.")
    
    # Loop
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
    
    pygame.quit()

if __name__ == "__main__":
    main()
"""
Script 5: Jump Point Search (JPS) con visualizzazione migliorata
Colora jump points più lentamente, poi percorso ottimale istantaneo
"""

from hpa_graph import Maze
from jps_algorithm import JPS, jps_simple
from visualization import PILVisualizer
import time
import numpy as np
import cv2
from PIL import Image, ImageDraw

ROWS, COLS = 40, 40
CELL_SIZE = 17
START = (0, 18)
GOAL = (0, 20)

# Colori
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
BLUE = (0, 0, 255)      # start
RED = (255, 0, 0)       # goal
GREEN = (0, 255, 0)     # percorso ottimo
ORANGE = (255, 165, 0)  # jump points esplorati
YELLOW = (255, 255, 0)  # jump points nel percorso ottimale


def interpolate_path(path):
    """
    Riempie tutte le celle tra jump points consecutivi.
    
    JPS trova solo i jump points (punti chiave dove cambia direzione).
    Questa funzione ricostruisce il percorso completo inserendo tutte
    le celle intermedie, che sono sempre su una linea retta (cardinale
    o diagonale) tra due jump points consecutivi.
    """
    full_path = []
    
    for i in range(len(path) - 1):
        r1, c1 = path[i]
        r2, c2 = path[i + 1]
        
        # Calcola la direzione di movimento
        dr = r2 - r1
        dc = c2 - c1
        
        # Numero di passi necessari (max tra |dr| e |dc|)
        steps = max(abs(dr), abs(dc))
        
        # Aggiungi tutte le celle intermedie
        for step in range(steps):
            r = r1 + (dr * step) // steps
            c = c1 + (dc * step) // steps
            if (r, c) not in full_path:
                full_path.append((r, c))
    
    # Aggiungi l'ultimo jump point
    if path[-1] not in full_path:
        full_path.append(path[-1])
    
    return full_path


def create_frame_custom(maze, start, goal, visited=set(), jump_path=None, full_path=None):
    """
    Crea un frame con distinzione tra:
    - visited (arancione): tutti i jump points esplorati
    - jump_path (giallo): solo i jump points nel percorso ottimale
    - full_path (verde): percorso completo interpolato
    """
    width = COLS * CELL_SIZE
    height = ROWS * CELL_SIZE
    img = Image.new('RGB', (width, height), WHITE)
    draw = ImageDraw.Draw(img)
    
    # Disegna griglia e muri
    for r in range(ROWS):
        for c in range(COLS):
            x0 = c * CELL_SIZE
            y0 = r * CELL_SIZE
            x1 = x0 + CELL_SIZE
            y1 = y0 + CELL_SIZE
            
            if not maze.is_free(r, c):
                draw.rectangle([x0, y0, x1, y1], fill=BLACK)
            else:
                draw.rectangle([x0, y0, x1, y1], fill=WHITE, outline=GRAY)
    
    # 1. Jump points esplorati (arancione)
    for r, c in visited:
        x0 = c * CELL_SIZE
        y0 = r * CELL_SIZE
        x1 = x0 + CELL_SIZE
        y1 = y0 + CELL_SIZE
        draw.rectangle([x0, y0, x1, y1], fill=ORANGE)
    
    # 2. Percorso completo (verde) - se disponibile
    if full_path:
        for r, c in full_path:
            x0 = c * CELL_SIZE
            y0 = r * CELL_SIZE
            x1 = x0 + CELL_SIZE
            y1 = y0 + CELL_SIZE
            draw.rectangle([x0, y0, x1, y1], fill=GREEN)
    
    # 3. Jump points nel percorso (giallo) - sopra il verde
    elif jump_path:
        for r, c in jump_path:
            x0 = c * CELL_SIZE
            y0 = r * CELL_SIZE
            x1 = x0 + CELL_SIZE
            y1 = y0 + CELL_SIZE
            draw.rectangle([x0, y0, x1, y1], fill=YELLOW)
    
    # Start e goal sempre visibili
    x0 = start[1] * CELL_SIZE
    y0 = start[0] * CELL_SIZE
    x1 = x0 + CELL_SIZE
    y1 = y0 + CELL_SIZE
    draw.rectangle([x0, y0, x1, y1], fill=BLUE)
    
    x0 = goal[1] * CELL_SIZE
    y0 = goal[0] * CELL_SIZE
    x1 = x0 + CELL_SIZE
    y1 = y0 + CELL_SIZE
    draw.rectangle([x0, y0, x1, y1], fill=RED)
    
    return img


def main():
    print("=" * 70)
    print("JUMP POINT SEARCH (JPS) - Visualizzazione Migliorata")
    print("=" * 70)

    print("\nCreazione labirinto...")
    maze = Maze(ROWS, COLS)

    print(f"\nEsecuzione JPS da {START} a {GOAL}...")
    print("\n📊 Misurazione performance...")
    
    # Benchmark puro (senza visualizzazione)
    start_time = time.perf_counter()
    path, cells_explored, memory, path_cost = jps_simple(maze, START, GOAL, debug=False)
    jps_time = time.perf_counter() - start_time

    if not path:
        print("\n❌ Nessun percorso trovato")
        return

    print(f"\n✅ Percorso trovato!")
    print(f"Jump points esplorati: {cells_explored}")
    print(f"Jump points nel percorso ottimale: {len(path)}")
    
    # Interpola per ottenere il percorso completo
    full_path = interpolate_path(path)
    print(f"Celle totali nel percorso completo: {len(full_path)}")
    print(f"Costo percorso: {path_cost:.2f}")
    print(f"Tempo ricerca PURA: {jps_time*1000:.2f} ms")
    print(f"Memoria runtime: {memory/1024:.2f} KB")

    total_cells = ROWS * COLS
    efficiency = (1 - cells_explored / total_cells) * 100
    print(f"Efficienza esplorazione: {efficiency:.1f}%")

    # Ora creiamo il video (tempo separato)
    print("\n🎬 Creazione video passo-passo...")
    video_start = time.perf_counter()
    
    jps = JPS(maze)
    jps_gen = jps.search(START, GOAL)

    video_fps = 20
    video = cv2.VideoWriter('05_jps_pathfinding.mp4',
                            cv2.VideoWriter_fourcc(*'mp4v'),
                            video_fps,
                            (COLS*CELL_SIZE, ROWS*CELL_SIZE))

    current_visited = set()
    frames_per_jump = 3  # Rallenta l'esplorazione dei jump points

    # FASE 1: Esplorazione jump points (più lenta)
    for current, visited, found_path in jps_gen:
        new_cells = visited - current_visited
        
        for cell in new_cells:
            current_visited.add(cell)
            frame = create_frame_custom(maze, START, GOAL, visited=current_visited)
            
            # Ripeti il frame per rallentare
            for _ in range(frames_per_jump):
                video.write(cv2.cvtColor(np.array(frame), cv2.COLOR_RGB2BGR))
        
        if found_path:
            path = found_path
            break

    # FASE 2: Colora jump points del percorso ottimale in giallo (uno alla volta)
    print("   → Colorazione jump points del percorso...")
    jump_path_progressive = []
    for jp in path:
        jump_path_progressive.append(jp)
        frame = create_frame_custom(maze, START, GOAL, 
                                   visited=current_visited,
                                   jump_path=jump_path_progressive)
        
        # Ripeti per rallentare
        for _ in range(frames_per_jump):
            video.write(cv2.cvtColor(np.array(frame), cv2.COLOR_RGB2BGR))

    # Pausa sui jump points gialli
    for _ in range(video_fps // 2):
        video.write(cv2.cvtColor(np.array(frame), cv2.COLOR_RGB2BGR))

    # FASE 3: Interpola e mostra percorso completo ISTANTANEAMENTE in verde
    print("   → Interpolazione e visualizzazione percorso completo...")
    full_path = interpolate_path(path)
    
    print(f"\n📐 Interpolazione completata:")
    print(f"   Jump points: {len(path)}")
    print(f"   Celle totali percorso: {len(full_path)}")
    
    # Mostra il percorso completo verde SUBITO (senza animazione)
    final_frame = create_frame_custom(maze, START, GOAL,
                                     visited=current_visited,
                                     full_path=full_path)
    
    # Tieni il frame finale per 1.5 secondi
    for _ in range(int(video_fps * 1.5)):
        video.write(cv2.cvtColor(np.array(final_frame), cv2.COLOR_RGB2BGR))

    video.release()
    video_time = time.perf_counter() - video_start

    # Salva immagine finale
    final_frame.save('05_jps_final.png')

    print(f"\n✅ Video creato in {video_time:.2f} secondi!")
    print(f"   File: 05_jps_pathfinding.mp4")
    print(f"   Immagine finale: 05_jps_final.png")
    
    print("\n" + "=" * 70)
    print("SPIEGAZIONE INTERPOLAZIONE:")
    print("=" * 70)
    print(f"""
JPS trova solo i {len(path)} jump points (punti chiave del percorso).
Tra ogni coppia di jump points consecutivi, il percorso è sempre una
linea retta (cardinale o diagonale). La funzione interpolate_path()
riempie tutte le {len(full_path)} celle intermedie calcolando:

  - direzione: (dr, dc) = destinazione - origine
  - passi: max(|dr|, |dc|)
  - per ogni passo: (r, c) = origine + (direzione × passo / passi_totali)

Questo sfrutta il fatto che JPS garantisce percorsi rettilinei tra
jump points, evitando di memorizzare ogni singola cella durante la ricerca.
    """)


if __name__ == "__main__":
    main()
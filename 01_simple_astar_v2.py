"""
Script 1: A* semplice su griglia con metriche
Mostra l'esplorazione passo-passo di A* standard senza HPA*
e traccia le metriche di performance
"""

from hpa_graph import Maze
from pathfinding import astar_refinement, astar_simple, calculate_path_cost
from visualization import PILVisualizer
from metrics import Metrics

# Parametri
ROWS, COLS = 40, 40
CELL_SIZE = 20
START = (0, 18)
GOAL = (0, 20)

def main():
    print("=" * 50)
    print("A* SEMPLICE - Ricerca celle-per-celle")
    print("=" * 50)
    
    metrics = Metrics()
    
    # Crea labirinto
    maze = Maze(ROWS, COLS)
    
    print(f"\n🔍 Calcolo percorso da {START} a {GOAL}...")
    
    # Esegui A* per metriche (senza video)
    print("Misurazione performance...")
    metrics.start_timer()
    path, cells_explored, memory_peak = astar_simple(maze, START, GOAL)  # CORRETTO: 3 valori
    metrics.astar_time = metrics.stop_timer()
    
    if path:
        metrics.astar_cells_explored = cells_explored
        metrics.astar_path_length = len(path)
        metrics.astar_path_cost = calculate_path_cost(path)  # NUOVO: calcola costo
        metrics.astar_memory = memory_peak
        
        print(f"\n✅ Percorso trovato!")
        print(f"\n📊 Metriche A*:")
        print(f"   Celle esplorate: {metrics.astar_cells_explored}")
        print(f"   Lunghezza percorso: {metrics.astar_path_length} celle")
        print(f"   Costo percorso: {metrics.astar_path_cost:.2f}")
        print(f"   Tempo di ricerca: {metrics.astar_time*1000:.2f} ms")
        print(f"   Memoria picco: {metrics.astar_memory/1024:.2f} KB")
        
        # Efficienza
        total_cells = ROWS * COLS
        efficiency = (1 - metrics.astar_cells_explored / total_cells) * 100
        print(f"\n📈 Efficienza esplorazione:")
        print(f"   Celle totali labirinto: {total_cells}")
        print(f"   Celle esplorate: {metrics.astar_cells_explored} ({metrics.astar_cells_explored/total_cells*100:.1f}%)")
        print(f"   Celle risparmiate: {efficiency:.1f}%")
        
        # Inizializza visualizzatore per video
        print("\n🎬 Creazione video...")
        visualizer = PILVisualizer(ROWS, COLS, CELL_SIZE)
        
        # Esegui A* di nuovo per creare video
        astar_gen = astar_refinement(maze, START, GOAL)
        video_path = visualizer.create_video(
            maze, START, GOAL, astar_gen,
            output_file='01_astar_simple.mp4',
            fps=150,
            final_frame_duration=1.0
        )
        
        print(f"   Video salvato: 01_astar_simple.mp4")
        print(f"   Immagine finale: 01_astar_final.png")
        
        print("\n💡 Nota: Esegui '04_benchmark_comparison.py' per confrontare con HPA*")
    else:
        print("\n❌ Nessun percorso trovato")


if __name__ == "__main__":
    main()
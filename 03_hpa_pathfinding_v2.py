"""
Script 3: HPA* pathfinding con refinement e metriche
Mostra il percorso astratto HPA* e il suo refinement passo-passo,
tracciando anche le metriche di performance
"""

from hpa_graph import Maze, create_clusters, HPAGraph
from pathfinding import astar_abstract, refine_abstract_path, calculate_path_cost
from visualization import VideoCreator
from metrics import Metrics
import pygame

# Parametri
ROWS, COLS = 40, 40
CLUSTER_SIZE = 10
CELL_SIZE = 17
START = (0, 18)
GOAL = (0, 20)

def main():
    print("=" * 50)
    print("HPA* PATHFINDING CON REFINEMENT")
    print("=" * 50)
    
    metrics = Metrics()
    
    # Inizializza pygame per il video
    pygame.init()
    
    # ========================================
    # PRE-PROCESSING
    # ========================================
    print("\n📦 PRE-PROCESSING")
    print("-" * 50)
    
    print("Creazione labirinto...")
    maze = Maze(ROWS, COLS)
    
    metrics.start_timer()
    
    print(f"Creazione cluster {CLUSTER_SIZE}x{CLUSTER_SIZE}...")
    clusters = create_clusters(ROWS, COLS, CLUSTER_SIZE, maze)
    
    print("Costruzione grafo HPA*...")
    graph = HPAGraph(maze, clusters)
    graph.build()
    
    metrics.hpa_preprocessing_time = metrics.stop_timer()
    
    print(f"✅ Preprocessing completato in {metrics.hpa_preprocessing_time*1000:.2f} ms")
    
    # ========================================
    # RICERCA ONLINE
    # ========================================
    print("\n🔍 RICERCA ONLINE")
    print("-" * 50)
    
    # Trova cluster di start e goal
    print(f"Identificazione cluster per START {START} e GOAL {GOAL}...")
    start_cluster = None
    goal_cluster = None
    
    for cluster in clusters:
        if cluster.contains(START):
            start_cluster = cluster
        if cluster.contains(GOAL):
            goal_cluster = cluster
    
    print(f"   START nel cluster ({start_cluster.r0},{start_cluster.c0})")
    print(f"   GOAL nel cluster ({goal_cluster.r0},{goal_cluster.c0})")
    
    metrics.start_timer()
    
    # Aggiungi start e goal come nodi temporanei
    print("\nAggiunta nodi temporanei al grafo...")
    start_node = graph.add_temporary_node(START, start_cluster)
    goal_node = graph.add_temporary_node(GOAL, goal_cluster)
    
    # Cerca percorso astratto
    print("Ricerca percorso astratto HPA*...")
    # CORRETTO: astar_abstract ritorna 4 valori (path, cost, nodes_explored, memory_peak)
    abstract_path, abstract_cost, abstract_explored, abstract_memory = astar_abstract(graph, start_node, goal_node)
    
    if not abstract_path:
        print("\n❌ Nessun percorso trovato!")
        return
    
    metrics.hpa_abstract_nodes_explored = abstract_explored
    
    print(f"   ✅ Percorso astratto trovato!")
    print(f"   Nodi esplorati: {metrics.hpa_abstract_nodes_explored}")
    print(f"   Numero waypoint: {len(abstract_path)}")
    print(f"   Costo stimato: {abstract_cost:.2f}")
    
    print("\n   Waypoint del percorso astratto:")
    for i, (cell, cluster) in enumerate(abstract_path):
        print(f"      {i+1}. Cella {cell} in cluster ({cluster.r0},{cluster.c0})")
    
    # ========================================
    # REFINEMENT CON VIDEO
    # ========================================
    print("\n" + "=" * 50)
    print("REFINEMENT E CREAZIONE VIDEO")
    print("=" * 50)
    
    width = COLS * CELL_SIZE
    height = ROWS * CELL_SIZE
    video_creator = VideoCreator(width, height, fps=60)
    video_creator.start('03_hpa_pathfinding.mp4')
    
    print("\nRefinement del percorso...")
    print("Creazione video frame-by-frame...")
    
    all_explored = set()
    final_path = None
    frame_count = 0
    
    for explored, path in refine_abstract_path(maze, abstract_path):
        all_explored = explored
        video_creator.add_frame(maze, clusters, START, GOAL, all_explored, path)
        frame_count += 1
        
        if path:
            final_path = path
    
    metrics.hpa_time = metrics.stop_timer()
    
    metrics.hpa_refinement_cells_explored = len(all_explored)
    metrics.hpa_path_length = len(final_path) if final_path else 0
    metrics.hpa_path_cost = calculate_path_cost(final_path) if final_path else 0.0
    
    # Aggiungi frame finali
    print("Aggiunta frame finali...")
    for _ in range(60):  # 1 secondo a 60fps
        video_creator.add_frame(maze, clusters, START, GOAL, all_explored, final_path)
        frame_count += 1
    
    video_creator.finish()
    
    # Salva immagine finale
    print("Salvataggio immagine finale...")
    video_creator.save_final_image(
        '03_hpa_pathfinding_final.png',
        maze, clusters, START, GOAL, all_explored, final_path
    )
    
    pygame.quit()
    
    # ========================================
    # RISULTATI
    # ========================================
    print("\n" + "=" * 50)
    print("RISULTATI")
    print("=" * 50)
    print(f"\n✅ Percorso completo trovato!")
    print(f"\n📊 Metriche HPA*:")
    print(f"   Nodi astratti esplorati: {metrics.hpa_abstract_nodes_explored}")
    print(f"   Celle refinement esplorate: {metrics.hpa_refinement_cells_explored}")
    print(f"   TOTALE esplorati: {metrics.hpa_abstract_nodes_explored + metrics.hpa_refinement_cells_explored}")
    print(f"   Lunghezza percorso finale: {metrics.hpa_path_length} celle")
    print(f"   Costo percorso finale: {metrics.hpa_path_cost:.2f}")
    print(f"   ")
    print(f"⏱️  Tempi:")
    print(f"   Preprocessing: {metrics.hpa_preprocessing_time*1000:.2f} ms")
    print(f"   Search + Refinement: {metrics.hpa_time*1000:.2f} ms")
    print(f"   TOTALE: {(metrics.hpa_preprocessing_time + metrics.hpa_time)*1000:.2f} ms")
    
    # Confronto efficienza
    total_cells = ROWS * COLS
    total_explored = metrics.hpa_abstract_nodes_explored + metrics.hpa_refinement_cells_explored
    efficiency = (1 - total_explored / total_cells) * 100
    
    print(f"\n📈 Efficienza esplorazione:")
    print(f"   Celle totali labirinto: {total_cells}")
    print(f"   Celle/nodi esplorati: {total_explored} ({total_explored/total_cells*100:.1f}%)")
    print(f"   Celle risparmiate: {efficiency:.1f}%")
    
    print(f"\n🎬 Output:")
    print(f"   Frame totali: {frame_count}")
    print(f"   Video salvato: 03_hpa_pathfinding.mp4")
    print(f"   Immagine finale: 03_hpa_pathfinding_final.png")
    
    print("\n💡 Nota: Esegui '04_benchmark_comparison.py' per confrontare con A* standard")


if __name__ == "__main__":
    main()
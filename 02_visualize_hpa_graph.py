"""
Script 2: Visualizza il grafo HPA*
Mostra la struttura del grafo gerarchico con cluster, nodi e archi
"""

from hpa_graph import Maze, create_clusters, HPAGraph
from visualization import PyGameVisualizer

# Parametri
ROWS, COLS = 40, 40
CLUSTER_SIZE = 10
CELL_SIZE = 17

def main():
    print("=" * 50)
    print("VISUALIZZAZIONE GRAFO HPA*")
    print("=" * 50)
    
    # Crea labirinto
    print("\nCreazione labirinto...")
    maze = Maze(ROWS, COLS)
    
    # Crea cluster
    print(f"Creazione cluster {CLUSTER_SIZE}x{CLUSTER_SIZE}...")
    clusters = create_clusters(ROWS, COLS, CLUSTER_SIZE, maze)
    print(f"   Numero cluster: {len(clusters)}")
    
    # Costruisci grafo
    print("\nCostruzione grafo HPA*...")
    graph = HPAGraph(maze, clusters)
    graph.build()
    print(f"   Numero nodi: {len(graph.edges)}")
    
    # Conta archi
    total_edges = sum(len(neighbors) for neighbors in graph.edges.values()) // 2
    print(f"   Numero archi: {total_edges}")
    
    # Stampa info dettagliate
    print("\n" + "=" * 50)
    print("DETTAGLI NODI E CONNESSIONI")
    print("=" * 50)
    
    for i, cluster in enumerate(clusters):
        if cluster.transition_nodes:
            print(f"\nCluster {i} (posizione {cluster.r0},{cluster.c0}):")
            print(f"   Nodi di transizione: {cluster.transition_nodes}")
    
    print("\n" + "=" * 50)
    print("CONNESSIONI DEL GRAFO")
    print("=" * 50)
    
    for node, neighbors in list(graph.edges.items())[:10]:  # Mostra solo primi 10
        cell, cluster = node
        print(f"\nNodo {cell} [Cluster ({cluster.r0},{cluster.c0})]:")
        for neigh, cost in neighbors:
            n_cell, n_cluster = neigh
            print(f"   → {n_cell} [Cluster ({n_cluster.r0},{n_cluster.c0})] | costo: {cost:.2f}")
    
    if len(graph.edges) > 10:
        print(f"\n... (altri {len(graph.edges) - 10} nodi omessi)")
    
    # Visualizza
    print("\n" + "=" * 50)
    print("VISUALIZZAZIONE")
    print("=" * 50)
    print("\nApertura finestra di visualizzazione...")
    print("Chiudi la finestra per terminare.")
    
    visualizer = PyGameVisualizer(ROWS, COLS, CELL_SIZE)
    visualizer.draw_maze(
        maze, 
        clusters=clusters, 
        show_graph=True, 
        graph=graph
    )
    
    visualizer.save_image('02_hpa_graph.png')
    print(f"\n✅ Immagine salvata: 02_hpa_graph.png")
    
    visualizer.wait_for_close()

if __name__ == "__main__":
    main()
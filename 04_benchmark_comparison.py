"""
Script 4: Benchmark e confronto A* vs HPA*
Misura tutte le metriche e crea la tabella di confronto
"""

from hpa_graph import Maze, create_clusters, HPAGraph
from pathfinding import astar_simple, astar_abstract, refine_abstract_path_simple, calculate_path_cost
from metrics import Metrics
import sys

# Parametri
ROWS, COLS = 40, 40
CLUSTER_SIZE = 10
START = (0, 18)
GOAL = (0, 20)

def get_object_size(obj, seen=None):
    """Calcola ricorsivamente la dimensione di un oggetto"""
    size = sys.getsizeof(obj)
    if seen is None:
        seen = set()
    
    obj_id = id(obj)
    if obj_id in seen:
        return 0
    
    seen.add(obj_id)
    
    if isinstance(obj, dict):
        size += sum([get_object_size(v, seen) for v in obj.values()])
        size += sum([get_object_size(k, seen) for k in obj.keys()])
    elif hasattr(obj, '__dict__'):
        size += get_object_size(obj.__dict__, seen)
    elif hasattr(obj, '__iter__') and not isinstance(obj, (str, bytes, bytearray)):
        size += sum([get_object_size(i, seen) for i in obj])
    
    return size


def main():
    print("=" * 80)
    print("BENCHMARK: A* vs HPA*")
    print("=" * 80)
    
    metrics = Metrics()
    
    # ========================================
    # BENCHMARK A*
    # ========================================
    print("\n🔵 BENCHMARK A* STANDARD")
    print("-" * 80)
    
    maze = Maze(ROWS, COLS)
    
    print(f"Esecuzione A* da {START} a {GOAL}...")
    metrics.start_timer()
    astar_path, astar_explored, astar_memory = astar_simple(maze, START, GOAL)
    metrics.astar_time = metrics.stop_timer()
    
    if astar_path:
        metrics.astar_cells_explored = astar_explored
        metrics.astar_path_length = len(astar_path)
        metrics.astar_path_cost = calculate_path_cost(astar_path)
        metrics.astar_memory_runtime = astar_memory  # Memoria picco durante ricerca
        
        print(f"✅ Percorso trovato!")
        print(f"   Celle esplorate: {metrics.astar_cells_explored}")
        print(f"   Lunghezza percorso: {metrics.astar_path_length} celle")
        print(f"   Costo percorso: {metrics.astar_path_cost:.2f}")
        print(f"   Tempo: {metrics.astar_time*1000:.2f} ms")
        print(f"   Memoria runtime: {metrics.astar_memory_runtime/1024:.2f} KB")
    else:
        print("❌ Nessun percorso trovato!")
        return
    
    # ========================================
    # BENCHMARK HPA*
    # ========================================
    print("\n🟢 BENCHMARK HPA*")
    print("-" * 80)
    
    # PRE-PROCESSING
    print("\n1. Pre-processing...")
    maze_hpa = Maze(ROWS, COLS)
    
    metrics.start_timer()
    
    print(f"   Creazione cluster {CLUSTER_SIZE}x{CLUSTER_SIZE}...")
    clusters = create_clusters(ROWS, COLS, CLUSTER_SIZE, maze_hpa)
    
    print("   Costruzione grafo HPA*...")
    graph = HPAGraph(maze_hpa, clusters)
    graph.build()
    
    metrics.hpa_preprocessing_time = metrics.stop_timer()
    
    # Memoria preprocessing: grafo + clusters
    metrics.hpa_preprocessing_memory = get_object_size(graph) + get_object_size(clusters)
    
    print(f"   ✅ Preprocessing completato")
    print(f"   Tempo: {metrics.hpa_preprocessing_time*1000:.2f} ms")
    print(f"   Memoria: {metrics.hpa_preprocessing_memory/1024:.2f} KB")
    print(f"   Nodi nel grafo: {len(graph.edges)}")
    total_edges = sum(len(neighbors) for neighbors in graph.edges.values()) // 2
    print(f"   Archi nel grafo: {total_edges}")
    
    # RICERCA ONLINE
    print("\n2. Ricerca online...")
    
    # Trova cluster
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
    
    # Aggiungi nodi temporanei
    print("   Aggiunta nodi temporanei...")
    start_node = graph.add_temporary_node(START, start_cluster)
    goal_node = graph.add_temporary_node(GOAL, goal_cluster)
    
    # Ricerca astratta
    print("   Ricerca percorso astratto...")
    abstract_path, abstract_cost, abstract_explored, abstract_memory = astar_abstract(graph, start_node, goal_node)
    
    if not abstract_path:
        print("\n❌ Nessun percorso astratto trovato!")
        return
    
    metrics.hpa_abstract_nodes_explored = abstract_explored
    
    print(f"   ✅ Percorso astratto trovato!")
    print(f"   Nodi esplorati: {metrics.hpa_abstract_nodes_explored}")
    print(f"   Waypoint: {len(abstract_path)}")
    print(f"   Costo stimato: {abstract_cost:.2f}")
    print(f"   Memoria abstract search: {abstract_memory/1024:.2f} KB")
    
    # Refinement
    print("\n3. Refinement...")
    hpa_path, refinement_explored, refinement_memory = refine_abstract_path_simple(maze_hpa, abstract_path)
    
    metrics.hpa_time = metrics.stop_timer()
    
    # Memoria runtime = max tra abstract search e refinement
    metrics.hpa_memory_runtime = max(abstract_memory, refinement_memory)
    
    metrics.hpa_refinement_cells_explored = refinement_explored
    metrics.hpa_path_length = len(hpa_path)
    metrics.hpa_path_cost = calculate_path_cost(hpa_path)  # NUOVO
    
    print(f"   ✅ Refinement completato!")
    print(f"   Celle esplorate: {metrics.hpa_refinement_cells_explored}")
    print(f"   Lunghezza percorso finale: {metrics.hpa_path_length} celle")
    print(f"   Costo percorso finale: {metrics.hpa_path_cost:.2f}")
    print(f"   Memoria refinement: {refinement_memory/1024:.2f} KB")
    print(f"   Memoria runtime totale: {metrics.hpa_memory_runtime/1024:.2f} KB")
    print(f"   Tempo totale (search + refinement): {metrics.hpa_time*1000:.2f} ms")
    
    # ========================================
    # RISULTATI
    # ========================================
    print("\n" + "=" * 80)
    print("RISULTATI FINALI")
    print("=" * 80)
    
    # Mostra la tabella di confronto
    print("\n" + metrics.get_comparison_table())
    
    # Salva su file
    metrics.save_to_file("04_benchmark_results.txt")
    
    print("\n" + "=" * 80)
    print("ANALISI")
    print("=" * 80)
    
    # Analisi dettagliata
    total_hpa_explored = metrics.hpa_abstract_nodes_explored + metrics.hpa_refinement_cells_explored
    reduction = (1 - total_hpa_explored / metrics.astar_cells_explored) * 100
    
    print(f"\n📊 Riduzione esplorazione: {reduction:.1f}%")
    if reduction > 0:
        print(f"   HPA* ha esplorato {metrics.astar_cells_explored - total_hpa_explored} celle in meno!")
    
    quality_diff = metrics.calculate_path_quality_difference()
    print(f"\n📏 Qualità percorso:")
    print(f"   A*:   lunghezza={metrics.astar_path_length}, costo={metrics.astar_path_cost:.2f}")
    print(f"   HPA*: lunghezza={metrics.hpa_path_length}, costo={metrics.hpa_path_cost:.2f}")
    if abs(quality_diff) < 0.1:
        print(f"   ✅ I percorsi hanno costo quasi identico!")
    elif quality_diff > 0:
        print(f"   ⚠️  HPA* ha un percorso {quality_diff:.2f}% più costoso")
        print(f"      (differenza: +{metrics.hpa_path_cost - metrics.astar_path_cost:.2f})")
    else:
        print(f"   ✅ HPA* ha trovato un percorso {abs(quality_diff):.2f}% meno costoso!")
        print(f"      (differenza: {metrics.hpa_path_cost - metrics.astar_path_cost:.2f})")
    
    speedup = metrics.astar_time / metrics.hpa_time if metrics.hpa_time > 0 else 0
    print(f"\n⚡ Velocità (ricerca online):")
    if speedup > 1:
        print(f"   ✅ HPA* è {speedup:.2f}x più veloce di A*!")
    elif speedup < 1:
        print(f"   ⚠️  A* è {1/speedup:.2f}x più veloce di HPA*")
    else:
        print(f"   Velocità simile")
    
    # Considera anche il preprocessing
    total_hpa_time = metrics.hpa_preprocessing_time + metrics.hpa_time
    if total_hpa_time < metrics.astar_time:
        overall_speedup = metrics.astar_time / total_hpa_time
        print(f"   HPA* (con preprocessing) è comunque {overall_speedup:.2f}x più veloce!")
    else:
        print(f"   ⚠️  Con preprocessing, HPA* impiega {total_hpa_time*1000:.2f}ms vs {metrics.astar_time*1000:.2f}ms di A*")
        print(f"   Il preprocessing va ammortizzato su multiple query!")
    
    print("\n✅ Benchmark completato!")


if __name__ == "__main__":
    main()
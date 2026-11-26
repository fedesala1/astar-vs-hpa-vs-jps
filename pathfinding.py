"""
Pathfinding Module
Contiene gli algoritmi A* per ricerca a livello di grafo e a livello di celle
con tracciamento delle metriche
"""

import heapq
import math


def calculate_path_cost(path):
    """
    Calcola il costo effettivo di un percorso considerando movimenti diagonali.
    
    Args:
        path: lista di celle [(r, c), ...]
    
    Returns:
        float: costo totale del percorso
    """
    if not path or len(path) < 2:
        return 0.0
    
    cost = 0.0
    for i in range(len(path) - 1):
        r1, c1 = path[i]
        r2, c2 = path[i + 1]
        
        dr = abs(r2 - r1)
        dc = abs(c2 - c1)
        
        # Movimento diagonale
        if dr == 1 and dc == 1:
            cost += math.sqrt(2)
        # Movimento cardinale
        else:
            cost += 1.0
    
    return cost


def astar_abstract(graph, start_node, goal_node):
    """
    A* sul grafo astratto HPA*
    
    Args:
        graph: HPAGraph con gli archi tra nodi
        start_node: (cell, cluster) nodo di partenza
        goal_node: (cell, cluster) nodo di arrivo
    
    Returns:
        (path, cost, nodes_explored, memory_peak): percorso, costo, nodi esplorati, memoria picco
    """
    import sys
    
    open_set = []
    heapq.heappush(open_set, (0, start_node))
    
    g_score = {start_node: 0}
    came_from = {}
    closed_set = set()
    memory_peak = 0
    
    def heuristic(node_a, node_b):
        (r1, c1), _ = node_a
        (r2, c2), _ = node_b
        dx = abs(r1 - r2)
        dy = abs(c1 - c2)
        return (dx + dy) + (math.sqrt(2) - 2) * min(dx, dy)
    
    while open_set:
        # Traccia memoria
        current_memory = (sys.getsizeof(open_set) + 
                         sys.getsizeof(g_score) + 
                         sys.getsizeof(came_from) + 
                         sys.getsizeof(closed_set))
        memory_peak = max(memory_peak, current_memory)
        
        _, current = heapq.heappop(open_set)
        
        if current in closed_set:
            continue
        
        closed_set.add(current)
        
        if current == goal_node:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start_node)
            path.reverse()
            return path, g_score[goal_node], len(closed_set), memory_peak
        
        for neighbor, cost in graph.edges.get(current, []):
            if neighbor in closed_set:
                continue
                
            tentative_g = g_score[current] + cost
            
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                g_score[neighbor] = tentative_g
                came_from[neighbor] = current
                f_score = tentative_g + heuristic(neighbor, goal_node)
                heapq.heappush(open_set, (f_score, neighbor))
    
    return None, math.inf, len(closed_set), memory_peak


def astar_refinement(maze, start, goal, cluster=None):
    """
    A* a livello di celle con limite opzionale di cluster.
    Genera frames passo-passo dell'esplorazione.
    
    Args:
        maze: oggetto Maze
        start: (r, c) cella di partenza
        goal: (r, c) cella di arrivo
        cluster: Cluster opzionale per limitare la ricerca
    
    Yields:
        (current, visited, path): 
            - current: cella corrente esplorata
            - visited: set di tutte le celle visitate finora
            - path: None durante l'esplorazione, lista di celle quando trovato
    """
    open_set = []
    counter = 0
    heapq.heappush(open_set, (0, -counter, start))
    counter += 1
    
    g_score = {start: 0}
    came_from = {}
    closed_set = set()
    
    def heuristic(a, b):
        dx = abs(a[0] - b[0])
        dy = abs(a[1] - b[1])
        return (dx + dy) + (math.sqrt(2) - 2) * min(dx, dy)
    
    def is_valid_neighbor(cell):
        """Verifica se una cella è valida per l'esplorazione"""
        r, c = cell
        
        # Verifica limiti griglia
        if not (0 <= r < maze.rows and 0 <= c < maze.cols):
            return False
        
        # Verifica se dentro il cluster (se specificato)
        if cluster is not None and not cluster.contains(cell):
            return False
        
        # Verifica che sia libera
        return maze.is_free(r, c)
    
    while open_set:
        _, _, current = heapq.heappop(open_set)
        
        if current in closed_set:
            continue
        
        closed_set.add(current)
        
        # Yield stato corrente (senza percorso ancora)
        yield current, closed_set.copy(), None
        
        if current == goal:
            # Ricostruisci il percorso
            path = []
            node = current
            while node in came_from:
                path.append(node)
                node = came_from[node]
            path.append(start)
            path.reverse()
            
            # Yield stato finale con percorso
            yield current, closed_set.copy(), path
            return
        
        r, c = current
        # 8 direzioni: 4 cardinali + 4 diagonali
        moves = [
            (-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1),
            (-1, -1, math.sqrt(2)), (-1, 1, math.sqrt(2)),
            (1, -1, math.sqrt(2)), (1, 1, math.sqrt(2))
        ]
        
        for dr, dc, cost in moves:
            nr, nc = r + dr, c + dc
            neighbor = (nr, nc)
            
            # Verifica validità
            if not is_valid_neighbor(neighbor):
                continue
            
            # Già visitato
            if neighbor in closed_set:
                continue
            
            
            tentative_g = g_score[current] + cost
            
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                g_score[neighbor] = tentative_g
                came_from[neighbor] = current
                f_score = tentative_g + heuristic(neighbor, goal)
                heapq.heappush(open_set, (f_score, -counter, neighbor))
                counter += 1


def astar_simple(maze, start, goal):
    """
    A* semplice senza generatori - solo per misurare performance
    
    Returns:
        (path, cells_explored, memory_peak): percorso, celle esplorate, memoria picco
    """
    import sys
    
    open_set = []
    counter = 0
    heapq.heappush(open_set, (0, -counter, start))
    counter += 1
    
    g_score = {start: 0}
    came_from = {}
    closed_set = set()
    
    # Traccia memoria picco
    memory_peak = 0
    
    def heuristic(a, b):
        dx = abs(a[0] - b[0])
        dy = abs(a[1] - b[1])
        return (dx + dy) + (math.sqrt(2) - 2) * min(dx, dy)
    
    while open_set:
        # Calcola memoria corrente
        current_memory = (sys.getsizeof(open_set) + 
                         sys.getsizeof(g_score) + 
                         sys.getsizeof(came_from) + 
                         sys.getsizeof(closed_set))
        memory_peak = max(memory_peak, current_memory)
        
        _, _, current = heapq.heappop(open_set)
        
        if current in closed_set:
            continue
        
        closed_set.add(current)
        
        if current == goal:
            # Ricostruisci il percorso
            path = []
            node = current
            while node in came_from:
                path.append(node)
                node = came_from[node]
            path.append(start)
            path.reverse()
            return path, len(closed_set), memory_peak
        
        r, c = current
        moves = [
            (-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1),
            (-1, -1, math.sqrt(2)), (-1, 1, math.sqrt(2)),
            (1, -1, math.sqrt(2)), (1, 1, math.sqrt(2))
        ]
        
        for dr, dc, cost in moves:
            nr, nc = r + dr, c + dc
            neighbor = (nr, nc)
            
            if not (0 <= nr < maze.rows and 0 <= nc < maze.cols):
                continue
            
            if not maze.is_free(nr, nc):
                continue
            
            if neighbor in closed_set:
                continue
            
            
            tentative_g = g_score[current] + cost
            
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                g_score[neighbor] = tentative_g
                came_from[neighbor] = current
                f_score = tentative_g + heuristic(neighbor, goal)
                heapq.heappush(open_set, (f_score, -counter, neighbor))
                counter += 1
    
    return None, len(closed_set), memory_peak


def refine_abstract_path(maze, abstract_path):
    """
    Raffina un percorso astratto HPA* in un percorso dettagliato cella-per-cella.
    
    Args:
        maze: oggetto Maze
        abstract_path: lista di (cell, cluster) dal percorso HPA*
    
    Yields:
        (all_visited, segment_path): 
            - all_visited: set di tutte le celle esplorate finora
            - segment_path: percorso del segmento corrente (o None)
    """
    all_visited = set()
    full_path = []
    
    for i in range(len(abstract_path) - 1):
        cell_from, cluster_from = abstract_path[i]
        cell_to, cluster_to = abstract_path[i + 1]
        
        # Determina il cluster per la ricerca
        search_cluster = cluster_from if cluster_from == cluster_to else None
        
        segment_path = None
        
        # Esegui A* per questo segmento
        for current, visited, path in astar_refinement(maze, cell_from, cell_to, search_cluster):
            all_visited.update(visited)
            
            if path:
                segment_path = path
            
            yield all_visited.copy(), segment_path
        
        # Aggiungi il segmento al percorso completo (escludi l'ultima cella)
        if segment_path:
            full_path.extend(segment_path[:-1])
    
    # Aggiungi l'ultima cella
    full_path.append(abstract_path[-1][0])
    
    # Yield finale con percorso completo
    yield all_visited, full_path


def refine_abstract_path_simple(maze, abstract_path):
    """
    Raffina percorso astratto senza generatori - solo per misurare performance
    
    Returns:
        (full_path, cells_explored, memory_peak): percorso completo, celle esplorate, memoria picco
    """
    import sys
    
    all_visited = set()
    full_path = []
    memory_peak = 0
    
    for i in range(len(abstract_path) - 1):
        cell_from, cluster_from = abstract_path[i]
        cell_to, cluster_to = abstract_path[i + 1]
        
        search_cluster = cluster_from if cluster_from == cluster_to else None
        
        segment_path = None
        segment_explored = 0
        
        for current, visited, path in astar_refinement(maze, cell_from, cell_to, search_cluster):
            all_visited.update(visited)
            segment_explored = len(visited)
            
            # Traccia memoria
            current_memory = sys.getsizeof(all_visited) + sys.getsizeof(visited)
            memory_peak = max(memory_peak, current_memory)
            
            if path:
                segment_path = path
        
        if segment_path:
            full_path.extend(segment_path[:-1])
    
    full_path.append(abstract_path[-1][0])
    
    return full_path, len(all_visited), memory_peak
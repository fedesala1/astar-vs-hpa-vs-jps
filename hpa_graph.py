"""
HPA* Graph Module
Contiene le classi per costruire il grafo gerarchico HPA*
"""

import numpy as np
import heapq
import math
from collections import defaultdict


class Maze:
    """Rappresenta un labirinto con muri e celle libere"""
    
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.grid = np.zeros((rows, cols), dtype=int)
        self.highlighted_cells = []  # Celle da evidenziare in grigio
        self._create_default_maze()
    
    def _create_default_maze(self):
        """Crea il labirinto di default"""
        self.grid[1, 1:39] = 1
        self.grid[19, 1:19] = 1
        self.grid[38, 1:39] = 1
        self.grid[0:38, 19] = 1
        self.grid[7:13, 3] = 1
        
        # Celle evidenziate in grigio (punti di transizione importanti)
        self.highlighted_cells = [
            (9, 1), (10, 1),
            (9, 4), (10, 4),
            (9, 9), (10, 9)
        ]
    
    def is_free(self, r, c):
        """Verifica se una cella è libera"""
        if not (0 <= r < self.rows and 0 <= c < self.cols):
            return False
        return self.grid[r][c] == 0


class Cluster:
    """Rappresenta un cluster (regione quadrata del labirinto)"""
    
    def __init__(self, r0, c0, size, maze):
        self.r0 = r0  # riga iniziale
        self.c0 = c0  # colonna iniziale
        self.size = size
        self.maze = maze
        self.transition_nodes = []
    
    def add_transition_node(self, cell):
        """Aggiunge un nodo di transizione al cluster"""
        if cell not in self.transition_nodes:
            self.transition_nodes.append(cell)
    
    def contains(self, cell):
        """Verifica se una cella appartiene al cluster"""
        r, c = cell
        return (self.r0 <= r < self.r0 + self.size and 
                self.c0 <= c < self.c0 + self.size)


class HPAGraph:
    """Costruisce e gestisce il grafo HPA*"""
    
    def __init__(self, maze, clusters, entry_threshold=6):
        self.maze = maze
        self.clusters = clusters
        self.entry_threshold = entry_threshold
        self.edges = defaultdict(list)
    
    @staticmethod
    def octile_distance(a, b):
        """Euristica octile (distanza con movimenti diagonali)"""
        dx = abs(a[0] - b[0])
        dy = abs(a[1] - b[1])
        return (dx + dy) + (math.sqrt(2) - 2) * min(dx, dy)
    
    def intra_cluster_distance(self, start, goal, cluster):
        """
        Calcola la distanza tra due celle all'interno di un cluster usando A*
        Limita la ricerca alle celle del cluster
        """
        open_set = []
        heapq.heappush(open_set, (0, start))
        g_score = {start: 0}
        
        while open_set:
            _, current = heapq.heappop(open_set)
            
            if current == goal:
                return g_score[current]
            
            r, c = current
            # 8 direzioni (cardinali + diagonali)
            moves = [
                (-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1),
                (-1, -1, math.sqrt(2)), (-1, 1, math.sqrt(2)),
                (1, -1, math.sqrt(2)), (1, 1, math.sqrt(2))
            ]
            
            for dr, dc, cost in moves:
                nr, nc = r + dr, c + dc
                neighbor = (nr, nc)
                
                # Verifica che il vicino sia dentro il cluster
                if not cluster.contains(neighbor):
                    continue
                
                # Verifica che sia libero
                if not self.maze.is_free(nr, nc):
                    continue
                
                
                tentative_g = g_score[current] + cost
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    f = tentative_g + self.octile_distance(neighbor, goal)
                    heapq.heappush(open_set, (f, neighbor))
        
        return math.inf
    
    def _find_transition_nodes_between(self, c1, c2):
        """Trova i nodi di transizione tra due cluster adiacenti"""
        pairs = []
        
        # Verifica se sono adiacenti verticalmente
        vertical = (abs(c1.r0 - c2.r0) == c1.size and 
                   c1.c0 < c2.c0 + c2.size and 
                   c2.c0 < c1.c0 + c1.size)
        
        # Verifica se sono adiacenti orizzontalmente
        horizontal = (abs(c1.c0 - c2.c0) == c1.size and 
                     c1.r0 < c2.r0 + c2.size and 
                     c2.r0 < c1.r0 + c1.size)
        
        # ===== CONTATTO VERTICALE =====
        if vertical:
            row = max(c1.r0, c2.r0)
            start_c = max(c1.c0, c2.c0)
            end_c = min(c1.c0 + c1.size, c2.c0 + c2.size)
            
            # Trova segmenti contigui liberi
            runs = []
            current_run = []
            
            for c in range(start_c, end_c):
                if self.maze.is_free(row, c) and self.maze.is_free(row - 1, c):
                    current_run.append(c)
                else:
                    if current_run:
                        runs.append(current_run)
                    current_run = []
            
            if current_run:
                runs.append(current_run)
            
            # Crea nodi di transizione per ogni segmento
            for run in runs:
                if len(run) >= self.entry_threshold:
                    cols = [run[0], run[-1]]
                else:
                    cols = [run[len(run) // 2]]
                
                for c in cols:
                    up_cell = (row - 1, c)
                    down_cell = (row, c)
                    
                    top_cluster = c1 if c1.r0 < c2.r0 else c2
                    bottom_cluster = c2 if top_cluster is c1 else c1
                    
                    top_cluster.add_transition_node(up_cell)
                    bottom_cluster.add_transition_node(down_cell)
                    
                    pairs.append(((up_cell, top_cluster), (down_cell, bottom_cluster)))
        
        # ===== CONTATTO ORIZZONTALE =====
        if horizontal:
            col = max(c1.c0, c2.c0)
            start_r = max(c1.r0, c2.r0)
            end_r = min(c1.r0 + c1.size, c2.r0 + c2.size)
            
            # Trova segmenti contigui liberi
            runs = []
            current_run = []
            
            for r in range(start_r, end_r):
                if self.maze.is_free(r, col) and self.maze.is_free(r, col - 1):
                    current_run.append(r)
                else:
                    if current_run:
                        runs.append(current_run)
                    current_run = []
            
            if current_run:
                runs.append(current_run)
            
            # Crea nodi di transizione per ogni segmento
            for run in runs:
                if len(run) >= self.entry_threshold:
                    rows = [run[0], run[-1]]
                else:
                    rows = [run[len(run) // 2]]
                
                for r in rows:
                    left_cell = (r, col - 1)
                    right_cell = (r, col)
                    
                    left_cluster = c1 if c1.c0 < c2.c0 else c2
                    right_cluster = c2 if left_cluster is c1 else c1
                    
                    left_cluster.add_transition_node(left_cell)
                    right_cluster.add_transition_node(right_cell)
                    
                    pairs.append(((left_cell, left_cluster), (right_cell, right_cluster)))
        
        return pairs
    
    def build(self):
        """Costruisce il grafo HPA* completo"""
        # Archi inter-cluster (tra cluster adiacenti)
        for i, c1 in enumerate(self.clusters):
            for j, c2 in enumerate(self.clusters):
                if i >= j:
                    continue
                
                transition_pairs = self._find_transition_nodes_between(c1, c2)
                for node1, node2 in transition_pairs:
                    # Costo 1 per attraversare il confine
                    self.edges[node1].append((node2, 1))
                    self.edges[node2].append((node1, 1))
        
        # Archi intra-cluster (dentro ogni cluster)
        for cluster in self.clusters:
            nodes = cluster.transition_nodes
            for i in range(len(nodes)):
                for j in range(i + 1, len(nodes)):
                    node_a, node_b = nodes[i], nodes[j]
                    
                    distance = self.intra_cluster_distance(node_a, node_b, cluster)
                    
                    if distance < math.inf:
                        node_a_key = (node_a, cluster)
                        node_b_key = (node_b, cluster)
                        
                        self.edges[node_a_key].append((node_b_key, distance))
                        self.edges[node_b_key].append((node_a_key, distance))
    
    def add_temporary_node(self, cell, cluster):
        """
        Aggiunge temporaneamente un nodo (es. start/goal) al grafo
        Collega il nodo a tutti gli altri nodi del suo cluster
        """
        cluster.add_transition_node(cell)
        node_key = (cell, cluster)
        
        for other_cell in cluster.transition_nodes:
            if other_cell != cell:
                distance = self.intra_cluster_distance(cell, other_cell, cluster)
                if distance < math.inf:
                    other_key = (other_cell, cluster)
                    self.edges[node_key].append((other_key, distance))
                    self.edges[other_key].append((node_key, distance))
        
        return node_key


def create_clusters(rows, cols, cluster_size, maze):
    """Crea una griglia di cluster"""
    clusters = []
    for r in range(0, rows, cluster_size):
        for c in range(0, cols, cluster_size):
            clusters.append(Cluster(r, c, cluster_size, maze))
    return clusters
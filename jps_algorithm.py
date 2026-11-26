"""
Jump Point Search (JPS) Implementation - VERSIONE CORRETTA CON MEMORIA
"""

import heapq
import math
from typing import Tuple, Optional, List
import sys


def get_deep_size(obj, seen=None):
    """
    Calcola ricorsivamente la dimensione di un oggetto in memoria.
    Più accurato di sys.getsizeof() perché conta anche gli elementi contenuti.
    """
    size = sys.getsizeof(obj)
    if seen is None:
        seen = set()
    
    obj_id = id(obj)
    if obj_id in seen:
        return 0
    
    seen.add(obj_id)
    
    if isinstance(obj, dict):
        size += sum([get_deep_size(v, seen) for v in obj.values()])
        size += sum([get_deep_size(k, seen) for k in obj.keys()])
    elif isinstance(obj, (list, tuple, set, frozenset)):
        size += sum([get_deep_size(i, seen) for i in obj])
    
    return size


class JPSDebugger:
    """Gestisce il logging dettagliato di JPS"""
    
    def __init__(self, filename="jps_debug_detailed.txt"):
        self.filename = filename
        self.file = None
        self.step_counter = 0
        
    def open(self):
        self.file = open(self.filename, 'w', encoding='utf-8')
        self.write("=" * 80)
        self.write("DEBUG DETTAGLIATO JPS")
        self.write("=" * 80)
        self.write()
    
    def close(self):
        if self.file:
            self.file.close()
    
    def write(self, text=""):
        if self.file:
            self.file.write(text + "\n")
            self.file.flush()
    
    def log_start(self, start, goal):
        self.write(f"\n{'='*80}")
        self.write(f"INIZIO RICERCA")
        self.write(f"{'='*80}")
        self.write(f"Start: {start}")
        self.write(f"Goal:  {goal}")
        self.write()
    
    def log_pop(self, current, f_score, g_score):
        self.step_counter += 1
        self.write(f"\n{'─'*80}")
        self.write(f"STEP {self.step_counter}: POP dalla coda")
        self.write(f"{'─'*80}")
        self.write(f"Nodo corrente: {current}")
        self.write(f"  f-score: {f_score:.3f}")
        self.write(f"  g-score: {g_score:.3f}")
        self.write(f"  h-score: {f_score - g_score:.3f}")
    
    def log_directions(self, current, parent, directions):
        self.write(f"\nDirezioni da esplorare da {current}:")
        if parent:
            pr, pc = parent
            cr, cc = current
            self.write(f"  Parent: {parent} → direzione arrivo: ({cr-pr}, {cc-pc})")
        else:
            self.write(f"  Nodo INIZIALE → esploro tutte le 8 direzioni")
        
        for i, (dr, dc) in enumerate(directions, 1):
            dir_name = self._direction_name(dr, dc)
            self.write(f"  [{i}] ({dr:2d}, {dc:2d}) = {dir_name}")
    
    def log_jump_start(self, start_pos, direction):
        dr, dc = direction
        dir_name = self._direction_name(dr, dc)
        self.write(f"\n  ┌─ JUMP da {start_pos} in direzione ({dr}, {dc}) = {dir_name}")
    
    def log_jump_step(self, pos, reason=""):
        self.write(f"  │  → {pos} {reason}")
    
    def log_jump_result(self, result, reason=""):
        if result:
            self.write(f"  └─ ✓ JUMP POINT trovato: {result} {reason}")
        else:
            self.write(f"  └─ ✗ Nessun jump point {reason}")
    
    def log_jump_blocked(self, pos, reason=""):
        self.write(f"  └─ ✗ Bloccato a {pos} {reason}")
    
    def log_forced_neighbours(self, pos, forced):
        if forced:
            self.write(f"  │  ⚠ Forced neighbours: {forced}")
    
    def log_successor_added(self, successor, g_score, h_score):
        self.write(f"\n  ➤ SUCCESSORE aggiunto: {successor}")
        self.write(f"     g={g_score:.3f}, h={h_score:.3f}, f={g_score+h_score:.3f}")
    
    def log_path_found(self, path, explored_count):
        self.write(f"\n{'='*80}")
        self.write(f"✓ PERCORSO TROVATO!")
        self.write(f"{'='*80}")
        self.write(f"Lunghezza percorso: {len(path)} celle")
        self.write(f"Nodi esplorati: {explored_count}")
        self.write(f"Jump points: {path}")
        self.write()
    
    def log_no_path(self, explored_count):
        self.write(f"\n{'='*80}")
        self.write(f"✗ NESSUN PERCORSO TROVATO")
        self.write(f"{'='*80}")
        self.write(f"Nodi esplorati: {explored_count}")
        self.write()
    
    def _direction_name(self, dr, dc):
        names = {
            (-1, 0): "NORD ↑",
            (1, 0): "SUD ↓",
            (0, -1): "OVEST ←",
            (0, 1): "EST →",
            (-1, -1): "NORD-OVEST ↖",
            (-1, 1): "NORD-EST ↗",
            (1, -1): "SUD-OVEST ↙",
            (1, 1): "SUD-EST ↘"
        }
        return names.get((dr, dc), f"({dr},{dc})")


class JPS:
    """Implementazione corretta di Jump Point Search"""
    
    def __init__(self, maze, allow_corner_cutting=True, debug=False):
        self.maze = maze
        self.rows = maze.rows
        self.cols = maze.cols
        self.allow_corner_cutting = allow_corner_cutting
        self.debug = debug
        self.debugger = JPSDebugger() if debug else None
        
        # Direzioni
        self.cardinals = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        self.diagonals = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        self.all_directions = self.cardinals + self.diagonals
    
    def is_valid(self, r, c):
        """Verifica se una cella è valida e libera"""
        return (0 <= r < self.rows and 
                0 <= c < self.cols and 
                self.maze.is_free(r, c))
    
    def can_move(self, r, c, dr, dc):
        """
        Verifica se possiamo muoverci da (r,c) nella direzione (dr,dc)
        Gestisce corner cutting secondo la policy scelta
        """
        nr, nc = r + dr, c + dc
        
        # La cella di destinazione deve essere libera
        if not self.is_valid(nr, nc):
            return False
        
        # Movimento cardinale: sempre ok se destinazione libera
        if dr == 0 or dc == 0:
            return True
        
        # Movimento diagonale: dipende da corner cutting policy
        horizontal_free = self.is_valid(r, c + dc)
        vertical_free = self.is_valid(r + dr, c)
        
        if self.allow_corner_cutting:
            # Permissivo: almeno una delle due celle cardinali libera
            return horizontal_free or vertical_free
        else:
            # Restrittivo: entrambe le celle cardinali libere
            return horizontal_free and vertical_free
    
    def get_forced_neighbours(self, r, c, dr, dc):
        """Identifica neighbour forzati"""
        forced = []
        
        # Movimento cardinale
        if dr == 0 or dc == 0:
            if dr != 0:  # Verticale
                # Controlla a sinistra
                if not self.is_valid(r, c - 1) and self.is_valid(r + dr, c - 1):
                    if self.can_move(r, c, dr, -1):
                        forced.append((r + dr, c - 1))
                # Controlla a destra
                if not self.is_valid(r, c + 1) and self.is_valid(r + dr, c + 1):
                    if self.can_move(r, c, dr, 1):
                        forced.append((r + dr, c + 1))
            else:  # Orizzontale
                # Controlla sopra
                if not self.is_valid(r - 1, c) and self.is_valid(r - 1, c + dc):
                    if self.can_move(r, c, -1, dc):
                        forced.append((r - 1, c + dc))
                # Controlla sotto
                if not self.is_valid(r + 1, c) and self.is_valid(r + 1, c + dc):
                    if self.can_move(r, c, 1, dc):
                        forced.append((r + 1, c + dc))
        
        # Movimento diagonale
        else:
            # Controlla i lati perpendicolari
            if not self.is_valid(r - dr, c) and self.is_valid(r - dr, c + dc):
                if self.can_move(r, c, -dr, dc):
                    forced.append((r - dr, c + dc))
            if not self.is_valid(r, c - dc) and self.is_valid(r + dr, c - dc):
                if self.can_move(r, c, dr, -dc):
                    forced.append((r + dr, c - dc))
        
        if self.debugger and forced:
            self.debugger.log_forced_neighbours((r, c), forced)
        
        return forced
    
    def jump(self, r, c, dr, dc, goal, depth=0):
        """Funzione di salto con debug"""
        if self.debugger and depth == 0:
            self.debugger.log_jump_start((r, c), (dr, dc))
        
        nr, nc = r + dr, c + dc
        
        # Controlla se possiamo muoverci
        if not self.can_move(r, c, dr, dc):
            if self.debugger and depth == 0:
                # Diagnostica più dettagliata
                if not (0 <= nr < self.rows and 0 <= nc < self.cols):
                    self.debugger.log_jump_result(None, "(fuori dai limiti)")
                elif not self.maze.is_free(nr, nc):
                    self.debugger.log_jump_result(None, f"(muro in {(nr, nc)})")
                elif dr != 0 and dc != 0:
                    # Movimento diagonale bloccato
                    h_free = self.is_valid(r, c + dc)
                    v_free = self.is_valid(r + dr, c)
                    if self.allow_corner_cutting:
                        self.debugger.log_jump_result(None, f"(corner cutting: entrambe le celle cardinali bloccate)")
                    else:
                        self.debugger.log_jump_result(None, f"(no corner cutting: serve H={h_free} e V={v_free})")
            return None
        
        if self.debugger and depth < 5:  # Limita output per salti lunghi
            self.debugger.log_jump_step((nr, nc))
        elif self.debugger and depth == 5:
            self.debugger.log_jump_step("...", "(salto lungo, output limitato)")
        
        # Goal raggiunto
        if (nr, nc) == goal:
            if self.debugger:
                self.debugger.log_jump_result((nr, nc), "(🎯 GOAL raggiunto)")
            return (nr, nc)
        
        # Controlla forced neighbours
        forced = self.get_forced_neighbours(nr, nc, dr, dc)
        if forced:
            if self.debugger and depth == 0:
                self.debugger.log_jump_result((nr, nc), f"(⚠ forced neighbours: {forced})")
            return (nr, nc)
        
        # Per movimenti diagonali, controlla direzioni cardinali
        if dr != 0 and dc != 0:
            # Controlla orizzontale
            h_jump = self.jump(nr, nc, 0, dc, goal, depth + 1)
            if h_jump is not None:
                if self.debugger and depth == 0:
                    self.debugger.log_jump_result((nr, nc), f"(↔ jump point su direzione orizzontale → {h_jump})")
                return (nr, nc)
            # Controlla verticale
            v_jump = self.jump(nr, nc, dr, 0, goal, depth + 1)
            if v_jump is not None:
                if self.debugger and depth == 0:
                    self.debugger.log_jump_result((nr, nc), f"(↕ jump point su direzione verticale → {v_jump})")
                return (nr, nc)
        
        # Continua a saltare
        return self.jump(nr, nc, dr, dc, goal, depth + 1)
    
    def get_pruned_directions(self, current, parent):
        """Determina direzioni da esplorare con pruning"""
        r, c = current
        pr, pc = parent
        dr, dc = r - pr, c - pc
        
        # Normalizza
        if dr != 0:
            dr = dr // abs(dr)
        if dc != 0:
            dc = dc // abs(dc)
        
        directions = []
        
        # Movimento cardinale
        if dr == 0 or dc == 0:
            directions.append((dr, dc))
            forced = self.get_forced_neighbours(r, c, dr, dc)
            for fr, fc in forced:
                fdr = 0 if fr == r else (1 if fr > r else -1)
                fdc = 0 if fc == c else (1 if fc > c else -1)
                directions.append((fdr, fdc))
        
        # Movimento diagonale
        else:
            directions.append((dr, dc))
            directions.append((dr, 0))
            directions.append((0, dc))
            forced = self.get_forced_neighbours(r, c, dr, dc)
            for fr, fc in forced:
                fdr = 0 if fr == r else (1 if fr > r else -1)
                fdc = 0 if fc == c else (1 if fc > c else -1)
                directions.append((fdr, fdc))
        
        return directions
    
    def octile_distance(self, a, b):
        """Euristica octile"""
        dx = abs(a[0] - b[0])
        dy = abs(a[1] - b[1])
        return (dx + dy) + (math.sqrt(2) - 2) * min(dx, dy)
    
    def search(self, start, goal):
        """Esegue JPS con debug dettagliato e tracking memoria corretto"""
        if self.debugger:
            self.debugger.open()
            self.debugger.log_start(start, goal)
        
        open_set = []
        counter = 0
        start_h = self.octile_distance(start, goal)
        heapq.heappush(open_set, (start_h, counter, start))
        counter += 1
        
        g_score = {start: 0}
        came_from = {}
        closed_set = set()
        memory_peak = 0
        
        while open_set:
            # CALCOLO MEMORIA CORRETTO usando get_deep_size
            current_memory = (
                get_deep_size(open_set) + 
                get_deep_size(g_score) + 
                get_deep_size(came_from) + 
                get_deep_size(closed_set)
            )
            memory_peak = max(memory_peak, current_memory)
            
            f_score, _, current = heapq.heappop(open_set)
            
            if current in closed_set:
                continue
            
            if self.debugger:
                self.debugger.log_pop(current, f_score, g_score[current])
            
            closed_set.add(current)
            
            # Yield per visualizzazione
            yield current, closed_set.copy(), None
            
            # Goal raggiunto
            if current == goal:
                path = []
                node = current
                while node in came_from:
                    path.append(node)
                    node = came_from[node]
                path.append(start)
                path.reverse()
                
                if self.debugger:
                    self.debugger.log_path_found(path, len(closed_set))
                    self.debugger.close()
                
                yield current, closed_set, path
                return path, len(closed_set), memory_peak
            
            # Trova parent e direzioni
            parent = came_from.get(current)
            
            if parent is None:
                directions = self.all_directions
            else:
                directions = self.get_pruned_directions(current, parent)
            
            if self.debugger:
                self.debugger.log_directions(current, parent, directions)
            
            # Esplora direzioni
            for dr, dc in directions:
                jump_point = self.jump(current[0], current[1], dr, dc, goal)
                
                if jump_point is None or jump_point in closed_set:
                    continue
                
                dist = self.octile_distance(current, jump_point)
                tentative_g = g_score[current] + dist
                
                if jump_point not in g_score or tentative_g < g_score[jump_point]:
                    g_score[jump_point] = tentative_g
                    came_from[jump_point] = current
                    h = self.octile_distance(jump_point, goal)
                    f = tentative_g + h
                    heapq.heappush(open_set, (f, counter, jump_point))
                    counter += 1
                    
                    if self.debugger:
                        self.debugger.log_successor_added(jump_point, tentative_g, h)
        
        # Nessun percorso
        if self.debugger:
            self.debugger.log_no_path(len(closed_set))
            self.debugger.close()
        
        yield None, closed_set, None
        return None, len(closed_set), memory_peak


def interpolate_path(path):
    """
    Riempie tutte le celle tra jump points consecutivi.
    Questa è la funzione che trasforma i jump points nel percorso completo.
    """
    if not path or len(path) < 2:
        return path
    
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


def jps_simple(maze, start, goal, allow_corner_cutting=True, debug=False):
    """
    Versione semplificata per benchmark.
    Ritorna il PERCORSO COMPLETO interpolato, non solo i jump points.
    """
    jps = JPS(maze, allow_corner_cutting=allow_corner_cutting, debug=debug)
    
    path = None
    explored_count = 0
    memory_peak = 0
    
    # Usiamo un approccio più semplice: consumiamo il generatore completamente
    try:
        gen = jps.search(start, goal)
        while True:
            result = next(gen)
            if len(result) == 3:
                _, explored_set, found_path = result
                explored_count = len(explored_set)
                if found_path:
                    path = found_path  # Questo è ancora solo jump points
    except StopIteration as e:
        # Quando il generatore finisce, restituisce il valore finale
        if e.value:
            jump_points_path, explored_count, memory_peak = e.value
            path = jump_points_path
    
    if not path:
        return None, 0, 0, float('inf')
    
    # INTERPOLAZIONE: trasforma jump points in percorso completo
    full_path = interpolate_path(path)
    
    # Calcola costo sul percorso COMPLETO
    cost = 0
    for i in range(len(full_path) - 1):
        r1, c1 = full_path[i]
        r2, c2 = full_path[i + 1]
        dr = abs(r2 - r1)
        dc = abs(c2 - c1)
        if dr != 0 and dc != 0:
            cost += math.sqrt(2)
        else:
            cost += 1
    
    # Ritorna il percorso COMPLETO, non solo i jump points
    # explored_count rimane il numero di jump points esplorati (corretto)
    return full_path, explored_count, memory_peak, cost
"""
Script 6: Benchmark A* vs JPS con output LaTeX
Confronta A* e JPS, genera tabella LaTeX formattata
"""

from hpa_graph import Maze
from pathfinding import astar_simple
from jps_algorithm import jps_simple
import time
import sys

# Parametri
ROWS, COLS = 40, 40
START = (0, 18)
GOAL = (0, 20)


class BenchmarkMetrics:
    """Metriche per confrontare A* e JPS"""
    
    def __init__(self):
        # A*
        self.astar_explored = 0
        self.astar_path_length = 0
        self.astar_path_cost = 0.0
        self.astar_time = 0.0
        self.astar_memory = 0
        
        # JPS
        self.jps_explored = 0
        self.jps_path_length = 0
        self.jps_path_cost = 0.0
        self.jps_time = 0.0
        self.jps_memory = 0
        self.jps_preprocessing_time = 0.0  # Sempre 0 per JPS
    
    def get_latex_table(self) -> str:
        """Genera tabella LaTeX formattata come richiesto"""
        
        # Calcola differenza percentuale sul costo
        if self.astar_path_cost > 0:
            cost_diff = ((self.jps_path_cost - self.astar_path_cost) / self.astar_path_cost) * 100
        else:
            cost_diff = 0.0
        
        # Calcola speedup
        speedup = self.astar_time / self.jps_time if self.jps_time > 0 else 0.0
        
        latex = []
        latex.append("\\begin{table}[h]")
        latex.append("\\centering")
        latex.append("\\begin{tabular}{lcc}")
        latex.append("\\hline")
        latex.append("\\textbf{Metrica} & \\textbf{A*} & \\textbf{JPS} \\\\")
        latex.append("\\hline")
        
        # SEZIONE 1: Nodi/Celle Esplorati
        latex.append("\\multicolumn{3}{c}{\\textit{Nodi/Celle Esplorati}} \\\\")
        latex.append(f"Nodi astratti & - & - \\\\")
        latex.append(f"Celle esplorate & {self.astar_explored} & {self.jps_explored} \\\\")
        latex.append(f"\\textbf{{Totale}} & \\textbf{{{self.astar_explored}}} & \\textbf{{{self.jps_explored}}} \\\\")
        latex.append("\\hline")
        
        # SEZIONE 2: Qualità Percorso
        latex.append("\\multicolumn{3}{c}{\\textit{Qualit\\`a Percorso}} \\\\")
        latex.append(f"Lunghezza (celle) & {self.astar_path_length} & {self.jps_path_length} \\\\")
        latex.append(f"Costo effettivo & {self.astar_path_cost:.2f} & {self.jps_path_cost:.2f} \\\\")
        latex.append(f"Differenza costo & 0\\% & {cost_diff:+.2f}\\% \\\\")
        latex.append("\\hline")
        
        # SEZIONE 3: Tempo di Esecuzione
        latex.append("\\multicolumn{3}{c}{\\textit{Tempo di Esecuzione (ms)}} \\\\")
        latex.append(f"Preprocessing & - & {self.jps_preprocessing_time:.2f} \\\\")
        latex.append(f"Ricerca online & {self.astar_time*1000:.2f} & {self.jps_time*1000:.2f} \\\\")
        latex.append(f"Speedup & 1.00x & {speedup:.2f}x \\\\")
        latex.append("\\hline")
        
        # SEZIONE 4: Memoria
        latex.append("\\multicolumn{3}{c}{\\textit{Memoria occupata (KB)}} \\\\")
        latex.append(f"Preprocessing & - & - \\\\")
        latex.append(f"Ricerca online & {self.astar_memory/1024:.2f} & {self.jps_memory/1024:.2f} \\\\")
        latex.append("\\hline")
        
        latex.append("\\end{tabular}")
        latex.append("\\caption{Confronto tra A* e JPS su labirinto 40x40}")
        latex.append("\\label{tab:astar_vs_jps}")
        latex.append("\\end{table}")
        
        return "\n".join(latex)
    
    def print_table(self):
        """Stampa tabella testuale comparativa"""
        
        if self.astar_path_cost > 0:
            cost_diff = ((self.jps_path_cost - self.astar_path_cost) / self.astar_path_cost) * 100
        else:
            cost_diff = 0.0
        
        speedup = self.astar_time / self.jps_time if self.jps_time > 0 else 0.0
        
        print("=" * 80)
        print("CONFRONTO: A* vs JPS")
        print("=" * 80)
        print()
        
        # Intestazione
        print(f"{'Metrica':<45} {'A*':>15} {'JPS':>15}")
        print("-" * 80)
        
        # SEZIONE 1: Nodi/Celle Esplorati
        print("NODI/CELLE ESPLORATI")
        print(f"{'  Nodi astratti':<45} {'-':>15} {'-':>15}")
        print(f"{'  Celle esplorate':<45} {self.astar_explored:>15} {self.jps_explored:>15}")
        print(f"{'  TOTALE':<45} {self.astar_explored:>15} {self.jps_explored:>15}")
        print()
        
        # SEZIONE 2: Qualità Percorso
        print("QUALITÀ PERCORSO")
        print(f"{'  Lunghezza (celle)':<45} {self.astar_path_length:>15} {self.jps_path_length:>15}")
        print(f"{'  Costo effettivo':<45} {self.astar_path_cost:>15.2f} {self.jps_path_cost:>15.2f}")
        print(f"{'  Differenza costo':<45} {'0.0%':>15} {f'{cost_diff:+.2f}%':>15}")
        print()
        
        # SEZIONE 3: Tempo
        print("TEMPO DI ESECUZIONE")
        print(f"{'  Preprocessing (ms)':<45} {'-':>15} {self.jps_preprocessing_time:>15.2f}")
        print(f"{'  Ricerca online (ms)':<45} {self.astar_time*1000:>15.2f} {self.jps_time*1000:>15.2f}")
        print(f"{'  Speedup':<45} {'1.00x':>15} {f'{speedup:.2f}x':>15}")
        print()
        
        # SEZIONE 4: Memoria
        print("MEMORIA OCCUPATA")
        print(f"{'  Preprocessing (KB)':<45} {'-':>15} {'-':>15}")
        print(f"{'  Ricerca online (KB)':<45} {self.astar_memory/1024:>15.2f} {self.jps_memory/1024:>15.2f}")
        
        print("=" * 80)
    
    def save_to_file(self, filename="06_benchmark_astar_jps.txt"):
        """Salva i risultati su file"""
        import io
        
        old_stdout = sys.stdout
        sys.stdout = buffer = io.StringIO()
        
        self.print_table()
        
        sys.stdout = old_stdout
        output = buffer.getvalue()
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(output)
            f.write("\n\n")
            f.write("=" * 80 + "\n")
            f.write("TABELLA LATEX\n")
            f.write("=" * 80 + "\n")
            f.write(self.get_latex_table())
        
        print(f"\n📊 Risultati salvati in: {filename}")


def main():
    print("=" * 80)
    print("BENCHMARK: A* vs JPS")
    print("=" * 80)
    
    metrics = BenchmarkMetrics()
    
    # ========================================
    # 1. A* STANDARD
    # ========================================
    print("\n🔵 BENCHMARK A*")
    print("-" * 80)
    
    maze_astar = Maze(ROWS, COLS)
    
    print(f"Esecuzione A* da {START} a {GOAL}...")
    start_time = time.perf_counter()
    astar_path, astar_explored, astar_memory = astar_simple(maze_astar, START, GOAL)
    metrics.astar_time = time.perf_counter() - start_time
    
    if not astar_path:
        print("❌ A* non ha trovato un percorso!")
        return
    
    # Calcola costo percorso A*
    import math
    cost = 0
    for i in range(len(astar_path) - 1):
        r1, c1 = astar_path[i]
        r2, c2 = astar_path[i + 1]
        dr = abs(r2 - r1)
        dc = abs(c2 - c1)
        if dr != 0 and dc != 0:
            cost += math.sqrt(2)
        else:
            cost += 1
    
    metrics.astar_explored = astar_explored
    metrics.astar_path_length = len(astar_path)
    metrics.astar_path_cost = cost
    metrics.astar_memory = astar_memory
    
    print(f"✅ Percorso trovato!")
    print(f"   Celle esplorate: {metrics.astar_explored}")
    print(f"   Lunghezza: {metrics.astar_path_length}, Costo: {metrics.astar_path_cost:.2f}")
    print(f"   Tempo: {metrics.astar_time*1000:.2f} ms")
    print(f"   Memoria: {metrics.astar_memory/1024:.2f} KB")
    
    # ========================================
    # 2. JPS
    # ========================================
    print("\n🟡 BENCHMARK JPS")
    print("-" * 80)
    
    maze_jps = Maze(ROWS, COLS)
    
    print(f"Esecuzione JPS da {START} a {GOAL}...")
    
    # IMPORTANTE: misuriamo SOLO il tempo di ricerca, NON la visualizzazione
    start_time = time.perf_counter()
    jps_path, jps_explored, jps_memory, jps_cost = jps_simple(
        maze_jps, START, GOAL, 
        allow_corner_cutting=True, 
        debug=False  # NO debug per benchmark pulito
    )
    metrics.jps_time = time.perf_counter() - start_time
    
    if not jps_path:
        print("❌ JPS non ha trovato un percorso!")
        return
    
    # IMPORTANTE: jps_memory è già calcolato correttamente in jps_simple()
    # e rappresenta il picco di memoria durante la ricerca
    metrics.jps_explored = jps_explored
    metrics.jps_path_length = len(jps_path)
    metrics.jps_path_cost = jps_cost
    metrics.jps_memory = jps_memory  # Questo è il memory_peak della ricerca
    metrics.jps_preprocessing_time = 0.0  # JPS non ha preprocessing
    
    print(f"✅ Percorso trovato!")
    print(f"   Jump points esplorati: {metrics.jps_explored}")
    print(f"   Lunghezza percorso completo: {metrics.jps_path_length} celle")
    print(f"   Costo: {metrics.jps_path_cost:.2f}")
    print(f"   Tempo: {metrics.jps_time*1000:.2f} ms")
    print(f"   Memoria: {metrics.jps_memory/1024:.2f} KB (raw: {metrics.jps_memory} bytes)")
    
    # Debug: verifica che la memoria non sia 0
    if metrics.jps_memory == 0:
        print("   ⚠️  ATTENZIONE: memoria riportata = 0, possibile errore nel calcolo!")
    
    # ========================================
    # RISULTATI FINALI
    # ========================================
    print("\n")
    metrics.print_table()
    metrics.save_to_file()
    
    # ========================================
    # ANALISI
    # ========================================
    print("\n" + "=" * 80)
    print("ANALISI COMPARATIVA")
    print("=" * 80)
    
    # Esplorazione
    saving = metrics.astar_explored - metrics.jps_explored
    saving_pct = (saving / metrics.astar_explored) * 100
    print(f"\n📊 EFFICIENZA ESPLORAZIONE:")
    print(f"   JPS esplora {saving} celle in meno ({saving_pct:.1f}% rispetto ad A*)")
    
    # Velocità
    speedup = metrics.astar_time / metrics.jps_time
    print(f"\n⚡ VELOCITÀ:")
    print(f"   JPS è {speedup:.2f}x più veloce di A*")
    print(f"   A*:  {metrics.astar_time*1000:.2f} ms")
    print(f"   JPS: {metrics.jps_time*1000:.2f} ms")
    
    # Qualità
    cost_diff_pct = ((metrics.jps_path_cost - metrics.astar_path_cost) / metrics.astar_path_cost) * 100
    print(f"\n🎯 QUALITÀ PERCORSO:")
    if abs(cost_diff_pct) < 0.01:
        print(f"   JPS trova un percorso IDENTICO ad A* (costo: {metrics.jps_path_cost:.2f})")
    else:
        print(f"   Differenza costo: {cost_diff_pct:+.2f}%")
    
    # Memoria
    mem_diff = metrics.jps_memory - metrics.astar_memory
    print(f"\n💾 MEMORIA:")
    print(f"   A*:  {metrics.astar_memory/1024:.2f} KB")
    print(f"   JPS: {metrics.jps_memory/1024:.2f} KB")
    print(f"   Differenza: {mem_diff/1024:+.2f} KB")
    
    print("\n✅ Benchmark completato!")
    print(f"\n📄 Tabella LaTeX salvata in: 06_benchmark_astar_jps.txt")


if __name__ == "__main__":
    main()
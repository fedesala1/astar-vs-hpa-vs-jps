"""
Metrics Module
Raccoglie e confronta metriche di performance per A* e HPA*
"""

import time
import sys
from typing import Optional, Dict, Any


class Metrics:
    """Raccoglie metriche di performance per gli algoritmi di pathfinding"""
    
    def __init__(self):
        # Metriche A*
        self.astar_cells_explored = 0
        self.astar_path_length = 0
        self.astar_path_cost = 0.0  # NUOVO: costo effettivo del percorso
        self.astar_time = 0.0
        self.astar_memory = 0
        
        # Metriche HPA*
        self.hpa_abstract_nodes_explored = 0
        self.hpa_refinement_cells_explored = 0
        self.hpa_path_length = 0
        self.hpa_path_cost = 0.0  # NUOVO: costo effettivo del percorso
        self.hpa_time = 0.0  # Tempo ricerca online (abstract search + refinement)
        self.hpa_preprocessing_memory = 0
        self.hpa_preprocessing_time = 0.0
        
        # Timer interno
        self._start_time = None
    
    def start_timer(self):
        """Inizia il timer"""
        self._start_time = time.perf_counter()
    
    def stop_timer(self) -> float:
        """Ferma il timer e ritorna il tempo trascorso"""
        if self._start_time is None:
            return 0.0
        elapsed = time.perf_counter() - self._start_time
        self._start_time = None
        return elapsed
    
    def get_memory_usage(self, obj) -> int:
        """Calcola la memoria occupata da un oggetto (in bytes)"""
        return sys.getsizeof(obj)
    
    def calculate_path_quality_difference(self) -> float:
        """
        Calcola quanto il percorso HPA* costa di più rispetto a A* (in %)
        Usa il COSTO effettivo, non la lunghezza
        """
        if self.astar_path_cost == 0.0:
            return 0.0
        diff = self.hpa_path_cost - self.astar_path_cost
        return (diff / self.astar_path_cost) * 100
    
    def get_comparison_table(self) -> str:
        """Genera una tabella formattata con il confronto"""
        
        quality_diff = self.calculate_path_quality_difference()
        
        # Calcola speedup (solo ricerca online)
        speedup = self.astar_time / self.hpa_time if self.hpa_time > 0 else 0
        
        table = []
        table.append("=" * 80)
        table.append("CONFRONTO A* vs HPA*")
        table.append("=" * 80)
        table.append("")
        
        # Intestazione
        table.append(f"{'Metrica':<40} {'A*':>15} {'HPA*':>15}")
        table.append("-" * 80)
        
        # SEZIONE 1: NODI/CELLE ESPLORATI
        table.append("NODI/CELLE ESPLORATI")
        table.append(f"{'  Nodi astratti (grafo gerarchico)':<40} {'-':>15} {self.hpa_abstract_nodes_explored:>15}")
        table.append(f"{'  Celle refinement (A* locale)':<40} {self.astar_cells_explored:>15} {self.hpa_refinement_cells_explored:>15}")
        total_hpa = self.hpa_abstract_nodes_explored + self.hpa_refinement_cells_explored
        table.append(f"{'  TOTALE esplorati':<40} {self.astar_cells_explored:>15} {total_hpa:>15}")
        
        table.append("")
        
        # SEZIONE 2: QUALITÀ PERCORSO
        table.append("QUALITÀ PERCORSO")
        table.append(f"{'  Lunghezza (numero celle)':<40} {self.astar_path_length:>15} {self.hpa_path_length:>15}")
        table.append(f"{'  Costo effettivo':<40} {self.astar_path_cost:>15.2f} {self.hpa_path_cost:>15.2f}")
        table.append(f"{'  Differenza costo':<40} {'0.0%':>15} {f'{quality_diff:+.2f}%':>15}")
        
        table.append("")
        
        # SEZIONE 3: TEMPO
        table.append("TEMPO DI ESECUZIONE")
        table.append(f"{'  Preprocessing (offline)':<40} {'-':>15} {self.hpa_preprocessing_time*1000:>14.2f}ms")
        table.append(f"{'  Ricerca online (search+refinement)':<40} {self.astar_time*1000:>14.2f}ms {self.hpa_time*1000:>14.2f}ms")
        total_hpa_time = self.hpa_preprocessing_time + self.hpa_time
        table.append(f"{'  TOTALE (preprocessing + online)':<40} {self.astar_time*1000:>14.2f}ms {total_hpa_time*1000:>14.2f}ms")
        table.append(f"{'  Speedup (solo ricerca online)':<40} {'1.00x':>15} {f'{speedup:.2f}x':>15}")
        
        table.append("")
        
        # SEZIONE 4: MEMORIA
        table.append("MEMORIA")
        table.append(f"{'  Preprocessing (grafo + cluster)':<40} {'-':>15} {self.hpa_preprocessing_memory/1024:>14.2f}KB")
        table.append(f"{'  Ricerca (strutture A*)':<40} {self.astar_memory/1024:>14.2f}KB {'-':>15}")
        
        table.append("")
        
        # SEZIONE 5: EFFICIENZA
        table.append("EFFICIENZA")
        astar_efficiency = (1 - self.astar_cells_explored / (40*40)) * 100
        hpa_efficiency = (1 - total_hpa / (40*40)) * 100
        reduction = total_hpa - self.astar_cells_explored
        table.append(f"{'  Esplorazione risparmiata':<40} {'baseline':>15} {f'{reduction:+} ({hpa_efficiency-astar_efficiency:+.1f}%)':>15}")
        
        table.append("=" * 80)
        
        return "\n".join(table)
    
    def get_latex_table(self) -> str:
        """Genera una tabella in formato LaTeX"""
        
        quality_diff = self.calculate_path_quality_difference()
        speedup = self.astar_time / self.hpa_time if self.hpa_time > 0 else 0
        total_hpa_explored = self.hpa_abstract_nodes_explored + self.hpa_refinement_cells_explored
        
        latex = []
        latex.append("\\begin{table}[h]")
        latex.append("\\centering")
        latex.append("\\begin{tabular}{lcc}")
        latex.append("\\hline")
        latex.append("\\textbf{Metrica} & \\textbf{A*} & \\textbf{HPA*} \\\\")
        latex.append("\\hline")
        latex.append("\\multicolumn{3}{c}{\\textit{Nodi/Celle Esplorati}} \\\\")
        latex.append(f"Nodi astratti & - & {self.hpa_abstract_nodes_explored} \\\\")
        latex.append(f"Celle refinement & {self.astar_cells_explored} & {self.hpa_refinement_cells_explored} \\\\")
        latex.append(f"\\textbf{{Totale}} & \\textbf{{{self.astar_cells_explored}}} & \\textbf{{{total_hpa_explored}}} \\\\")
        latex.append("\\hline")
        latex.append("\\multicolumn{3}{c}{\\textit{Qualità Percorso}} \\\\")
        latex.append(f"Lunghezza (celle) & {self.astar_path_length} & {self.hpa_path_length} \\\\")
        latex.append(f"Costo effettivo & {self.astar_path_cost:.2f} & {self.hpa_path_cost:.2f} \\\\")
        latex.append(f"Differenza costo & 0\\% & {quality_diff:+.2f}\\% \\\\")
        latex.append("\\hline")
        latex.append("\\multicolumn{3}{c}{\\textit{Tempo di Esecuzione (ms)}} \\\\")
        latex.append(f"Preprocessing & - & {self.hpa_preprocessing_time*1000:.2f} \\\\")
        latex.append(f"Ricerca online & {self.astar_time*1000:.2f} & {self.hpa_time*1000:.2f} \\\\")
        latex.append(f"Speedup & 1.00x & {speedup:.2f}x \\\\")
        latex.append("\\hline")
        latex.append("\\end{tabular}")
        latex.append("\\caption{Confronto tra A* e HPA* su labirinto 40x40}")
        latex.append("\\label{tab:comparison}")
        latex.append("\\end{table}")
        
        return "\n".join(latex)
    
    def save_to_file(self, filename: str = "metrics_comparison.txt"):
        """Salva le metriche su file"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(self.get_comparison_table())
            f.write("\n\n")
            f.write("LaTeX TABLE:\n")
            f.write("=" * 80 + "\n")
            f.write(self.get_latex_table())
        print(f"\n📊 Metriche salvate in: {filename}")
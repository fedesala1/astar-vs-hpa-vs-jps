# Pathfinding su griglia: A*, HPA* e Jump Point Search

Confronto tra tre algoritmi di ricerca del percorso su un labirinto a griglia 40x40:
**A\*** standard, **HPA\*** (Hierarchical Pathfinding A\*) e **JPS** (Jump Point Search).
Il progetto nasce da un seminario universitario (Università di Milano-Bicocca) e include
visualizzazioni passo-passo, video e un benchmark su esplorazione, qualità del percorso,
tempo e memoria.

![Grafo HPA*](docs/02_hpa_graph.png)

*Grafo HPA\*: in verde i confini dei cluster, in azzurro i nodi di transizione, in rosso gli archi.*

## Algoritmi

- **A\***: ricerca informata cella per cella, usata come riferimento.
- **HPA\***: la griglia è divisa in cluster 10x10. Si costruisce un grafo astratto tra i
  nodi di transizione dei cluster (pre-processing), si cerca il percorso sul grafo e poi
  lo si raffina sulla griglia (refinement).
- **JPS**: ricerca che salta tra "jump points", evitando di espandere le celle
  intermedie. Il percorso completo si ricostruisce interpolando le celle tra jump points
  consecutivi.

## Struttura del progetto

| File | Contenuto |
|---|---|
| `hpa_graph.py` | Labirinto, cluster e grafo HPA* |
| `pathfinding.py` | A* semplice, A* astratto, refinement, costo del percorso |
| `jps_algorithm.py` | Implementazione di Jump Point Search |
| `metrics.py` | Raccolta e confronto delle metriche |
| `visualization.py` | Visualizzazioni e creazione dei video |
| `00_show_grid.py` | Griglia con i confini dei cluster |
| `01_simple_astar_v2.py` | A* con metriche e video |
| `02_visualize_hpa_graph.py` | Visualizzazione del grafo HPA* |
| `03_hpa_pathfinding_v2.py` | HPA* con refinement, metriche e video |
| `04_benchmark_comparison.py` | Benchmark A* vs HPA* |
| `05_jps_pathfinding.py` | JPS con video |
| `06_benchmark_jps_comparison.py` | Benchmark A* vs JPS (con tabella LaTeX) |

## Requisiti

- Python 3.10 o superiore
- Librerie: `numpy`, `pillow`, `pygame`, `opencv-python`

```bash
git clone https://github.com/fedesala1/astar-vs-hpa-vs-jps.git
cd pathfinding-astar-hpa-jps
pip install -r requirements.txt
```

## Come eseguire

Gli script sono indipendenti e si lanciano dalla cartella del progetto:

```bash
python 04_benchmark_comparison.py
```

- Gli script `00` e `02` aprono una finestra pygame: chiudila per terminare.
- Gli script `01`, `03` e `05` generano video `.mp4` e immagini `.png` nella cartella
  corrente, sovrascrivendo quelli precedenti.
- Gli script `04` e `06` stampano la tabella di confronto e la salvano in un file `.txt`
  (il secondo include anche la tabella in formato LaTeX).

Video e immagini generati non sono inclusi nel repository, a parte alcuni esempi in `docs/`.

## Risultati

<p>
  <img src="docs/03_hpa_pathfinding_final.png" alt="HPA* con refinement" width="48%">
  <img src="docs/05_jps_final.png" alt="Jump Point Search" width="48%">
</p>

**A sinistra:** HPA\*. **A destra:** Jump Point Search.
In arancione le celle (o i jump points) esplorati, in verde il percorso trovato.
Start (blu) e goal (rosso) sono vicini ma separati da un muro, quindi il percorso deve aggirarlo.

Esegui gli script di benchmark per ottenere i valori sulla tua macchina. Le metriche
confrontate sono:

- celle e nodi esplorati
- lunghezza e costo del percorso (movimenti diagonali con costo √2)
- tempo di pre-processing e di ricerca online
- memoria occupata
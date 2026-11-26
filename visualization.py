"""
Visualization Module
Contiene funzioni per disegnare e creare video/immagini
"""

import pygame
import cv2
import numpy as np
from PIL import Image, ImageDraw


# Colori standard
COLORS = {
    'white': (255, 255, 255),
    'black': (0, 0, 0),
    'gray': (200, 200, 200),
    'light_gray': (220, 220, 220),  # Per celle evidenziate
    'dark_gray': (100, 100, 100),
    'blue': (0, 0, 255),      # start
    'red': (255, 0, 0),       # goal
    'green': (0, 255, 0),     # percorso ottimo / cluster borders
    'orange': (255, 165, 0),  # celle esplorate
    'light_blue': (173, 216, 230)  # nodi grafo
}


class PyGameVisualizer:
    """Visualizzatore basato su Pygame"""
    
    def __init__(self, rows, cols, cell_size):
        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size
        self.width = cols * cell_size
        self.height = rows * cell_size
        
        pygame.init()
        self.screen = pygame.display.set_mode((self.width, self.height))
    
    def draw_maze(self, maze, clusters=None, start=None, goal=None, 
                  explored=None, path=None, show_graph=False, graph=None):
        """Disegna il labirinto completo con tutti gli elementi"""
        self.screen.fill(COLORS['white'])
        
        # Disegna celle
        for r in range(self.rows):
            for c in range(self.cols):
                rect = pygame.Rect(c * self.cell_size, r * self.cell_size, 
                                  self.cell_size, self.cell_size)
                
                if not maze.is_free(r, c):
                    pygame.draw.rect(self.screen, COLORS['black'], rect)
                else:
                    pygame.draw.rect(self.screen, COLORS['gray'], rect, 1)
        
        # Disegna celle evidenziate in grigio chiaro
        if hasattr(maze, 'highlighted_cells'):
            for r, c in maze.highlighted_cells:
                rect = pygame.Rect(c * self.cell_size, r * self.cell_size,
                                  self.cell_size, self.cell_size)
                pygame.draw.rect(self.screen, COLORS['light_gray'], rect)
        
        # Disegna cluster borders
        if clusters:
            for cluster in clusters:
                rect = pygame.Rect(
                    cluster.c0 * self.cell_size, 
                    cluster.r0 * self.cell_size,
                    cluster.size * self.cell_size, 
                    cluster.size * self.cell_size
                )
                pygame.draw.rect(self.screen, COLORS['green'], rect, 2)
        
        # Disegna grafo (archi e nodi)
        if show_graph and graph:
            # Archi
            for node, neighbors in graph.edges.items():
                r1, c1 = node[0]
                for neighbor, _ in neighbors:
                    r2, c2 = neighbor[0]
                    pygame.draw.line(
                        self.screen, COLORS['red'],
                        (c1 * self.cell_size + self.cell_size // 2,
                         r1 * self.cell_size + self.cell_size // 2),
                        (c2 * self.cell_size + self.cell_size // 2,
                         r2 * self.cell_size + self.cell_size // 2),
                        2
                    )
            
            # Nodi
            for node in graph.edges.keys():
                r, c = node[0]
                pygame.draw.circle(
                    self.screen, COLORS['light_blue'],
                    (c * self.cell_size + self.cell_size // 2,
                     r * self.cell_size + self.cell_size // 2),
                    5
                )
        
        # Disegna celle esplorate
        if explored:
            for r, c in explored:
                rect = pygame.Rect(c * self.cell_size, r * self.cell_size,
                                  self.cell_size, self.cell_size)
                pygame.draw.rect(self.screen, COLORS['orange'], rect)
        
        # Disegna percorso ottimo
        if path:
            for r, c in path:
                rect = pygame.Rect(c * self.cell_size, r * self.cell_size,
                                  self.cell_size, self.cell_size)
                pygame.draw.rect(self.screen, COLORS['green'], rect)
        
        # Disegna start e goal (sempre sopra)
        if start:
            rect = pygame.Rect(start[1] * self.cell_size, start[0] * self.cell_size,
                              self.cell_size, self.cell_size)
            pygame.draw.rect(self.screen, COLORS['blue'], rect)
        
        if goal:
            rect = pygame.Rect(goal[1] * self.cell_size, goal[0] * self.cell_size,
                              self.cell_size, self.cell_size)
            pygame.draw.rect(self.screen, COLORS['red'], rect)
        
        pygame.display.flip()
    
    def save_image(self, filename):
        """Salva lo schermo corrente come immagine"""
        pygame.image.save(self.screen, filename)
    
    def wait_for_close(self):
        """Aspetta che l'utente chiuda la finestra"""
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
        pygame.quit()


class VideoCreator:
    """Crea video dell'esplorazione del percorso"""
    
    def __init__(self, width, height, fps=30):
        self.width = width
        self.height = height
        self.fps = fps
        self.screen = pygame.Surface((width, height))
        self.writer = None
    
    def start(self, filename):
        """Inizia la registrazione del video"""
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.writer = cv2.VideoWriter(filename, fourcc, self.fps, (self.width, self.height))
    
    def add_frame(self, maze, clusters, start, goal, explored=set(), path=None):
        """Aggiunge un frame al video"""
        self.screen.fill(COLORS['white'])
        
        # Disegna labirinto
        cell_size = self.width // maze.cols
        
        for r in range(maze.rows):
            for c in range(maze.cols):
                rect = pygame.Rect(c * cell_size, r * cell_size, cell_size, cell_size)
                if not maze.is_free(r, c):
                    pygame.draw.rect(self.screen, COLORS['black'], rect)
                else:
                    pygame.draw.rect(self.screen, COLORS['gray'], rect, 1)
        
        # Disegna celle evidenziate in grigio chiaro
        if hasattr(maze, 'highlighted_cells'):
            for r, c in maze.highlighted_cells:
                rect = pygame.Rect(c * cell_size, r * cell_size, cell_size, cell_size)
                pygame.draw.rect(self.screen, COLORS['light_gray'], rect)
        
        # Cluster borders
        for cluster in clusters:
            rect = pygame.Rect(
                cluster.c0 * cell_size, cluster.r0 * cell_size,
                cluster.size * cell_size, cluster.size * cell_size
            )
            pygame.draw.rect(self.screen, COLORS['green'], rect, 1)
        
        # Celle esplorate
        for r, c in explored:
            rect = pygame.Rect(c * cell_size, r * cell_size, cell_size, cell_size)
            pygame.draw.rect(self.screen, COLORS['orange'], rect)
        
        # Percorso ottimo
        if path:
            for r, c in path:
                rect = pygame.Rect(c * cell_size, r * cell_size, cell_size, cell_size)
                pygame.draw.rect(self.screen, COLORS['green'], rect)
        
        # Start e goal
        rect = pygame.Rect(start[1] * cell_size, start[0] * cell_size, cell_size, cell_size)
        pygame.draw.rect(self.screen, COLORS['blue'], rect)
        
        rect = pygame.Rect(goal[1] * cell_size, goal[0] * cell_size, cell_size, cell_size)
        pygame.draw.rect(self.screen, COLORS['red'], rect)
        
        # Converti in formato OpenCV e scrivi
        frame_array = pygame.surfarray.array3d(self.screen)
        frame_array = np.transpose(frame_array, (1, 0, 2))
        frame_bgr = cv2.cvtColor(frame_array, cv2.COLOR_RGB2BGR)
        self.writer.write(frame_bgr)
    
    def finish(self):
        """Finalizza il video"""
        if self.writer:
            self.writer.release()
    
    def save_final_image(self, filename, maze, clusters, start, goal, explored, path):
        """Salva l'immagine finale con tutto il percorso e le celle esplorate"""
        # Crea un frame finale
        self.add_frame(maze, clusters, start, goal, explored, path)
        
        # Converti il surface in array e salva come immagine
        frame_array = pygame.surfarray.array3d(self.screen)
        frame_array = np.transpose(frame_array, (1, 0, 2))
        frame_rgb = cv2.cvtColor(frame_array, cv2.COLOR_RGB2BGR)
        cv2.imwrite(filename, frame_rgb)


class PILVisualizer:
    """Visualizzatore basato su PIL per A* semplice"""
    
    def __init__(self, rows, cols, cell_size):
        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size
        self.width = cols * cell_size
        self.height = rows * cell_size
    
    def create_frame(self, maze, start, goal, visited=set(), path=None):
        """Crea un singolo frame"""
        img = Image.new('RGB', (self.width, self.height), COLORS['white'])
        draw = ImageDraw.Draw(img)
        
        # Disegna griglia
        for r in range(self.rows):
            for c in range(self.cols):
                x0 = c * self.cell_size
                y0 = r * self.cell_size
                x1 = x0 + self.cell_size
                y1 = y0 + self.cell_size
                
                if not maze.is_free(r, c):
                    draw.rectangle([x0, y0, x1, y1], fill=COLORS['black'])
                else:
                    draw.rectangle([x0, y0, x1, y1], fill=COLORS['white'], 
                                  outline=COLORS['gray'])
        
        # Celle visitate
        for r, c in visited:
            x0 = c * self.cell_size
            y0 = r * self.cell_size
            x1 = x0 + self.cell_size
            y1 = y0 + self.cell_size
            draw.rectangle([x0, y0, x1, y1], fill=COLORS['orange'])
        
        # Percorso
        if path:
            for r, c in path:
                x0 = c * self.cell_size
                y0 = r * self.cell_size
                x1 = x0 + self.cell_size
                y1 = y0 + self.cell_size
                draw.rectangle([x0, y0, x1, y1], fill=COLORS['green'])
        
        # Start e goal
        x0 = start[1] * self.cell_size
        y0 = start[0] * self.cell_size
        x1 = x0 + self.cell_size
        y1 = y0 + self.cell_size
        draw.rectangle([x0, y0, x1, y1], fill=COLORS['blue'])
        
        x0 = goal[1] * self.cell_size
        y0 = goal[0] * self.cell_size
        x1 = x0 + self.cell_size
        y1 = y0 + self.cell_size
        draw.rectangle([x0, y0, x1, y1], fill=COLORS['red'])
        
        return img
    
    def create_video(self, maze, start, goal, astar_generator, 
                    output_file='astar.mp4', fps=30, final_frame_duration=0):
        """Crea video completo dell'esplorazione A*
        
        Args:
            maze: Il labirinto
            start: Posizione di partenza
            goal: Posizione obiettivo
            astar_generator: Generatore che produce stati A*
            output_file: Nome del file video di output
            fps: Frame per secondo
            final_frame_duration: Durata in secondi della pausa sul frame finale (default: 0)
        """
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        video = cv2.VideoWriter(output_file, fourcc, fps, (self.width, self.height))
        
        final_visited = None
        final_path = None
        
        for current, visited, path in astar_generator:
            frame = self.create_frame(maze, start, goal, visited, path)
            frame_cv = cv2.cvtColor(np.array(frame), cv2.COLOR_RGB2BGR)
            video.write(frame_cv)
            
            if path:
                final_visited = visited
                final_path = path
        
        # Aggiungi frame finali per la pausa (se richiesto)
        if final_frame_duration > 0 and final_path:
            final_frame = self.create_frame(maze, start, goal, final_visited, final_path)
            final_frame_cv = cv2.cvtColor(np.array(final_frame), cv2.COLOR_RGB2BGR)
            
            # Calcola quanti frame aggiuntivi servono per la durata richiesta
            num_final_frames = int(fps * final_frame_duration)
            
            for _ in range(num_final_frames):
                video.write(final_frame_cv)
        
        video.release()
        
        # Salva immagine finale
        if final_path:
            final_img = self.create_frame(maze, start, goal, final_visited, final_path)
            final_img.save('01_astar_final.png')
        
        return final_path
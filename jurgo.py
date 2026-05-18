

import pygame
import sys
import math
import time

# ══════════════════════════════════════════════════════
#  CONSTANTES DEL JUEGO
# ══════════════════════════════════════════════════════
X = "X"
O = "O"
EMPTY = None


# ══════════════════════════════════════════════════════
#  LÓGICA DEL JUEGO (Minimax) - INTACTA
# ══════════════════════════════════════════════════════

def initial_state():
    """Retorna el estado inicial del tablero (3x3 vacío)."""
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]


def player(board):
    """
    Retorna qué jugador le toca mover (X u O).
    X siempre empieza primero.
    Se cuenta cuántas X y O hay; si hay igual cantidad, es turno de X.
    """
    x_count = sum(row.count(X) for row in board)
    o_count = sum(row.count(O) for row in board)
    return X if x_count == o_count else O


def actions(board):
    """
    Retorna el conjunto de acciones (i, j) disponibles en el tablero.
    Una acción es válida si la celda está vacía.
    """
    return {(i, j)
            for i in range(3)
            for j in range(3)
            if board[i][j] == EMPTY}


def result(board, action):
    """
    Retorna el nuevo tablero resultado de aplicar 'action' al 'board'.
    No modifica el tablero original (crea una copia).
    """
    i, j = action
    if board[i][j] != EMPTY:
        raise ValueError(f"Acción inválida: celda ({i},{j}) ya ocupada")

    # Copia profunda del tablero
    new_board = [row[:] for row in board]
    new_board[i][j] = player(board)
    return new_board


def winner(board):
    """
    Retorna el ganador (X u O) si hay uno, o None si no hay ganador aún.
    Revisa filas, columnas y diagonales.
    """
    # Filas
    for row in board:
        if row[0] == row[1] == row[2] and row[0] is not None:
            return row[0]

    # Columnas
    for col in range(3):
        if board[0][col] == board[1][col] == board[2][col] and board[0][col] is not None:
            return board[0][col]

    # Diagonal principal
    if board[0][0] == board[1][1] == board[2][2] and board[0][0] is not None:
        return board[0][0]

    # Diagonal secundaria
    if board[0][2] == board[1][1] == board[2][0] and board[0][2] is not None:
        return board[0][2]

    return None


def terminal(board):
    """
    Retorna True si el juego terminó (hay ganador o tablero lleno).
    Retorna False si el juego sigue.
    """
    if winner(board) is not None:
        return True
    return all(board[i][j] != EMPTY for i in range(3) for j in range(3))


def utility(board):
    """
    Retorna el valor del tablero terminal:
      +1  →  X ganó
      -1  →  O ganó
       0  →  empate
    Solo se llama cuando terminal(board) es True.
    """
    w = winner(board)
    if w == X:
        return 1
    elif w == O:
        return -1
    return 0


def minimax(board):
    """
    Retorna la acción óptima para el jugador actual usando Minimax.
    X es el jugador MAXIMIZADOR, O es el MINIMIZADOR.
    """
    if terminal(board):
        return None

    current = player(board)

    if current == X:
        # X quiere maximizar
        best_val = -math.inf
        best_action = None
        for action in actions(board):
            val = min_value(result(board, action))
            if val > best_val:
                best_val = val
                best_action = action
        return best_action
    else:
        # O quiere minimizar
        best_val = math.inf
        best_action = None
        for action in actions(board):
            val = max_value(result(board, action))
            if val < best_val:
                best_val = val
                best_action = action
        return best_action


def max_value(board):
    """Valor máximo alcanzable desde este estado (jugador X)."""
    if terminal(board):
        return utility(board)
    v = -math.inf
    for action in actions(board):
        v = max(v, min_value(result(board, action)))
    return v


def min_value(board):
    """Valor mínimo alcanzable desde este estado (jugador O)."""
    if terminal(board):
        return utility(board)
    v = math.inf
    for action in actions(board):
        v = min(v, max_value(result(board, action)))
    return v


# ══════════════════════════════════════════════════════
#  INTERFAZ VISUAL REDISEÑADA (Cyberpunk / Minimalista)
# ══════════════════════════════════════════════════════

# Dimensiones
WIDTH, HEIGHT = 540, 680
BOARD_TOP     = 160
CELL          = 150
GAP           = 12
BOARD_LEFT    = (WIDTH - (CELL * 3 + GAP * 2)) // 2

# Nueva Paleta de Colores Sofisticada y Limpia
BG         = (18, 18, 20)       # Gris oscuro profundo
PANEL_BG   = (26, 26, 31)       # Gris contenedor
CELL_BG    = (32, 32, 38)       # Gris de las celdas
CELL_HOV   = (42, 42, 51)       # Hover de las celdas
ACCENT_X   = (0, 191, 255)      # Azul Eléctrico Neón
ACCENT_O   = (0, 230, 118)      # Verde Esmeralda Neón
PURPLE     = (224, 64, 251)     # Violeta/Magenta Neón (Ganador/Empate)
WHITE      = (245, 245, 247)    # Blanco limpio
GRAY       = (138, 138, 143)    # Gris texto secundario
LINE_COL   = (48, 48, 56)       # Bordes sutiles
WIN_LINE   = (224, 64, 251)     # Línea ganadora violeta
BTN_BG     = (38, 38, 46)       # Botón normal
BTN_HOV    = (54, 54, 66)       # Botón Hover


def draw_rounded_rect(surface, color, rect, radius=12, border=0, border_color=None):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surface, border_color, rect, border, border_radius=radius)


def get_winning_cells(board):
    """Retorna las celdas ganadoras para dibujar la línea."""
    lines = [
        [(0,0),(0,1),(0,2)], [(1,0),(1,1),(1,2)], [(2,0),(2,1),(2,2)],
        [(0,0),(1,0),(2,0)], [(0,1),(1,1),(2,1)], [(0,2),(1,2),(2,2)],
        [(0,0),(1,1),(2,2)], [(0,2),(1,1),(2,0)],
    ]
    for line in lines:
        vals = [board[r][c] for r, c in line]
        if vals[0] and vals[0] == vals[1] == vals[2]:
            return line
    return None


def cell_rect(row, col):
    x = BOARD_LEFT + col * (CELL + GAP)
    y = BOARD_TOP  + row * (CELL + GAP)
    return pygame.Rect(x, y, CELL, CELL)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tic-Tac-Toe AI")
    clock = pygame.time.Clock()

    # Fuentes
    try:
        font_title  = pygame.font.SysFont("Helvetica", 32, bold=True)
        font_sub    = pygame.font.SysFont("Helvetica", 16)
        font_symbol = pygame.font.SysFont("Helvetica", 80, bold=True)
        font_status = pygame.font.SysFont("Helvetica", 20, bold=True)
        font_btn    = pygame.font.SysFont("Helvetica", 18, bold=True)
        font_small  = pygame.font.SysFont("Helvetica", 14)
    except Exception:
        font_title  = pygame.font.SysFont(None, 34, bold=True)
        font_sub    = pygame.font.SysFont(None, 18)
        font_symbol = pygame.font.SysFont(None, 82, bold=True)
        font_status = pygame.font.SysFont(None, 22, bold=True)
        font_btn    = pygame.font.SysFont(None, 20, bold=True)
        font_small  = pygame.font.SysFont(None, 15)

    # Estado
    board         = initial_state()
    human         = None        
    ai_thinking   = False
    ai_timer      = 0
    game_over     = False
    anim_progress = {}          
    hover_cell    = None

    # ── PANTALLA SELECCIÓN DE JUGADOR ─────────────────────────
    choosing = True

    def draw_choose():
        screen.fill(BG)
        # título
        t = font_title.render("TIC - TAC - TOE", True, WHITE)
        screen.blit(t, (WIDTH//2 - t.get_width()//2, 80))
        s = font_sub.render("Selecciona tu ficha para comenzar", True, GRAY)
        screen.blit(s, (WIDTH//2 - s.get_width()//2, 125))

        # botones X y O
        bw, bh = 160, 160
        rx = WIDTH//2 - bw - 20
        ry = HEIGHT//2 - bh//2

        mx, my = pygame.mouse.get_pos()

        for symbol, bx, col in [(X, rx, ACCENT_X), (O, rx + bw + 40, ACCENT_O)]:
            r = pygame.Rect(bx, ry, bw, bh)
            hov = r.collidepoint(mx, my)
            draw_rounded_rect(screen, BTN_HOV if hov else PANEL_BG, r, 20,
                              1, LINE_COL)
            sym = font_symbol.render(symbol, True, col)
            screen.blit(sym, (bx + bw//2 - sym.get_width()//2,
                               ry + bh//2 - sym.get_height()//2))

        hint = font_small.render("La Inteligencia Artificial usará la ficha contraria.", True, GRAY)
        screen.blit(hint, (WIDTH//2 - hint.get_width()//2, ry + bh + 50))
        pygame.display.flip()

    while choosing:
        draw_choose()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                bw, bh = 160, 160
                rx = WIDTH//2 - bw - 20
                ry = HEIGHT//2 - bh//2
                if pygame.Rect(rx,          ry, bw, bh).collidepoint(mx, my):
                    human = X; choosing = False
                elif pygame.Rect(rx+bw+40, ry, bw, bh).collidepoint(mx, my):
                    human = O; choosing = False

    ai = O if human == X else X

    # ── BUCLE PRINCIPAL ───────────────────────────────────────
    while True:
        dt = clock.tick(60)
        mx, my = pygame.mouse.get_pos()

        # detectar celda hover
        hover_cell = None
        if not game_over and player(board) == human:
            for row in range(3):
                for col in range(3):
                    if board[row][col] == EMPTY:
                        if cell_rect(row, col).collidepoint(mx, my):
                            hover_cell = (row, col)

        # animación de aparición
        for key in list(anim_progress.keys()):
            if anim_progress[key] < 1.0:
                anim_progress[key] = min(1.0, anim_progress[key] + dt / 150)

        # turno IA
        if not terminal(board) and player(board) == ai and not ai_thinking:
            ai_thinking = True
            ai_timer = pygame.time.get_ticks()

        if ai_thinking and pygame.time.get_ticks() - ai_timer > 400:
            action = minimax(board)
            if action:
                board = result(board, action)
                anim_progress[action] = 0.0
            ai_thinking = False
            if terminal(board):
                game_over = True

        # ── DIBUJO ───────────────────────────────────────────
        screen.fill(BG)

        # encabezado estilizado y limpio
        draw_rounded_rect(screen, PANEL_BG, pygame.Rect(24, 20, WIDTH - 48, 110), 16)
        
        # estado del juego
        w = winner(board)
        if w:
            col = ACCENT_X if w == X else ACCENT_O
            msg = f"Ganador: {w}"
        elif terminal(board):
            col = PURPLE
            msg = "Partida en Empate"
        elif player(board) == human:
            col = WHITE
            msg = "Tu Turno"
        else:
            col = GRAY
            msg = "IA Pensando..."

        status = font_status.render(msg, True, col)
        screen.blit(status, (WIDTH//2 - status.get_width()//2, 38))

        # indicadores limpios de los jugadores
        for sym, cx, c, label in [(X, 75, ACCENT_X, "Tú" if human == X else "IA"), 
                                  (O, WIDTH - 75, ACCENT_O, "Tú" if human == O else "IA")]:
            active = (not terminal(board) and player(board) == sym) or (terminal(board) and w == sym)
            alpha_col = c if active else tuple(max(40, v//4) for v in c)
            txt_col = WHITE if active else GRAY
            
            lbl = font_small.render(f"{label} ({sym})", True, txt_col)
            screen.blit(lbl, (cx - lbl.get_width()//2, 75))
            
            if active and not terminal(board):
                pygame.draw.circle(screen, c, (cx, 105), 3)

        # celdas del tablero
        win_cells = get_winning_cells(board) if terminal(board) else []

        for row in range(3):
            for col in range(3):
                r = cell_rect(row, col)
                is_win  = (row, col) in win_cells if win_cells else False
                is_hov  = hover_cell == (row, col)

                bg = (CELL_HOV if is_hov else
                      (36, 44, 40) if (is_win and w == O) else 
                      (36, 42, 46) if (is_win and w == X) else CELL_BG)
                
                border_c = (ACCENT_X if (is_win and w == X) else 
                            ACCENT_O if (is_win and w == O) else LINE_COL)
                
                draw_rounded_rect(screen, bg, r, 16, 1 if not is_win else 2, border_c)

                val = board[row][col]
                if val:
                    prog = anim_progress.get((row, col), 1.0)
                    color = ACCENT_X if val == X else ACCENT_O
                    sym_surf = font_symbol.render(val, True, color)
                    # escalar con animación
                    scale = 0.5 + 0.5 * prog
                    sw = int(sym_surf.get_width()  * scale)
                    sh = int(sym_surf.get_height() * scale)
                    sym_scaled = pygame.transform.smoothscale(sym_surf, (sw, sh))
                    sym_scaled.set_alpha(int(255 * prog))
                    screen.blit(sym_scaled, (r.centerx - sw//2, r.centery - sh//2))

        # línea ganadora más fina y elegante
        if win_cells:
            r0 = cell_rect(*win_cells[0])
            r2 = cell_rect(*win_cells[2])
            line_color = ACCENT_X if w == X else ACCENT_O
            pygame.draw.line(screen, line_color, r0.center, r2.center, 4)

        # botón reiniciar limpio e integrado
        btn = pygame.Rect(WIDTH//2 - 100, HEIGHT - 85, 200, 44)
        hov_btn = btn.collidepoint(mx, my)
        draw_rounded_rect(screen, BTN_HOV if hov_btn else BTN_BG, btn, 12, 1, LINE_COL)
        btn_txt = font_btn.render("Reiniciar", True, WHITE)
        screen.blit(btn_txt, (btn.centerx - btn_txt.get_width()//2, btn.centery - btn_txt.get_height()//2))

        # pie de página minimalista
        note = font_small.render("Algoritmo Minimax Activo", True, (65, 65, 75))
        screen.blit(note, (WIDTH//2 - note.get_width()//2, HEIGHT - 25))

        pygame.display.flip()

        # ── EVENTOS ──────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                # reiniciar
                if btn.collidepoint(event.pos):
                    board         = initial_state()
                    ai_thinking   = False
                    game_over     = False
                    anim_progress = {}
                    human         = None
                    choosing      = True
                    while choosing:
                        draw_choose()
                        for ev2 in pygame.event.get():
                            if ev2.type == pygame.QUIT:
                                pygame.quit(); sys.exit()
                            if ev2.type == pygame.MOUSEBUTTONDOWN:
                                mx2, my2 = ev2.pos
                                bw, bh = 160, 160
                                rx2 = WIDTH//2 - bw - 20
                                ry2 = HEIGHT//2 - bh//2
                                if pygame.Rect(rx2,       ry2, bw, bh).collidepoint(mx2, my2):
                                    human = X; choosing = False
                                elif pygame.Rect(rx2+bw+40, ry2, bw, bh).collidepoint(mx2, my2):
                                    human = O; choosing = False
                    ai = O if human == X else X

                # jugada humana
                elif not game_over and player(board) == human and not ai_thinking:
                    for row in range(3):
                        for col in range(3):
                            if (cell_rect(row, col).collidepoint(event.pos)
                                    and board[row][col] == EMPTY):
                                board = result(board, (row, col))
                                anim_progress[(row, col)] = 0.0
                                if terminal(board):
                                    game_over = True


if __name__ == "__main__":
    main()
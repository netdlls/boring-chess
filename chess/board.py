import pygame
import chess
from pieces import PIECE_IMAGES

ROWS, COLS = 8, 8
SQUARE_SIZE = 80

LIGHT = (240, 217, 181)
DARK = (181, 136, 99)
SELECTED = (246, 246, 105)
DOT = (90, 90, 90)
CHECK = (255, 80, 80)

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 20000,
}

AI_DELAY_MS = 600


class ChessBoard:
    def __init__(self, window):
        self.window = window
        self.board = chess.Board()
        self.selected = None

        pygame.mixer.init()
        self.sounds = {
            "move": pygame.mixer.Sound("assets/sounds/move.wav"),
            "capture": pygame.mixer.Sound("assets/sounds/capture.wav"),
        }

        self.animating = False
        self.anim_piece = None
        self.anim_start = None
        self.anim_end = None
        self.anim_t = 0

        self.ai_pending = False
        self.ai_timer = 0


    def update(self, dt):
        if self.ai_pending:
            self.ai_timer += dt
            if self.ai_timer >= AI_DELAY_MS:
                self.ai_pending = False
                self.ai_timer = 0
                self.make_ai_move()



    def draw(self):
        self.draw_board()
        self.draw_highlights()
        self.draw_pieces()
        self.draw_animation()
        self.draw_game_state()

    def draw_board(self):
        for r in range(ROWS):
            for c in range(COLS):
                color = LIGHT if (r + c) % 2 == 0 else DARK
                pygame.draw.rect(
                    self.window,
                    color,
                    (c * SQUARE_SIZE, r * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE),
                )

    def draw_pieces(self):
        for square in chess.SQUARES:
            piece = self.board.piece_at(square)
            if piece and not self.animating:
                x, y = self.square_to_pixel(square)
                self.window.blit(PIECE_IMAGES[piece.symbol()], (x, y))

    def draw_highlights(self):
        if self.selected is None:
            return

        x, y = self.square_to_pixel(self.selected)
        pygame.draw.rect(self.window, SELECTED, (x, y, 80, 80))

        for move in self.board.legal_moves:
            if move.from_square == self.selected:
                cx, cy = self.square_to_pixel(move.to_square)
                pygame.draw.circle(self.window, DOT, (cx + 40, cy + 40), 10)

    def draw_game_state(self):
        if self.board.is_check():
            king_sq = self.board.king(self.board.turn)
            x, y = self.square_to_pixel(king_sq)
            pygame.draw.rect(self.window, CHECK, (x, y, 80, 80), 4)

        if self.board.is_checkmate():
            overlay = pygame.Surface((640, 640), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.window.blit(overlay, (0, 0))

            font = pygame.font.SysFont(None, 64)
            text = font.render("CHECKMATE", True, (255, 255, 255))
            self.window.blit(text, text.get_rect(center=(320, 320)))


    def handle_click(self, pos):
        if self.board.turn != chess.WHITE or self.animating or self.ai_pending:
            return

        col = pos[0] // 80
        row = 7 - (pos[1] // 80)
        square = chess.square(col, row)

        if self.selected is None:
            piece = self.board.piece_at(square)
            if piece and piece.color == chess.WHITE:
                self.selected = square
        else:
            move = chess.Move(self.selected, square)
            if move in self.board.legal_moves:
                self.push_move(move)
                self.ai_pending = True  # ⏱️ delay AI
            self.selected = None


    def evaluate(self):
        score = 0
        for sq in chess.SQUARES:
            p = self.board.piece_at(sq)
            if p:
                v = PIECE_VALUES[p.piece_type]
                score += v if p.color == chess.WHITE else -v
        return score

    def minimax(self, depth, alpha, beta, maximizing):
        if depth == 0 or self.board.is_game_over():
            return self.evaluate()

        if maximizing:
            best = -1e9
            for move in self.board.legal_moves:
                self.board.push(move)
                best = max(best, self.minimax(depth-1, alpha, beta, False))
                self.board.pop()
                alpha = max(alpha, best)
                if beta <= alpha:
                    break
            return best
        else:
            best = 1e9
            for move in self.board.legal_moves:
                self.board.push(move)
                best = min(best, self.minimax(depth-1, alpha, beta, True))
                self.board.pop()
                beta = min(beta, best)
                if beta <= alpha:
                    break
            return best

    def make_ai_move(self):
        if self.board.is_game_over():
            return

        best_move = None
        best_val = 1e9

        for move in self.board.legal_moves:
            self.board.push(move)
            val = self.minimax(2, -1e9, 1e9, True)
            self.board.pop()
            if val < best_val:
                best_val = val
                best_move = move

        if best_move:
            self.push_move(best_move)


    def push_move(self, move):
        piece = self.board.piece_at(move.from_square)
        self.animate_move(piece.symbol(), move)
        sound = "capture" if self.board.is_capture(move) else "move"
        self.sounds[sound].play()
        self.board.push(move)

    def animate_move(self, symbol, move):
        self.animating = True
        self.anim_piece = PIECE_IMAGES[symbol]
        self.anim_start = self.square_to_pixel(move.from_square)
        self.anim_end = self.square_to_pixel(move.to_square)
        self.anim_t = 0

    def draw_animation(self):
        if not self.animating:
            return

        self.anim_t += 0.15
        if self.anim_t >= 1:
            self.animating = False
            return

        x = self.anim_start[0] + (self.anim_end[0] - self.anim_start[0]) * self.anim_t
        y = self.anim_start[1] + (self.anim_end[1] - self.anim_start[1]) * self.anim_t
        self.window.blit(self.anim_piece, (x, y))


    def square_to_pixel(self, square):
        row = 7 - chess.square_rank(square)
        col = chess.square_file(square)
        return col * 80, row * 80
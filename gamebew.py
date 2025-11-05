from pyswip import Prolog
import math
import re

class Game:
    def __init__(self):
        # Example starting board
        self.board = [
            'e', 'y', 'e', 'y', 'e', 'y', 'e', 'y',
            'y', 'e', 'y', 'e', 'y', 'e', 'y', 'e',
            'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
            'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
            'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
            'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
            'e', 'b', 'e', 'b', 'e', 'b', 'e', 'b',
            'b', 'e', 'b', 'e', 'b', 'e', 'b', 'e'
        ]

        self.ai_player = 'y'
        self.human_player = 'b'

        # initialize Prolog
        self.prolog = Prolog()
        self.prolog.consult("thai_checkers.pl")  # change filename if needed

    # ------------------ Utility functions -----------------------

    def board_to_prolog_list(self, board):
        return "[" + ",".join(board) + "]"

    def parse_prolog_list_string(self, s):
        s = s.strip()
        if s.startswith("[") and s.endswith("]"):
            inner = s[1:-1].strip()
            if inner == "":
                return []
            parts = [p.strip() for p in re.split(r'\s*,\s*', inner)]
            return parts
        return list(s)

    # ------------------ Prolog interaction ----------------------

    def get_legal_newboards(self, board, player):
        """
        Calls: legal_newboards(Board, Player, NewBoards)
        Prolog must define this.
        """
        board_term = self.board_to_prolog_list(board)
        query = f"legal_newboards({board_term},{player},NewBoards)"
        result = list(self.prolog.query(query))
        if not result:
            return []

        raw = result[0]['NewBoards']
        newboards = []

        # Try to convert whatever Prolog returns
        for r in raw:
            if isinstance(r, (list, tuple)):
                newboards.append([str(x) for x in r])
            else:
                newboards.append(self.parse_prolog_list_string(str(r)))

        return newboards

    # ------------------ Evaluation / heuristic ------------------

    def heuristic(self, board):
        """Simple heuristic: piece difference + small mobility factor"""
        count_y = board.count('y')
        count_b = board.count('b')
        diff = count_y - count_b

        # mobility difference
        try:
            y_moves = len(self.get_legal_newboards(board, 'y'))
            b_moves = len(self.get_legal_newboards(board, 'b'))
            mobility = 0.1 * (y_moves - b_moves)
        except Exception:
            mobility = 0

        return diff + mobility

    # ------------------ Minimax with alpha-beta ------------------

    def minimax(self, board, depth, alpha, beta, maximizing_player):
        moves = self.get_legal_newboards(board, maximizing_player)

        if depth == 0 or not moves:
            return self.heuristic(board), board

        if maximizing_player == self.ai_player:
            max_eval = -math.inf
            best_board = None
            for nb in moves:
                eval_score, _ = self.minimax(nb, depth - 1, alpha, beta, self.human_player)
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_board = nb
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break
            return max_eval, best_board

        else:  # human minimizing
            min_eval = math.inf
            best_board = None
            for nb in moves:
                eval_score, _ = self.minimax(nb, depth - 1, alpha, beta, self.ai_player)
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_board = nb
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break
            return min_eval, best_board

    # ------------------ Public AI call ------------------

    def ai_move(self, depth=3):
        """Find and apply best move for AI."""
        best_score, best_board = self.minimax(self.board, depth, -math.inf, math.inf, self.ai_player)
        if best_board:
            self.board = best_board
        return best_board, best_score

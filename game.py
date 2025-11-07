from pyswip import Prolog
import re
import ast

class Game:
    def __init__(self):
        self.prolog = Prolog()
        self.prolog.consult("kb2_2.pl")
        self.difficulty = 'medium'  # Default difficulty
        self.depth_map = {
            'easy': 1,
            'medium': 2,
            'hard': 4
        }

    def set_difficulty(self, difficulty):
        """Set the AI difficulty level: 'easy', 'medium', or 'hard'"""
        if difficulty in self.depth_map:
            self.difficulty = difficulty
        else:
            self.difficulty = 'medium'

    def get_current_depth(self):
        """Get the search depth for current difficulty"""
        return self.depth_map.get(self.difficulty, 2)

    def get_valid_player_moves(self, board):
        query = f"legal_moves('Player', {board}, Moves)."
        unprocessed_result = list(self.prolog.query(query))
        if unprocessed_result[0]['Moves']:
            result = []
            for m in unprocessed_result[0]['Moves']:
                inner = re.search(r"move\((.*)\)", m).group(1)
                tup = ast.literal_eval(f"({inner})")
                result.append(tup)
            return result
        return []
    
    def get_ai_move(self, board):
        depth = self.get_current_depth()
        query = f"best_move({board}, {depth}, Move, Score)."
        result = list(self.prolog.query(query))
        if result:
            if result[0]['Move'] == 'none':
                return None
            inner = re.search(r"move\((.*)\)", result[0]['Move']).group(1)
            tup = ast.literal_eval(f"({inner})")
            return tup
        return None
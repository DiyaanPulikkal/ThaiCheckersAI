from pyswip import Prolog
import re
import ast

class Game:
    def __init__(self):
        self.prolog = Prolog()
        self.prolog.consult("kb2_2.pl")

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
        query = f"best_move({board}, 4, Move, Score)."
        result = list(self.prolog.query(query))
        if result:
            if result[0]['Move'] == 'none':
                return None
            inner = re.search(r"move\((.*)\)", result[0]['Move']).group(1)
            tup = ast.literal_eval(f"({inner})")
            return tup
        return None
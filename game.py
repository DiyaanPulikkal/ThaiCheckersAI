from pyswip import Prolog
class Game:
    def __init__(self):
        self.prolog = Prolog()
        self.prolog.consult("kb2_2.pl") 
        
    def get_valid_player_moves(self, board):
        query = f"legal_moves('Player', {board}, Moves)."
        result = list(self.prolog.query(query))
        if result:
            return result[0]['Moves']
        return []
    
    def get_ai_move(self, board, player):
        query = f"best_move({player}, {board}, Move)."
        result = list(self.prolog.query(query))
        if result:
            return result[0]['Move']
        return None
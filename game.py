class Game:
    def __init__(self):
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

        self.ai_move_count = 0
        self.player_move_count = 0
        self.ai_captured_pieces = 0
        self.player_captured_pieces = 0
from pyswip import Prolog

# init prolog
prolog = Prolog()
prolog.consult("kb2.pl")   # <--- change path if needed

# Player
player = "Player"

# Board = 64 times 'e'
board = ['e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
         'e', 'e', 'e', 'y', 'e', 'e', 'e', 'e',
         'e', 'e', 'b', 'e', 'e', 'e', 'y', 'e',
         'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
         'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
         'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
         'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
         'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e']

# Query
query = prolog.query(f"legal_moves('{player}', {board}, Moves)")

for sol in query:
    moves = sol['Moves']
    print("Legal moves returned:")
    for m in moves:
        print(m)

query.close()

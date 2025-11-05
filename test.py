from pyswip import Prolog

# init prolog
prolog = Prolog()
# prolog.consult("kb2.pl")   # <--- change path if needed
prolog.consult("kb2_2.pl")  # <--- change path if needed

# Player
player = "Player"

# Board = 64 times 'e'
board = ['e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
         'e', 'e', 'e', 'Y', 'e', 'e', 'e', 'e',
         'e', 'e', 'e', 'e', 'e', 'e', 'y', 'e',
         'e', 'b', 'e', 'e', 'e', 'b', 'e', 'e',
         'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
         'e', 'e', 'e', 'b', 'e', 'e', 'e', 'e',
         'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
         'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e']

# Query
# query = prolog.query(f"legal_moves('{player}', {board}, Moves)")

# for sol in query:
#     moves = sol['Moves']
#     print("Legal moves returned:")
#     for m in moves:
#         print(m)

# query.close()

# Convert to a Prolog list string
board_str = "[" + ",".join([f"'{x}'" for x in board]) + "]"

# Evaluate board
query1 = f"evaluate_board({board_str}, Score)."
res1 = list(prolog.query(query1))
print("Evaluation Score:", res1[0]["Score"] if res1 else "No result")

# Run minimax (through best_move)
query2 = f"best_move({board_str}, 4, BestMove, BestScore)."
res2 = list(prolog.query(query2))
print("\nBest Move test:")
if res2:
    print("BestMove:", res2[0]["BestMove"])
    print("BestScore:", res2[0]["BestScore"])
else:
    print("No move found or error in minimax")
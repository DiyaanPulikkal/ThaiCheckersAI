from pyswip import Prolog

# Initialize Prolog
prolog = Prolog()

# Load your Prolog knowledge base file
# Make sure the .pl file is in the same folder or give a full path
prolog.consult("kb2_2.pl")

# Example: set up a board (64 cells)
board = [
    'e','e','e','e','e','e','e','e',
    'e','e','e','e','e','e','e','e',
    'e','e','e','e','e','e','e','e',
    'e','e','e','e','b','e','e','e',
    'e','e','e','y','e','e','e','e',
    'e','e','e','e','e','e','e','e',
    'e','e','e','e','e','e','e','e',
    'e','e','e','e','e','e','e','e'
]

# Player can be either 'AI' or 'Player'
player = 'Player'

# Convert Python list to a proper Prolog list string
board_str = "[" + ",".join([f"'{x}'" for x in board]) + "]"

# Build the query string
query = f"legal_moves('{player}', {board_str}, Moves)."

# Execute the query
try:
    results = list(prolog.query(query))
    if results:
        print(f"Legal moves for {player}:")
        for sol in results:
            moves = sol["Moves"]
            for move in moves:
                print(move)
    else:
        print("No legal moves found.")
except Exception as e:
    print("Error running query:", e)

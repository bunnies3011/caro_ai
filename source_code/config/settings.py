BOARD_ROWS = 15
BOARD_COLS = 15
WIN_LENGTH = 4
DEFAULT_DEPTH = 4
MIN_BOARD_SIZE = 9

EMPTY = "."
PLAYER_X = "X"
PLAYER_O = "O"

# Search parameters
# ADJACENT_RADIUS: how many cells away from existing pieces to consider as candidates.
#   radius=1 → up to  8 neighbours per piece  (standard, fast)
#   radius=2 → up to 24 neighbours per piece  (wider search, slower)
ADJACENT_RADIUS = 1

# MAX_CANDIDATES: cap on how many candidate moves each node considers.
# This limits the branching factor so higher depths stay playable:
#
#   ADJACENT_RADIUS=1 → ~8–16 candidates  → MAX_CANDIDATES=12 is a mild trim
#   ADJACENT_RADIUS=2 → ~24 candidates    → MAX_CANDIDATES=12 cuts half the moves
#
# Candidates are sorted closest-to-center first, so the cap keeps the most
# central (highest-priority) moves and drops the peripheral ones.
#
# Rough depth=4 node counts (Minimax worst-case):
#   MAX_CANDIDATES=8  →  8^4 =   4,096  nodes  (very fast, may miss edge moves)
#   MAX_CANDIDATES=12 → 12^4 =  20,736  nodes  (good balance, ~1–2s per move)
#   MAX_CANDIDATES=16 → 16^4 =  65,536  nodes  (slower, ~5–8s per move)
#   MAX_CANDIDATES=0  → no limit         (hangs at depth>=4 with radius=2)
MAX_CANDIDATES = 12

# TIME_BUDGET: time limit (in seconds) for iterative deepening search.
# Used by advanced agents (e.g., AlphaBeta with iterative deepening).
# The agent will search progressively deeper until time runs out.
#   0 or None → no time limit, use fixed depth only
#   5.0       → search for up to 5 seconds
TIME_BUDGET = 5.0

SCREEN_WIDTH = 960
SCREEN_HEIGHT = 720
CELL_SIZE = 42
BOARD_MARGIN = 36
SIDEBAR_WIDTH = 260
FPS = 60


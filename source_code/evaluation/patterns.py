WIN_SCORE = 1_000_000
FOUR = WIN_SCORE

# With WIN_LENGTH=4, an open-3 is nearly a guaranteed win (opponent can only block
# one end). Score it close to a win to force the AI to treat it as critical.
THREE_OPEN = 100_000   # Was 10,000 — open-3 with 4-in-a-row ≈ forced win
THREE_BLOCKED = 10_000  # Was 1,000 — with WIN_LENGTH=4, a blocked-3 is 1 move from win
                        # (opponent extends the open end → 4-in-a-row). Must be treated
                        # as near-critical, just below THREE_OPEN (100,000).
TWO_OPEN = 200         # Was 100 — open-2 easily becomes open-3
TWO_BLOCKED = 20
ONE_OPEN = 3

# Defensive multiplier: opponent threats are weighted heavier than own threats.
# This forces the AI to block before building its own attack.
# opp open-3 = 100,000 * 1.5 = 150,000 > own open-3 (100,000) → must block first.
DEFENSE_MULTIPLIER = 2

CENTER_BONUS = 0  # Removed — move ordering already prefers center via get_adjacent_moves.
                  # Adding center bonus to eval creates noise that masks threat detection.


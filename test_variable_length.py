from wordle_solver import feedback, WordleSolver

# Feedback should work for different word lengths.
assert feedback("CAT", "CAR") == "GG_"
assert feedback("PLANE", "CRANE") == "__GGG"
assert feedback("STONES", "STONE_") == "GGGGG_"

# Duplicate-letter handling.
assert feedback("APPLE", "ALLEY") == "G__YY"

# Unequal lengths should be rejected.
try:
    feedback("CAT", "CATS")
    raise AssertionError("Expected ValueError for unequal lengths")
except ValueError:
    pass

# The solver should initialize position-dependent state dynamically.
solver = WordleSolver(["CAT", "CAR", "BAR"])
assert len(solver.knowns) == 3
assert len(solver.incorrect[0]) == 3

print("Basic variable-length tests passed.")
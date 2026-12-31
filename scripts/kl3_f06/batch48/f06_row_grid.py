"""Vector programs cover eight rows per program, in either one or two waves."""
ROWS_PER_PROGRAM = 8


def vector_grid(rows):
    if type(rows) is not int or rows <= 0:
        raise ValueError("Positive, concrete vector extent required")
    return (rows + ROWS_PER_PROGRAM - 1) // ROWS_PER_PROGRAM


"""Play one Connect-4 game and print machine-readable result lines.

`benchmark.conf` points `run_benchmark.py` at this script, so one harness run is exactly
one game.  `ConnectFour.py` only prints `Player 2: ab4 wins!`, which cannot be turned
into a win rate per `c` value, and it dumps a whole MCTS tree for every move.  This
wrapper forwards every flag it is given to `ConnectFour.py`, then prints one short block:

    RESULT mcts          # or "ab" when the alpha-beta agent won, or "tie"
    SAMPLES 500          # root visit count on the first move
    V0 62                # times column 0 was sampled at the root...
    V1 6                 # ...through V6, which is what MCTS question 1 asks for
    TOP 2                # column with the most visits (= the move MCTS chose)
    TOPSHARE 0.605       # TOP / SAMPLES

The first move is used because `get_mcts_move` rebuilds the tree on every move, so only
move 1 is the same position across runs.  With the MCTS player going first that position
is always the empty board; when it goes second it is whatever alpha-beta opened with,
which is deterministic for a fixed depth, so the counts stay comparable across `c`.

Usage (benchmark.conf does this for you):

    uv run python one_game.py mcts ab -p1 500:0.5 -p2 4 -n 1 --no-gui -a -d 0

A failed game prints nothing on stdout and exits 1, so the harness records an `error`
instead of a plausible-looking result.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLUMNS = 7
PLAYER_TYPES = {"ab", "random", "human", "mcts", "expmax"}

WIN_LINE = re.compile(r"^Player (\d): .+ wins!$", re.MULTILINE)
TIE_LINE = re.compile(r"^Game ends in a tie!$", re.MULTILINE)
ROOT_BLOCK = re.compile(
    r"Total Node visits and wins:[^\n]*\nChildren:[^\n]*\n((?:[ \t]+\d : [^\n]*\n)+)"
)
VISIT = re.compile(r"^[ \t]+(\d) : (\d+)", re.MULTILINE)


def mcts_seat(argv: list[str]) -> int | None:
    """Return the MCTS player's number (1 or 2) from the positional arguments."""
    seats = [token for token in argv if token in PLAYER_TYPES][:2]
    if "mcts" not in seats:
        return None
    return seats.index("mcts") + 1


def first_root_visits(output: str) -> list[int] | None:
    """Return the root child visit counts printed for the first move, if there was one."""
    block = ROOT_BLOCK.search(output)
    if block is None:
        return None
    visits = {int(column): int(count) for column, count in VISIT.findall(block.group(1))}
    return [visits.get(column, 0) for column in range(COLUMNS)]


def report(output: str, seat: int | None) -> bool:
    """Print the result block for one game; False when the game produced no verdict."""
    visits = first_root_visits(output)
    winner = WIN_LINE.search(output)

    if TIE_LINE.search(output):
        print("RESULT tie")
    elif winner is not None:
        print("RESULT mcts" if seat == int(winner.group(1)) else "RESULT ab")
    else:
        return False

    if visits is not None:
        samples = sum(visits)
        top = max(range(COLUMNS), key=lambda column: visits[column])
        print(f"SAMPLES {samples}")
        for column, count in enumerate(visits):
            print(f"V{column} {count}")
        print(f"TOP {top}")
        print(f"TOPSHARE {(visits[top] / samples) if samples else 0.0:.4f}")
    return True


def main(argv: list[str]) -> int:
    """Run one game in a subprocess and print its result block."""
    if not argv:
        print("usage: one_game.py <ConnectFour.py arguments...>", file=sys.stderr)
        return 2

    command = [sys.executable, str(HERE / "ConnectFour.py"), *argv]
    completed = subprocess.run(command, cwd=HERE, capture_output=True, text=True)
    output = completed.stdout + completed.stderr

    if not report(output, mcts_seat(argv)):
        sys.stderr.write(output[-2000:])
        print("one_game.py: no result found in the game output", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

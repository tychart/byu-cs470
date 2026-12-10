import math
import random


def ucb(c: float, N: int, r: float, n: int) -> float:
    return r / n + c * math.sqrt(math.log(N) / n)


def bandet_solve() -> None:
    n_list: list[int] = [119, 178, 158, 79, 79, 193, 117]
    r_list: list[int] = [476, 890, 790, 79, 237, 1737, 351]

    N: int = sum(n_list)
    c = 1000

    for i in range(len(n_list)):
        answer: float = ucb(c=c, N=N, r=r_list[i], n=n_list[i])

        print(f"{answer:.5f}")


# Just an ai generated represntation of the given tree
class MCTSNode:
    def __init__(
        self,
        name: str,
        n: int = 0,
        r: float = 0.0,
        parent: "MCTSNode | None" = None,
    ) -> None:
        self.name = name
        self.n = n  # Number of visits
        self.r = r  # Total reward (can be negative)
        self.parent: MCTSNode | None = parent
        self.children: list[MCTSNode] = []

    def add_child(self, child_node: "MCTSNode") -> "MCTSNode":
        child_node.parent = self
        self.children.append(child_node)
        return child_node

    def get_total_n(self) -> int:

        if self.parent is None:
            return self.n
        else:
            return self.n + self.parent.get_total_n()

    @property
    def q_value(self) -> float:
        """Average reward (exploitation term used in MCTS)"""
        if self.n == 0:
            return 0.0
        return self.r / self.n

    def __repr__(self) -> str:
        return f"Node({self.name}, n={self.n}, r={self.r})"

    def print_tree(self, level: int = 0) -> None:
        """Helper method to visualize the tree in the console"""
        indent = "    " * level
        print(f"{indent}{self.name}: n={self.n}, r={self.r} (Q={self.q_value:.3f})")
        for child in self.children:
            child.print_tree(level + 1)


def mcts() -> None:

    # --- 1. Instantiate all nodes with their values from the image ---
    A = MCTSNode(name="A", n=610, r=529)
    B = MCTSNode(name="B", n=377, r=285)
    C = MCTSNode(name="C", n=233, r=244)
    D = MCTSNode(name="D", n=206, r=153)
    E = MCTSNode(name="E", n=171, r=132)
    F = MCTSNode(name="F", n=59, r=41)
    G = MCTSNode(name="G", n=174, r=203)
    H = MCTSNode(name="H", n=60, r=-26)
    I = MCTSNode(name="I", n=146, r=179)  # noqa: E741  # node letter from the assignment figure
    J = MCTSNode(name="J", n=39, r=23)
    K = MCTSNode(name="K", n=20, r=18)
    L = MCTSNode(name="L", n=75, r=88)
    M = MCTSNode(name="M", n=99, r=115)

    # --- 2. Build the tree structure by linking parents to children ---
    # Level 1
    A.add_child(child_node=B)
    A.add_child(child_node=C)

    # Level 2
    B.add_child(child_node=D)
    B.add_child(child_node=E)
    C.add_child(child_node=F)
    C.add_child(child_node=G)

    # Level 3
    D.add_child(child_node=H)
    D.add_child(child_node=I)
    F.add_child(child_node=J)
    F.add_child(child_node=K)
    G.add_child(child_node=L)
    G.add_child(child_node=M)
    # -----------------------------------

    c = 1

    curr_node: MCTSNode = A

    while True:
        if len(curr_node.children) <= 0:
            break

        max_ucb_val: float = 0
        max_ucb_val_child: MCTSNode = curr_node.children[0]

        N: int = curr_node.n

        print(f"curr_node={curr_node.name}")

        for curr_child in curr_node.children:
            curr_ucb_val = ucb(c, N, curr_child.r, curr_child.n)

            if curr_ucb_val > max_ucb_val:
                max_ucb_val = curr_ucb_val
                max_ucb_val_child = curr_child

            print(f"curr_child={curr_child.name} ucb value = {curr_ucb_val}")

        curr_node = max_ucb_val_child

    # A.print_tree()


# Quick AI generated tic tac toe board
class TicTacToe:
    # Board indices:
    # 0 | 1 | 2
    # ---------
    # 3 | 4 | 5
    # ---------
    # 6 | 7 | 8
    WIN_LINES = [
        (0, 1, 2),
        (3, 4, 5),
        (6, 7, 8),  # rows
        (0, 3, 6),
        (1, 4, 7),
        (2, 5, 8),  # cols
        (0, 4, 8),
        (2, 4, 6),  # diagonals
    ]

    def __init__(self) -> None:
        # 0 = empty, 1 = Player 1 (first), -1 = Player 2 (second)
        self.board: list[int] = [0] * 9
        self.current_player: int = 1

    def get_valid_moves(self) -> list[int]:
        return [i for i, val in enumerate(self.board) if val == 0]

    def make_move(self, square: int) -> None:
        if self.board[square] != 0:
            raise ValueError(f"Square {square} is already occupied.")
        self.board[square] = self.current_player
        self.current_player *= -1

    def check_winner(self) -> int | None:
        """
        Returns:
             1 if Player 1 wins
            -1 if Player 2 wins
             0 if Tie
            None if game is still in progress
        """
        for a, b, c in self.WIN_LINES:
            total = self.board[a] + self.board[b] + self.board[c]
            if total == 3:
                return 1
            if total == -3:
                return -1

        if 0 not in self.board:
            return 0  # Tie

        return None  # Still playing

    def clone(self) -> "TicTacToe":
        new_game = TicTacToe()
        new_game.board = self.board[:]  # Shallow slice copies all 9 ints
        new_game.current_player = self.current_player
        return new_game


def rollout_game(game: TicTacToe) -> int:
    """
    Return 1 if player 1 wins, -1 if player 2 wins or 0 if is a draw
    """

    while game.check_winner() is None:
        moves: list[int] = game.get_valid_moves()
        random.shuffle(x=moves)
        move: int = moves[0]

        game.make_move(square=move)

    winner: int | None = game.check_winner()

    if winner is None:
        raise ValueError("Error, somehow the while loop ended yet the check_winner is still none")

    return winner


def tic_tac_toe() -> None:

    itterations = 1000000

    games_won_corner: list[int] = []
    games_won_middle: list[int] = []
    games_won_edge: list[int] = []

    # Go in Corner
    game = TicTacToe()
    game.make_move(square=0)

    for _ in range(itterations):
        games_won_corner.append(rollout_game(game=game.clone()))

    # Go in Middle
    game = TicTacToe()
    game.make_move(square=4)

    for _ in range(itterations):
        games_won_middle.append(rollout_game(game=game.clone()))

    # Go on Edge
    game = TicTacToe()
    game.make_move(square=1)

    for _ in range(itterations):
        games_won_edge.append(rollout_game(game=game.clone()))

    print(f"Corner Evaluation: {sum(games_won_corner) / len(games_won_corner)}")
    print(f"Middle Evaluation: {sum(games_won_middle) / len(games_won_middle)}")
    print(f"Edge Evaluation: {sum(games_won_edge) / len(games_won_edge)}")


# mcts()
tic_tac_toe()

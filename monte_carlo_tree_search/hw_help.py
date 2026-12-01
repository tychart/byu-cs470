import math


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
    def __init__(self, name, n=0, r=0.0, parent=None):
        self.name = name
        self.n = n  # Number of visits
        self.r = r  # Total reward (can be negative)
        self.parent: MCTSNode | None = parent
        self.children: list[MCTSNode] = []

    def add_child(self, child_node):
        child_node.parent = self
        self.children.append(child_node)
        return child_node

    def get_total_n(self) -> int:

        if self.parent is None:
            return self.n
        else:
            return self.n + self.parent.get_total_n()

    @property
    def q_value(self):
        """Average reward (exploitation term used in MCTS)"""
        if self.n == 0:
            return 0.0
        return self.r / self.n

    def __repr__(self):
        return f"Node({self.name}, n={self.n}, r={self.r})"

    def print_tree(self, level=0):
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
    I = MCTSNode(name="I", n=146, r=179)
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

    c = 10

    curr_node: MCTSNode = A

    while True:
        if len(curr_node.children) <= 0:
            break

        max_ucb_val: float = 0
        max_ucb_val_child: MCTSNode = curr_node.children[0]

        print(f"curr_node={curr_node.name}")

        for curr_child in curr_node.children:
            N: int = curr_child.get_total_n()
            curr_ucb_val = ucb(c, N, curr_child.r, curr_child.n)

            if curr_ucb_val > max_ucb_val:
                max_ucb_val = curr_ucb_val
                max_ucb_val_child = curr_child

            print(f"curr_child={curr_child.name} ucb value = {curr_ucb_val}")

        curr_node = max_ucb_val_child

    # curr_node.print_tree()


mcts()

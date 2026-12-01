import math


def ucb(c: float, N: float, r: float, n: float) -> float:
    return r / n + c * math.sqrt(math.log(N) / n)


def bandet_solve() -> None:
    n_list: list[int] = [119, 178, 158, 79, 79, 193, 117]
    r_list: list[int] = [476, 890, 790, 79, 237, 1737, 351]

    N: int = sum(n_list)
    c = 1000

    for i in range(len(n_list)):
        answer: float = ucb(c=c, N=N, r=r_list[i], n=n_list[i])

        print(f"{answer:.5f}")

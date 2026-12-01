import math

# n = 158
# r = 790

n_list: list[int] = [119, 178, 158, 79, 79, 193, 117]
r_list: list[int] = [476, 890, 790, 79, 237, 1737, 351]

N: int = sum(n_list)
c = 1

for i in range(len(n_list)):
    answer: float = r_list[i] / n_list[i] + c * math.sqrt(math.log(N) / n_list[i])

    print(answer)

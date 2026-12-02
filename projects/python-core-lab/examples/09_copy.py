"""Copy, hash và quản lý bộ nhớ — ví dụ chạy độc lập."""
from copy import deepcopy
original = [[1], [2]]
shallow = original.copy()
deep = deepcopy(original)
original[0].append(9)
print(shallow)  # [[1, 9], [2]]
print(deep)  # [[1], [2]]
grid = [[0] * 2 for _ in range(3)]
grid[0][0] = 1
print(grid)  # [[1, 0], [0, 0], [0, 0]]

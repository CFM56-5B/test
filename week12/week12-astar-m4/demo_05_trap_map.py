"""任务 3：复现 w=5.0 夸大启发式走出非最优路径"""
from planners_core import AStarPlanner, DijkstraPlanner, GridMap

# 陷阱地图：上排直路被 5 格高代价沼泽 ^ 截断，
# 下方是一条全平地（cost=1）的绕行通道。
TRAP_MAP = [
    "S....^^^^^....G",
    "..............",
    "..............",
]

def main():
    gmap = GridMap(TRAP_MAP)
    start, goal = (0, 0), (0, 14)

    for p in [DijkstraPlanner(),
              AStarPlanner(weight=1.0, name="A*(w=1.0)"),
              AStarPlanner(weight=5.0, name="A*(w=5.0)")]:
        res = p.plan(gmap, start, goal)
        print(f"{res.algorithm:12s} cost={res.cost:5.1f} steps={res.steps:2d} expanded={res.expanded_count}")
        print(gmap.render(res.visited_order, res.path, start, goal))
        print()

if __name__ == "__main__":
    main()
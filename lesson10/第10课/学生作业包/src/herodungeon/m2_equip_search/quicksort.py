"""M2 lesson 9: quicksort for equipment.

Implement ``quicksort_by`` yourself. Do not call ``sorted()``, ``list.sort()``
or any library sort.

Requirements:

* return a **new** list; never modify ``items``;
* ascending by ``key(item)``; ``descending=True`` gives the reverse order;
* pick the pivot with a rule that does **not** degrade on already-sorted input
  (median-of-three recommended: the median of ``low`` / ``mid`` / ``high``),
  and write your pivot rule in this docstring;
* quicksort is not stable; equal keys may come out in any order.

Events (``source=SOURCE``), one round of partitioning emits, in this order:

* ``partition``    the range being split (e.g. ``low``, ``high``, ``depth``)
* ``pivot``        the chosen pivot (e.g. ``pivot_index``, ``pivot_key``)
* ``compare``      every element compared against the pivot
* ``swap``         every exchange of two different positions
* ``place_pivot``  where the pivot finally lands

Pivot rule: 三数取中。取区间 ``low``、``mid = (low + high) // 2``、``high``
三个位置上的元素，按 ``key`` 比较后取中位数作为枢轴，并把该枢轴换到
``low`` 位置，然后以 ``low`` 为枢轴位置进行划分。这样在已经排好序的输入上
枢轴接近中间值，划分不会退化成每次只减少一个元素
"""

from __future__ import annotations

from typing import Any, Callable, Sequence, TypeVar

from herodungeon.core.events import EventRecorder

T = TypeVar("T")
SOURCE = "m2.quicksort"


def quicksort_by(
    items: Sequence[T],
    key: Callable[[T], Any],
    recorder: EventRecorder | None = None,
    descending: bool = False,
) -> list[T]:
    """Return a new list sorted by ``key`` using quicksort."""
    if recorder is None:
        recorder = EventRecorder()

    arr = list(items)  # 复制一份，不改原列表

    def less(a: Any, b: Any) -> bool:
        """根据 descending 决定比较方向。"""
        if descending:
            return a > b
        return a < b

    def median_of_three(low: int, high: int) -> int:
        """返回 low / mid / high 三个位置中，按 key 比较为中位数的位置。"""
        mid = (low + high) // 2
        a, b, c = low, mid, high
        ka, kb, kc = key(arr[a]), key(arr[b]), key(arr[c])

        # 用 less 比较，保证与排序方向一致
        if less(ka, kb):
            if less(kb, kc):
                return b
            elif less(ka, kc):
                return c
            else:
                return a
        else:
            if less(ka, kc):
                return a
            elif less(kb, kc):
                return c
            else:
                return b

    def partition(low: int, high: int, depth: int) -> int:
        """对 arr[low..high] 做划分，返回枢轴最终位置。"""
        recorder.emit(
            "partition", SOURCE, low=low, high=high, depth=depth
        )

        pivot_index = median_of_three(low, high)
        pivot_key = key(arr[pivot_index])

        # 把枢轴换到 low 位置
        if pivot_index != low:
            arr[low], arr[pivot_index] = arr[pivot_index], arr[low]
            recorder.emit(
                "swap",
                SOURCE,
                i=low,
                j=pivot_index,
            )
            pivot_index = low

        recorder.emit(
            "pivot",
            SOURCE,
            pivot_index=pivot_index,
            pivot_key=pivot_key,
        )

        i = low + 1
        j = high

        while True:
            while i <= j:
                recorder.emit(
                    "compare",
                    SOURCE,
                    i=i,
                    pivot_index=pivot_index,
                    value=key(arr[i]),
                    pivot_key=pivot_key,
                )
                if less(pivot_key, key(arr[i])):
                    break
                i += 1

            while i <= j:
                recorder.emit(
                    "compare",
                    SOURCE,
                    i=j,
                    pivot_index=pivot_index,
                    value=key(arr[j]),
                    pivot_key=pivot_key,
                )
                if less(key(arr[j]), pivot_key):
                    break
                j -= 1

            if i >= j:
                break

            arr[i], arr[j] = arr[j], arr[i]
            recorder.emit("swap", SOURCE, i=i, j=j)
            i += 1
            j -= 1

        # 枢轴归位到 j
        arr[low], arr[j] = arr[j], arr[low]
        if low != j:
            recorder.emit("swap", SOURCE, i=low, j=j)

        recorder.emit(
            "place_pivot",
            SOURCE,
            pivot_index=j,
            pivot_key=pivot_key,
        )
        return j

    def quicksort(low: int, high: int, depth: int = 0) -> None:
        if low >= high:
            return
        p = partition(low, high, depth)
        quicksort(low, p - 1, depth + 1)
        quicksort(p + 1, high, depth + 1)

    if arr:
        quicksort(0, len(arr) - 1, 0)

    return arr
    # raise NotImplementedError("implement quicksort_by")

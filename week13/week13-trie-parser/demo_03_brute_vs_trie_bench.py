"""动手 3：暴力前缀扫描 O(N·L) vs Trie O(L+K) 性能压测"""
import time
from parser_core import Trie


def brute_autocomplete(vocab, prefix, limit=5):
    p = prefix.lower()
    out = []
    for w in vocab:
        if w.lower().startswith(p):
            out.append(w)
            if len(out) >= limit:
                break
    return out


def main():
    print("| 词表规模 | 暴力扫描 500 次 (ms) | Trie 查询 500 次 (ms) | 加速比 |")
    print("| --- | --- | --- | --- |")
    for n in [1000, 5000, 10000]:
        vocab = [f"cmd_{i:05d}_item" for i in range(n)] + ["use red potion", "use blue potion", "use key"]
        trie = Trie()
        for w in vocab:
            trie.insert(w)

        t0 = time.perf_counter()
        for _ in range(500):
            brute_autocomplete(vocab, "use", 5)
        t_brute = (time.perf_counter() - t0) * 1000

        t1 = time.perf_counter()
        for _ in range(500):
            trie.autocomplete("use", 5)
        t_trie = (time.perf_counter() - t1) * 1000

        speedup = t_brute / max(t_trie, 1e-6)
        print(f"| {n:<8d} | {t_brute:<20.3f} | {t_trie:<21.3f} | {speedup:.1f}x |")

    print("-" * 68)
    print("复杂度分析:")
    print("  暴力 startswith 遍历: O(N·L)  N=词表规模, L=前缀长度")
    print("  Trie 前缀下降 + DFS:  O(L+K)  K=返回候选数（本例≤5）")
    print("  → 暴力耗时随 N 线性增长；Trie 与 N 无关，只跟 L、K 有关")


if __name__ == "__main__":
    main()
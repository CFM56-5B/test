"""HeroDungeon M5 玩家指令解析核心模块（零依赖，仅使用 Python 标准库）"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class Command:
    raw_text: str
    action: str
    target: str = ""
    priority: int = 1
    valid: bool = True
    suggestions: List[str] = field(default_factory=list)


class TrieNode:
    def __init__(self):
        self.children: Dict[str, "TrieNode"] = {}
        self.is_end: bool = False
        self.word: Optional[str] = None


class Trie:
    """前缀树：O(L) 插入、前缀判断与 Top-K 自动补全"""

    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word.strip().lower():
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.is_end = True
        node.word = word.strip()

    def _find_node(self, prefix: str) -> Optional[TrieNode]:
        node = self.root
        for ch in prefix.strip().lower():
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node

    def starts_with(self, prefix: str) -> bool:
        return self._find_node(prefix) is not None

    def autocomplete(self, prefix: str, limit: int = 5) -> List[str]:
        start_node = self._find_node(prefix)
        if start_node is None:
            return []
        results: List[str] = []

        def dfs(curr: TrieNode):
            if len(results) >= limit:
                return
            if curr.is_end and curr.word is not None:
                results.append(curr.word)
            for ch in sorted(curr.children.keys()):
                dfs(curr.children[ch])
                if len(results) >= limit:
                    return

        dfs(start_node)
        return results


class CommandRegistry:
    """哈希表指令注册表：关键字 -> (action, priority)"""

    def __init__(self):
        self._table: Dict[str, Tuple[str, int]] = {}

    def register(self, keyword: str, action: str, priority: int = 1) -> None:
        self._table[keyword.strip().lower()] = (action, priority)

    def lookup(self, keyword: str) -> Optional[Tuple[str, int]]:
        return self._table.get(keyword.strip().lower())

    @property
    def keywords(self) -> List[str]:
        return list(self._table.keys())

    def longest_prefix_match(self, text: str) -> Optional[Tuple[str, str, int]]:
        """在已注册关键字中找 text 的最长前缀，返回 (keyword, action, priority)。"""
        lowered = text.lower()
        best = None
        for kw in self._table:
            if lowered.startswith(kw) and (best is None or len(kw) > len(best)):
                best = kw
        if best is None:
            return None
        action, prio = self._table[best]
        return best, action, prio


class CommandParser:
    """统一指令解析器：整合哈希注册表 + Trie 自动补全"""

    PUNCT = "，。！？,.!?;；"

    def __init__(self, registry: CommandRegistry, trie: Trie):
        self.registry = registry
        self.trie = trie

    def normalize(self, text: str) -> str:
        cleaned = text.strip()
        for ch in self.PUNCT:
            cleaned = cleaned.replace(ch, " ")
        return " ".join(cleaned.split())

    def parse(self, raw_text: str) -> Command:
        norm = self.normalize(raw_text)
        if not norm:
            return Command(raw_text=raw_text, action="invalid", valid=False)

        # 1) 英文/空格分词：首词精确查哈希表
        parts = norm.split(" ", 1)
        hit = self.registry.lookup(parts[0])
        if hit:
            action, prio = hit
            target = parts[1] if len(parts) > 1 else ""
            return Command(raw_text=raw_text, action=action, target=target,
                           priority=prio, valid=True)

        # 2) 中文无空格/混合：最长关键字前缀匹配
        best = self.registry.longest_prefix_match(norm)
        if best:
            kw, action, prio = best
            target = norm[len(kw):].strip()
            return Command(raw_text=raw_text, action=action, target=target,
                           priority=prio, valid=True)

        # 3) 未命中：Trie 给补全建议（取前 2 字符作前缀，中英文通用）
        suggestions = self.trie.autocomplete(norm[:2], limit=5)
        return Command(raw_text=raw_text, action="unknown",
                       valid=False, suggestions=suggestions)


class GreedyScheduler:
    """贪心多指令调度器：按优先级从高到低依次执行"""

    @staticmethod
    def schedule(commands: List[Command]) -> List[Command]:
        valid_cmds = [c for c in commands if c.valid]
        return sorted(valid_cmds, key=lambda c: c.priority, reverse=True)


def build_default_parser() -> CommandParser:
    reg = CommandRegistry()
    templates = [
        ("使用", "use_item", 10), ("use", "use_item", 10), ("喝下", "use_item", 10),
        ("捡起", "pickup", 7), ("pickup", "pickup", 7),
        ("打开", "open", 6), ("open", "open", 6),
        ("攻击", "attack", 5), ("attack", "attack", 5),
        ("移动", "move", 3), ("go", "move", 3),
        ("逃跑", "flee", 9), ("flee", "flee", 9),
        ("防御", "defend", 8), ("defend", "defend", 8),
        ("施法", "cast", 6), ("cast", "cast", 6),
        ("投掷", "throw", 5), ("throw", "throw", 5),
        ("查看", "inspect", 2), ("inspect", "inspect", 2),
        ("等待", "wait", 1), ("wait", "wait", 1),
    ]
    for kw, act, prio in templates:
        reg.register(kw, act, prio)

    trie = Trie()
    vocab = [
        # 中文
        "打开宝箱", "打开木门", "打开铁门", "打击怪物",
        "使用红色药水", "使用蓝色药水", "使用铜钥匙",
        "攻击史莱姆", "攻击骷髅兵", "捡起金币", "捡起钥匙",
        "逃跑地牢", "防御攻击", "施放火球", "投掷飞刀",
        "查看背包", "等待一回合",
        # 英文
        "use red potion", "use blue potion", "use key",
        "open chest", "open door", "attack slime", "go north",
        "flee dungeon", "defend attack", "cast fireball",
        "throw knife", "inspect bag", "wait turn",
    ]
    for w in vocab:
        trie.insert(w)
    return CommandParser(reg, trie)
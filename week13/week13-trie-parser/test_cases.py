"""第 13 周测试指令集：≥20 条中英文有效 + 无效用例"""
from parser_core import build_default_parser

VALID_CASES = [
    # ---- 中文（12 条）----
    ("打开宝箱",          "open",     "宝箱"),
    ("打开木门",          "open",     "木门"),
    ("使用红色药水",      "use_item", "红色药水"),
    ("使用蓝色药水",      "use_item", "蓝色药水"),
    ("攻击史莱姆",        "attack",   "史莱姆"),
    ("攻击骷髅兵",        "attack",   "骷髅兵"),
    ("捡起钥匙",          "pickup",   "钥匙"),
    ("捡起金币",          "pickup",   "金币"),
    ("逃跑",              "flee",     ""),
    ("防御攻击",          "defend",   "攻击"),
    ("施法火球",          "cast",     "火球"),
    ("查看背包",          "inspect",  "背包"),
    # ---- 英文（12 条）----
    ("use red potion",    "use_item", "red potion"),
    ("use blue potion",   "use_item", "blue potion"),
    ("use key",           "use_item", "key"),
    ("open chest",        "open",     "chest"),
    ("open door",         "open",     "door"),
    ("attack slime",      "attack",   "slime"),
    ("attack skeleton",   "attack",   "skeleton"),
    ("pickup gold",       "pickup",   "gold"),
    ("go north",          "move",     "north"),
    ("flee dungeon",      "flee",     "dungeon"),
    ("cast fireball",     "cast",     "fireball"),
    ("wait turn",         "wait",     "turn"),
]

INVALID_CASES = ["", "   ", "飞向月球", "dance wildly", "xyz_none"]
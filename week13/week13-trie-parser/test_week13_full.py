"""第 13 周完整自测：原 6 项检查 + 24 条测试指令集"""
from parser_core import GreedyScheduler, build_default_parser
from test_cases import VALID_CASES, INVALID_CASES


def run_checks():
    parser = build_default_parser()
    checks = []

    # ---- 原 6 项核心检查 ----
    valid_cases = ["打开宝箱", "使用红色药水", "攻击史莱姆", "use red potion", "open chest"]
    invalid_cases = ["", "   ", "飞向月球"]
    checks.append(("1. 5 条中英文有效指令全部解析成功",
                   all(parser.parse(t).valid for t in valid_cases)))
    checks.append(("2. 3 条无效/空白输入安全返回 valid=False",
                   all(not parser.parse(t).valid for t in invalid_cases)))
    cands_cn = parser.trie.autocomplete("打", limit=5)
    cands_en = parser.trie.autocomplete("use", limit=5)
    checks.append(("3. 中文前缀 '打' 自动补全返回候选",
                   len(cands_cn) >= 2 and "打开宝箱" in cands_cn))
    checks.append(("4. 英文前缀 'use' 自动补全返回候选",
                   len(cands_en) >= 2 and "use red potion" in cands_en))
    checks.append(("5. 不存在的前缀安全返回空列表",
                   parser.trie.autocomplete("xyz_none") == []))
    cmds = [parser.parse(t) for t in ["攻击史莱姆", "使用红色药水", "打开宝箱"]]
    ordered = GreedyScheduler.schedule(cmds)
    checks.append(("6. 贪心调度将高优先级 '使用红色药水' 排在首位",
                   ordered[0].action == "use_item"))

    # ---- 测试指令集：24 条有效 ----
    valid_fail = []
    for text, exp_action, exp_target in VALID_CASES:
        cmd = parser.parse(text)
        if not (cmd.valid and cmd.action == exp_action and cmd.target == exp_target):
            valid_fail.append((text, cmd))
    checks.append((f"7. {len(VALID_CASES)} 条中英文测试指令全部正确解析",
                   len(valid_fail) == 0))

    # ---- 测试指令集：5 条无效 ----
    invalid_fail = [t for t in INVALID_CASES if parser.parse(t).valid]
    checks.append((f"8. {len(INVALID_CASES)} 条无效指令安全返回 valid=False",
                   len(invalid_fail) == 0))

    # ---- 前缀补全 Top-5 覆盖 ----
    prefix_ok = all(len(parser.trie.autocomplete(p, 5)) >= 1 for p in ["打", "使", "use", "open"])
    checks.append(("9. 前缀 '打'/'使'/'use'/'open' 均返回 Top-5 候选", prefix_ok))

    passed = 0
    for title, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {title}")
        if ok:
            passed += 1
        elif title.startswith("7."):
            for text, cmd in valid_fail:
                print(f"    ↳ 失败: '{text}' -> action={cmd.action}, target='{cmd.target}'")
        elif title.startswith("8."):
            print(f"    ↳ 失败: {invalid_fail}")

    print("-" * 60)
    if passed == len(checks):
        print(f"ALL {passed} CHECKS PASSED! Ready for Week 13 Check.")
    else:
        raise SystemExit(f"{len(checks) - passed} check(s) failed.")


if __name__ == "__main__":
    run_checks()
"""动手 4：贪心多指令调度器 + 不可执行原因解释"""
from parser_core import GreedyScheduler, build_default_parser


def main():
    parser = build_default_parser()
    raw_inputs = ["攻击史莱姆", "打开宝箱", "捡起钥匙", "使用红色药水", "飞向月球", ""]
    cmds = [parser.parse(t) for t in raw_inputs]

    print("原始输入顺序:")
    for c in cmds:
        flag = "✓" if c.valid else "✗"
        print(f"  [{flag}] {c.raw_text!r:20s} action={c.action:10s} prio={c.priority}")

    print("\n贪心调度顺序（高 → 低）:")
    ordered = GreedyScheduler.schedule(cmds)
    for i, c in enumerate(ordered, 1):
        print(f"  {i}. {c.raw_text!r:20s} action={c.action:10s} prio={c.priority}")

    print("\n不可执行指令及原因:")
    for c in cmds:
        if not c.valid:
            reason = "空输入" if not c.raw_text.strip() else "未匹配任何已注册指令模板"
            hint = f"，补全建议={c.suggestions}" if c.suggestions else ""
            print(f"  ✗ {c.raw_text!r:20s} 原因: {reason}{hint}")


if __name__ == "__main__":
    main()
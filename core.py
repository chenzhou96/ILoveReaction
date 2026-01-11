import math

def solve_system(known_vars):
    """
    求解变量系统，根据已知的常数和部分变量值，计算所有变量的值。

    参数:
    known_vars: 字典，必须包含键 'm' 和 'n'（常数），以及部分变量的值。
                变量键为: 'a1', 'a2', 'b1', 'b2', 'c1', 'c2', 'd'。

    返回:
    字典，包含所有变量的值。如果某些变量无法确定，则其值为 None。
    """
    # 提取常数 m 和 n
    m = known_vars.get('m')
    n = known_vars.get('n')
    if m is None or n is None:
        raise ValueError("常数 m 和 n 必须提供")

    # 初始化所有变量
    vars = {'a1': None, 'a2': None, 'b1': None, 'b2': None, 'c1': None, 'c2': None, 'd': None}
    for key in vars:
        if key in known_vars:
            vars[key] = known_vars[key]

    # 定义推导规则
    # 每个规则是: (所需已知变量列表, 目标变量, 计算函数)
    rules = [
        (['a1', 'b1'], 'd', lambda v, m, n: m * v['a1'] / v['b1']),
        (['a2', 'b2'], 'd', lambda v, m, n: n * v['a2'] / v['b2']),
        (['a1', 'd'], 'b1', lambda v, m, n: m * v['a1'] / v['d']),
        (['a2', 'd'], 'b2', lambda v, m, n: n * v['a2'] / v['d']),
        (['b1', 'd'], 'a1', lambda v, m, n: v['d'] * v['b1'] / m),
        (['b2', 'd'], 'a2', lambda v, m, n: v['d'] * v['b2'] / n),
        (['a1', 'a2', 'c1'], 'c2', lambda v, m, n: v['c1'] * (n * v['a2']) / (m * v['a1'])),
        (['a1', 'a2', 'c2'], 'c1', lambda v, m, n: v['c2'] * (m * v['a1']) / (n * v['a2'])),
        (['c1', 'c2', 'a1'], 'a2', lambda v, m, n: v['c2'] * (m * v['a1']) / (n * v['c1'])),
        (['c1', 'c2', 'a2'], 'a1', lambda v, m, n: v['c1'] * (n * v['a2']) / (m * v['c2'])),
        (['b1', 'b2', 'c1'], 'c2', lambda v, m, n: v['c1'] * v['b2'] / v['b1']),
        (['b1', 'b2', 'c2'], 'c1', lambda v, m, n: v['c2'] * v['b1'] / v['b2']),
        (['b1', 'c1', 'c2'], 'b2', lambda v, m, n: v['b1'] * v['c2'] / v['c1']),
        (['b2', 'c1', 'c2'], 'b1', lambda v, m, n: v['b2'] * v['c1'] / v['c2']),
    ]

    # 循环推导直到没有变化或所有变量已知
    changed = True
    while changed:
        changed = False
        for condition_vars, target_var, compute in rules:
            # 检查条件变量是否已知（不为 None）
            if all(vars[var] is not None for var in condition_vars):
                # 检查目标变量是否未知
                if vars[target_var] is None:
                    try:
                        val = compute(vars, m, n)
                    except ZeroDivisionError:
                        # 如果除零，跳过该规则
                        continue
                    vars[target_var] = val
                    changed = True
                else:
                    # 目标变量已知，检查一致性
                    try:
                        val = compute(vars, m, n)
                    except ZeroDivisionError:
                        continue
                    # 使用相对容差比较浮点数
                    if not math.isclose(vars[target_var], val, rel_tol=1e-9):
                        raise ValueError(
                            f"不一致: {target_var} 已知为 {vars[target_var]}, "
                            f"但根据条件 {condition_vars} 计算得到 {val}"
                        )
        # 如果所有变量都已已知，退出循环
        if all(vars[var] is not None for var in vars):
            break

    if vars['d'] is None and vars['a1'] is not None and vars['a2'] is not None:
        vars['d'] = vars['a1'] + vars['a2']
        recursive_vars = vars.copy()
        recursive_vars['m'] = m
        recursive_vars['n'] = n
        return solve_system(recursive_vars)

    return vars


# 测试例子
if __name__ == '__main__':
    # 例1: 已知 m, n, a1, a2, d, c1
    known = {'m': 2, 'n': 3, 'a1': 4, 'a2': 6, 'd': 2, 'c1': 10}
    result = solve_system(known)
    print("例1结果:")
    for k, v in result.items():
        print(f"{k}: {v}")
    # 例2: 已知 m, n, b1, b2, d, c1
    known2 = {'m': 2, 'n': 3, 'b1': 4, 'b2': 9, 'd': 2, 'c1': 10}
    result2 = solve_system(known2)
    print("\n例2结果:")
    for k, v in result2.items():
        print(f"{k}: {v}")
    # 例3: 已知 m, n, a1, a2, b1, b2 (缺少 c 变量)
    known3 = {'m': 2, 'n': 3, 'a1': 4, 'c1': 10, 'c2': 15}
    result3 = solve_system(known3)
    print("\n例3结果:")
    for k, v in result3.items():
        print(f"{k}: {v}")
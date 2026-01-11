import math

class UnitConverter:
    """用于转换单位"""

    MASS_UNITS = {
        'g': 3,
        'kg': 6,
        'mg': 0,
        'ug': -3,
        'ng': -9,
        'pg': -12
    }

    VOLUME_UNITS = {
        'L': 3,
        'mL': 0,
        'uL': -3,
        'nL': -6,
        'pL': -9,
    }

    MOLAR_UNITS = {
        'mol': 6,
        'mmol': 3,
        'umol': 0,
        'nmol': -3,
        'pmol': -6,
    }

    MOLECULAR_UNITS = {
        'Da': 0,
        'kDa': 3,
    }

    MOLAR_CONC_UNITS = { 
        'M': 3,
        'mM': 0,
        'uM': -3,
        'nM': -6,
        'pM': -9,
    }

    MASS_CONC_UNITS = {
        'g/mL': 3,
        'mg/mL': 0,
        'ug/mL': -3,
        'ng/mL': -6,
        'pg/mL': -9,
    }

class Chemical:
    """表示单个化学物质"""
    
    def __init__(self,
                # 必填参数
                unit_coefficient: int,
                # 选填参数(二选一)
                storage_conc_molar: float = None,
                storage_conc_mass: float = None,
                # 选填参数
                name: str = 'Untitled',
                molecular_weight: float =  None,
                storage_conc_volume: float = None,
                final_conc_molar: float = None,
                final_conc_mass: float = None,
                reaction_ratio : float = None,
            ):
        """
        :param unit_coefficient: 单位转换系数
        :param storage_conc_molar: 母液浓度(mmol/L)
        :param storage_conc_mass: 母液浓度(mg/mL)
        :param name: 物质名称
        :param molecular_weight: 分子量(Da)
        :param storage_conc_volume: 母液体积(mL)
        :param final_conc_molar: 实际反应浓度(摩尔浓度, mmol/L)
        :param final_conc_mass: 实际反应浓度(质量浓度, mg/mL)
        :param reaction_ratio: 反应投料比
        """                                  

        # 互斥校验
        if storage_conc_molar is not None and storage_conc_mass is not None:
            raise ValueError("只能提供母液浓度(摩尔浓度或质量浓度)中的一个。")
        if storage_conc_molar is None and storage_conc_mass is None:
            raise ValueError("必须提供母液浓度(摩尔浓度或质量浓度)中的一个。")

        if final_conc_molar is not None and final_conc_mass is not None:
            raise ValueError("只能提供实际反应浓度(摩尔浓度或质量浓度)中的一个。")

        self.unit_coefficient = unit_coefficient
        self.storage_conc_molar = storage_conc_molar
        self.storage_conc_mass = storage_conc_mass
        self.name = name
        self.molecular_weight = molecular_weight
        self.storage_conc_volume = storage_conc_volume
        self.final_conc_molar = final_conc_molar
        self.final_conc_mass = final_conc_mass
        self.reaction_ratio = reaction_ratio

        # 根据 molecular_weight 是否存在决定是否做自动转换
        if molecular_weight is not None:
            if storage_conc_molar is None:
                self.storage_conc_molar = self.conc_mass2molar(storage_conc_mass)
            else:
                self.storage_conc_mass = self.conc_molar2mass(storage_conc_molar)

            if final_conc_molar is None and final_conc_mass is not None:
                self.final_conc_molar = self.conc_mass2molar(final_conc_mass)
            elif final_conc_molar is not None and final_conc_mass is None:
                self.final_conc_mass = self.conc_molar2mass(final_conc_molar)
        
    def conc_mass2molar(self, conc):
        """计算母液摩尔浓度"""
        return (conc / self.molecular_weight) * 1000 # 转换为mmol/L

    def conc_molar2mass(self, conc):
        """计算母液质量浓度"""
        return (conc * self.molecular_weight) / 1000 # 转换为mg/mL
    
    def output_test(self):
        """输出前进行最后的校验和转换"""

        if self.molecular_weight is not None:
            if self.final_conc_mass is not None and  self.final_conc_molar is None:
                self.final_conc_molar = self.conc_mass2molar(self.final_conc_mass)
            if self.final_conc_molar is not None and  self.final_conc_mass is None:
                self.final_conc_mass = self.conc_molar2mass(self.final_conc_molar)


class Reaction:
    """表示一个化学反应"""
    
    def __init__(self,
                # 必填参数
                ration_type: bool, # True为摩尔比，False为质量比
                substrate_main: Chemical,
                substrate_secondary: Chemical,
                # 选填参数
                reaction_volume: float = None,
            ):
        """
        :param ration_type: 反应投料比类型(True为摩尔比, False为质量比)
        :param substrate_main: 主底物
        :param substrate_secondary: 副底物
        :param reaction_volume: 反应体积(mL)
        """                                  
        self.reaction_volume = reaction_volume
        self.ration_type = ration_type
        self.substrate_main = substrate_main
        self.substrate_secondary = substrate_secondary
        self.status = None

        if self.substrate_main.reaction_ratio is None and self.substrate_secondary.reaction_ratio is None:
            self.substrate_main.reaction_ratio = 1

        if ration_type == True:
            if substrate_main.storage_conc_molar == None or substrate_secondary.storage_conc_molar == None:
                raise ValueError("已知数据无法计算")
            else:
                results = self.solve_system({
                    'm': substrate_main.storage_conc_molar,
                    'n': substrate_secondary.storage_conc_molar,
                    'a1': substrate_main.storage_conc_volume,
                    'a2': substrate_secondary.storage_conc_volume,
                    'b1': substrate_main.final_conc_molar,
                    'b2': substrate_secondary.final_conc_molar,
                    'c1': substrate_main.reaction_ratio,
                    'c2': substrate_secondary.reaction_ratio,
                    'd': reaction_volume
                })
                self.substrate_main.storage_conc_volume = results.get('a1')
                self.substrate_secondary.storage_conc_volume = results.get('a2')
                self.substrate_main.final_conc_molar = results.get('b1')
                self.substrate_secondary.final_conc_molar = results.get('b2')
                self.substrate_main.reaction_ratio = results.get('c1')
                self.substrate_secondary.reaction_ratio = results.get('c2')
                self.reaction_volume = results.get('d')
                self.substrate_main.output_test()
                self.substrate_secondary.output_test()
        else:
            if substrate_main.storage_conc_mass == None or substrate_secondary.storage_conc_mass == None:
                raise ValueError("已知数据无法计算")
            else:
                results = self.solve_system({
                    'm': substrate_main.storage_conc_mass,
                    'n': substrate_secondary.storage_conc_mass,
                    'a1': substrate_main.storage_conc_volume,
                    'a2': substrate_secondary.storage_conc_volume,
                    'b1': substrate_main.final_conc_mass,
                    'b2': substrate_secondary.final_conc_mass,
                    'c1': substrate_main.reaction_ratio,
                    'c2': substrate_secondary.reaction_ratio,
                    'd': self.reaction_volume
                })
                self.substrate_main.storage_conc_volume = results.get('a1')
                self.substrate_secondary.storage_conc_volume = results.get('a2')
                self.substrate_main.final_conc_mass = results.get('b1')
                self.substrate_secondary.final_conc_mass = results.get('b2')
                self.substrate_main.reaction_ratio = results.get('c1')
                self.substrate_secondary.reaction_ratio = results.get('c2')
                self.reaction_volume = results.get('d')
                self.substrate_main.output_test()
                self.substrate_secondary.output_test()
            
    def solve_system(self, known_vars):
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
            raise ValueError("母液浓度必须提供!!!")

        # 初始化所有变量
        vars = {'a1': None, 'a2': None, 'b1': None, 'b2': None, 'c1': None, 'c2': None, 'd': None}
        for key in vars:
            if key in known_vars:
                vars[key] = known_vars[key]

        # 定义推导规则
        # 每个规则是: (所需已知变量列表, 实际反应变量, 计算函数)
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
                    # 检查实际反应变量是否未知
                    if vars[target_var] is None:
                        try:
                            val = compute(vars, m, n)
                        except ZeroDivisionError:
                            # 如果除零，跳过该规则
                            continue
                        vars[target_var] = val
                        changed = True
                    else:
                        # 实际反应变量已知，检查一致性
                        try:
                            val = compute(vars, m, n)
                        except ZeroDivisionError:
                            continue
                        # 使用相对容差比较浮点数
                        if not math.isclose(vars[target_var], val, rel_tol=1e-9):
                            raise ValueError(
                                f"当前约束条件无法计算一致的结果!!!"
                                # f"不一致: {target_var} 已知为 {vars[target_var]}, "
                                # f"但根据条件 {condition_vars} 计算得到 {val}"
                            )
            # 如果所有变量都已已知，退出循环
            if all(vars[var] is not None for var in vars):
                break

        if vars['d'] is None and vars['a1'] is not None and vars['a2'] is not None:
            vars['d'] = vars['a1'] + vars['a2']
            recursive_vars = vars.copy()
            recursive_vars['m'] = m
            recursive_vars['n'] = n
            return self.solve_system(recursive_vars)

        return vars
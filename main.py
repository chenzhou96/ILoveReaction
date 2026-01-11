import tkinter as tk
from tkinter import ttk, messagebox
import chemical_config

class ChemicalReactionGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("我爱投反应V1.1 for XWJ GCY LH LSZ")
        self.root.geometry("650x800")

        # 设置窗口图标
        self.set_window_icon()
        
        # 创建主框架
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # 变量存储
        self.setup_variables()
        
        # 创建UI组件
        self.create_widgets(main_frame)

    def set_window_icon(self):
        """设置窗口图标"""
        import os
        icon_path = os.path.join(os.path.dirname(__file__), "icon.ico")
        try:
            # 尝试设置图标（在Windows上.icns可能不被支持，但会尝试）
            self.root.iconbitmap(icon_path)
        except tk.TclError:
            # 如果.icns格式不被支持，尝试其他方式或忽略
            try:
                # 在某些tkinter版本中，可能需要使用photoimage
                img = tk.PhotoImage(file=icon_path)
                self.root.tk.call('wm', 'iconphoto', self.root._w, img)
            except:
                # 如果仍然失败，忽略错误（保持默认图标）
                pass
        except Exception:
            # 忽略所有其他异常
            pass    
        
    def setup_variables(self):
        # 主底物变量
        self.main_name = tk.StringVar(value="主底物")
        self.main_mw = tk.StringVar()
        self.main_mw_unit = tk.StringVar(value="Da")
        self.main_storage_conc = tk.StringVar()
        self.main_storage_unit = tk.StringVar(value="mg/mL")
        self.main_final_conc = tk.StringVar()
        self.main_final_unit = tk.StringVar(value="mg/mL")
        self.main_reaction_ratio = tk.StringVar(value="1")
        self.main_storage_volume = tk.StringVar()
        self.main_storage_volume_unit = tk.StringVar(value="mL")
        
        # 副底物变量
        self.secondary_name = tk.StringVar(value="副底物")
        self.secondary_mw = tk.StringVar()
        self.secondary_mw_unit = tk.StringVar(value="Da")
        self.secondary_storage_conc = tk.StringVar()
        self.secondary_storage_unit = tk.StringVar(value="mM")
        self.secondary_final_conc = tk.StringVar()
        self.secondary_final_unit = tk.StringVar(value="mM")
        self.secondary_reaction_ratio = tk.StringVar()
        self.secondary_storage_volume = tk.StringVar()
        self.secondary_storage_volume_unit = tk.StringVar(value="mL")
        
        # 反应参数
        self.reaction_volume = tk.StringVar()
        self.reaction_volume_unit = tk.StringVar(value="mL")
        self.ration_type = tk.BooleanVar(value=True)  # True为摩尔比
        
        # 结果显示变量
        self.result_text = tk.StringVar()
        
    def create_widgets(self, parent):
        row = 0
        
        # 标题
        # title_label = ttk.Label(parent, text="我爱投反应V1.0", font=("Arial", 16, "bold"))
        # title_label.grid(row=row, column=0, columnspan=4, pady=(0, 20))
        # row += 1
        
        # 主底物参数
        main_frame = ttk.LabelFrame(parent, text="主底物参数", padding="10")
        main_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        self.create_chemical_inputs(main_frame, "main", 0)
        row += 1
        
        # 副底物参数
        secondary_frame = ttk.LabelFrame(parent, text="副底物参数", padding="10")
        secondary_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        self.create_chemical_inputs(secondary_frame, "secondary", 0)
        row += 1
        
        # 反应参数
        reaction_frame = ttk.LabelFrame(parent, text="反应参数", padding="10")
        reaction_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 反应体积
        ttk.Label(reaction_frame, text="反应体积:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        ttk.Entry(reaction_frame, textvariable=self.reaction_volume, width=15).grid(row=0, column=1, sticky=tk.W)
        
        # 反应体积单位下拉菜单
        volume_units = ["L", "mL", "uL", "nL", "pL"]
        volume_combo = ttk.Combobox(reaction_frame, textvariable=self.reaction_volume_unit, values=volume_units, width=8, state="readonly")
        volume_combo.grid(row=0, column=2, sticky=tk.W, padx=(5, 20))
        
        # 投料比类型
        ttk.Label(reaction_frame, text="投料比类型:").grid(row=0, column=3, sticky=tk.W, padx=(20, 10))
        ttk.Radiobutton(reaction_frame, text="摩尔比", variable=self.ration_type, value=True).grid(row=0, column=4, sticky=tk.W)
        ttk.Radiobutton(reaction_frame, text="质量比", variable=self.ration_type, value=False).grid(row=0, column=5, sticky=tk.W)
        row += 1
        
        # 按钮区域
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="运行计算", command=self.run_calculation).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="刷新", command=self.clear_all).pack(side=tk.LEFT)
        row += 1
        
        # 结果显示区域
        result_frame = ttk.LabelFrame(parent, text="计算结果", padding="10")
        result_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)
        
        self.result_textbox = tk.Text(result_frame, height=20, wrap=tk.WORD)  # 增加高度
        scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.result_textbox.yview)
        self.result_textbox.configure(yscrollcommand=scrollbar.set)
        
        self.result_textbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        row += 1
        
        # 错误信息显示
        self.error_label = ttk.Label(parent, text="", foreground="red")
        self.error_label.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
    def create_chemical_inputs(self, parent, prefix, start_row):
        # 获取对应的变量
        if prefix == "main":
            name_var = self.main_name
            mw_var = self.main_mw
            mw_unit_var = self.main_mw_unit
            storage_conc_var = self.main_storage_conc
            storage_unit_var = self.main_storage_unit
            final_conc_var = self.main_final_conc
            final_unit_var = self.main_final_unit
            ratio_var = self.main_reaction_ratio
            storage_volume_var = self.main_storage_volume
        else:
            name_var = self.secondary_name
            mw_var = self.secondary_mw
            mw_unit_var = self.secondary_mw_unit
            storage_conc_var = self.secondary_storage_conc
            storage_unit_var = self.secondary_storage_unit
            final_conc_var = self.secondary_final_conc
            final_unit_var = self.secondary_final_unit
            ratio_var = self.secondary_reaction_ratio
            storage_volume_var = self.secondary_storage_volume
        
        # 名称（单独占一行）
        ttk.Label(parent, text="名称:").grid(row=start_row, column=0, sticky=tk.W, padx=(0, 10))
        ttk.Entry(parent, textvariable=name_var, width=40).grid(row=start_row, column=1, columnspan=5, sticky=(tk.W, tk.E), pady=(0, 5))
        
        # 分子量
        ttk.Label(parent, text="分子量:").grid(row=start_row+1, column=0, sticky=tk.W, padx=(0, 10))
        ttk.Entry(parent, textvariable=mw_var, width=15).grid(row=start_row+1, column=1, sticky=tk.W)
        
        # 分子量单位下拉菜单
        mw_units = ["Da", "kDa"]
        mw_combo = ttk.Combobox(parent, textvariable=mw_unit_var, values=mw_units, width=8, state="readonly")
        mw_combo.grid(row=start_row+1, column=2, sticky=tk.W, padx=(5, 0))
        
        # 母液浓度
        ttk.Label(parent, text="母液浓度:").grid(row=start_row+2, column=0, sticky=tk.W, padx=(0, 10))
        ttk.Entry(parent, textvariable=storage_conc_var, width=15).grid(row=start_row+2, column=1, sticky=tk.W)
        
        # 母液浓度单位下拉菜单
        storage_units = ["g/mL", "mg/mL", "ug/mL", "ng/mL", "pg/mL", "M", "mM", "uM", "nM", "pM"]
        storage_combo = ttk.Combobox(parent, textvariable=storage_unit_var, values=storage_units, width=10, state="readonly")
        storage_combo.grid(row=start_row+2, column=2, sticky=tk.W)
        
        # 实际反应浓度
        ttk.Label(parent, text="实际反应浓度:").grid(row=start_row+2, column=3, sticky=tk.W, padx=(20, 10))
        ttk.Entry(parent, textvariable=final_conc_var, width=15).grid(row=start_row+2, column=4, sticky=tk.W)
        
        # 实际反应浓度单位下拉菜单
        final_combo = ttk.Combobox(parent, textvariable=final_unit_var, values=storage_units, width=10, state="readonly")
        final_combo.grid(row=start_row+2, column=5, sticky=tk.W)
        
        # 母液体积
        ttk.Label(parent, text="母液体积:").grid(row=start_row+3, column=0, sticky=tk.W, padx=(0, 10))
        ttk.Entry(parent, textvariable=storage_volume_var, width=15).grid(row=start_row+3, column=1, sticky=tk.W)
        
        # 母液体积单位下拉菜单
        volume_units = ["L", "mL", "uL", "nL", "pL"]
        volume_combo = ttk.Combobox(parent, textvariable=self.main_storage_volume_unit if prefix == "main" else self.secondary_storage_volume_unit, values=volume_units, width=8, state="readonly")
        volume_combo.grid(row=start_row+3, column=2, sticky=tk.W, padx=(5, 20))

        # 反应投料比
        ttk.Label(parent, text="反应投料比:").grid(row=start_row+3, column=3, sticky=tk.W, padx=(20, 10))
        ttk.Entry(parent, textvariable=ratio_var, width=15).grid(row=start_row+3, column=4, sticky=tk.W)

    def get_unit_coefficient(self, unit):
        """根据单位获取单位转换系数"""
        mass_units = {
            'g/mL': 3, 'mg/mL': 0, 'ug/mL': -3, 'ng/mL': -6, 'pg/mL': -9
        }
        molar_units = {
            'M': 6, 'mM': 3, 'uM': 0, 'nM': -3, 'pM': -6
        }
        
        if unit in mass_units:
            return mass_units[unit]
        elif unit in molar_units:
            return molar_units[unit]
        else:
            return 0
    
    def convert_volume_to_ml(self, volume, unit):
        """将体积转换为mL"""
        volume_units = {
            'L': 1000,
            'mL': 1,
            'uL': 0.001,
            'nL': 0.000001,
            'pL': 0.000000001
        }
        return volume * volume_units.get(unit, 1)
    
    def convert_mw_to_da(self, mw, unit):
        """将分子量转换为Da"""
        if unit == "kDa":
            return mw * 1000
        else:
            return mw
    def convert_concentration_to_base_unit(self, conc_value, unit):
        """将浓度转换为基准单位 (mM for molar, mg/mL for mass)"""
        if conc_value is None:
            return None
            
        # 摩尔浓度单位转换到 mM (mmol/L)
        molar_units = {
            'M': 1000,    # 1 M = 1000 mM
            'mM': 1,      # 1 mM = 1 mM
            'uM': 0.001,  # 1 uM = 0.001 mM
            'nM': 0.000001,  # 1 nM = 0.000001 mM
            'pM': 0.000000001  # 1 pM = 0.000000001 mM
        }
        
        # 质量浓度单位转换到 mg/mL
        mass_units = {
            'g/mL': 1000,     # 1 g/mL = 1000 mg/mL
            'mg/mL': 1,       # 1 mg/mL = 1 mg/mL
            'ug/mL': 0.001,   # 1 ug/mL = 0.001 mg/mL
            'ng/mL': 0.000001,    # 1 ng/mL = 0.000001 mg/mL
            'pg/mL': 0.000000001  # 1 pg/mL = 0.000000001 mg/mL
        }
        
        if unit in molar_units:
            return conc_value * molar_units[unit]
        elif unit in mass_units:
            return conc_value * mass_units[unit]
        else:
            return conc_value
    
    def format_number_with_unit(self, value, unit_type="volume"):
        """格式化数字并调整单位以便于阅读"""
        if value is None:
            return "N/A"
        
        # 保留小数点后2位
        if abs(value) < 0.005:  # 避免-0.00的情况
            formatted_value = "0.00"
        else:
            formatted_value = f"{value:.2f}"
        
        # 如果值太大或太小，调整单位
        if unit_type == "volume":
            # 体积单位调整 (mL为基础)
            if value >= 1000:
                return f"{value/1000:.2f} L"
            elif value >= 1:
                return f"{value:.2f} mL"
            elif value >= 0.001:
                return f"{value*1000:.2f} uL"
            elif value >= 0.000001:
                return f"{value*1000000:.2f} nL"
            else:
                return f"{value*1000000000:.2f} pL"
        elif unit_type == "mass_conc":
            # 质量浓度单位调整 (mg/mL为基础)
            if value >= 1000:
                return f"{value/1000:.2f} g/mL"
            elif value >= 1:
                return f"{value:.2f} mg/mL"
            elif value >= 0.001:
                return f"{value*1000:.2f} ug/mL"
            elif value >= 0.000001:
                return f"{value*1000000:.2f} ng/mL"
            else:
                return f"{value*1000000000:.2f} pg/mL"
        elif unit_type == "molar_conc":
            # 摩尔浓度单位调整 (mM为基础)
            if value >= 1000:
                return f"{value/1000:.2f} M"
            elif value >= 1:
                return f"{value:.2f} mM"
            elif value >= 0.001:
                return f"{value*1000:.2f} uM"
            elif value >= 0.000001:
                return f"{value*1000000:.2f} nM"
            else:
                return f"{value*1000000000:.2f} pM"
        elif unit_type == "mw":
            # 分子量单位调整
            if value >= 1000:
                return f"{value/1000:.2f} kDa"
            else:
                return f"{value:.2f} Da"
        else:
            return formatted_value
    
    def parse_concentration(self, conc_str, unit):
        """解析浓度值和单位"""
        if not conc_str.strip():
            return None
        
        try:
            value = float(conc_str)
            return value
        except ValueError:
            return None
    
    def run_calculation(self):
        try:
            self.error_label.config(text="")
            self.result_textbox.delete(1.0, tk.END)
            
            # 获取主底物参数
            main_name = self.main_name.get()
            main_mw_val = float(self.main_mw.get()) if self.main_mw.get().strip() else None
            main_mw = self.convert_mw_to_da(main_mw_val, self.main_mw_unit.get()) if main_mw_val is not None else None
            main_storage_conc_val = self.parse_concentration(self.main_storage_conc.get(), self.main_storage_unit.get())
            main_final_conc_val = self.parse_concentration(self.main_final_conc.get(), self.main_final_unit.get())
            main_ratio = float(self.main_reaction_ratio.get()) if self.main_reaction_ratio.get().strip() else None
            main_storage_unit = self.main_storage_unit.get()
            main_final_unit = self.main_final_unit.get()
            main_storage_volume_val = float(self.main_storage_volume.get()) if self.main_storage_volume.get().strip() else None
            main_storage_volume = self.convert_volume_to_ml(main_storage_volume_val, self.main_storage_volume_unit.get()) if main_storage_volume_val is not None else None
            
            # 获取副底物参数
            secondary_name = self.secondary_name.get()
            secondary_mw_val = float(self.secondary_mw.get()) if self.secondary_mw.get().strip() else None
            secondary_mw = self.convert_mw_to_da(secondary_mw_val, self.secondary_mw_unit.get()) if secondary_mw_val is not None else None
            secondary_storage_conc_val = self.parse_concentration(self.secondary_storage_conc.get(), self.secondary_storage_unit.get())
            secondary_final_conc_val = self.parse_concentration(self.secondary_final_conc.get(), self.secondary_final_unit.get())
            secondary_ratio = float(self.secondary_reaction_ratio.get()) if self.secondary_reaction_ratio.get().strip() else None
            secondary_storage_unit = self.secondary_storage_unit.get()
            secondary_final_unit = self.secondary_final_unit.get()
            secondary_storage_volume_val = float(self.secondary_storage_volume.get()) if self.secondary_storage_volume.get().strip() else None
            secondary_storage_volume = self.convert_volume_to_ml(secondary_storage_volume_val, self.secondary_storage_volume_unit.get()) if secondary_storage_volume_val is not None else None
            
            # 获取反应参数
            reaction_vol_val = float(self.reaction_volume.get()) if self.reaction_volume.get().strip() else None
            reaction_vol = self.convert_volume_to_ml(reaction_vol_val, self.reaction_volume_unit.get()) if reaction_vol_val is not None else None
            ration_type = self.ration_type.get()
            
            # 确定浓度类型（摩尔或质量）并转换为基准单位
            main_storage_conc_molar = None
            main_storage_conc_mass = None
            if main_storage_conc_val is not None:
                converted_conc = self.convert_concentration_to_base_unit(main_storage_conc_val, main_storage_unit)
                if main_storage_unit.endswith('M'):
                    main_storage_conc_molar = converted_conc
                else:
                    main_storage_conc_mass = converted_conc
            
            main_final_conc_molar = None
            main_final_conc_mass = None
            if main_final_conc_val is not None:
                converted_conc = self.convert_concentration_to_base_unit(main_final_conc_val, main_final_unit)
                if main_final_unit.endswith('M'):
                    main_final_conc_molar = converted_conc
                else:
                    main_final_conc_mass = converted_conc
            
            secondary_storage_conc_molar = None
            secondary_storage_conc_mass = None
            if secondary_storage_conc_val is not None:
                converted_conc = self.convert_concentration_to_base_unit(secondary_storage_conc_val, secondary_storage_unit)
                if secondary_storage_unit.endswith('M'):
                    secondary_storage_conc_molar = converted_conc
                else:
                    secondary_storage_conc_mass = converted_conc
            
            secondary_final_conc_molar = None
            secondary_final_conc_mass = None
            if secondary_final_conc_val is not None:
                converted_conc = self.convert_concentration_to_base_unit(secondary_final_conc_val, secondary_final_unit)
                if secondary_final_unit.endswith('M'):
                    secondary_final_conc_molar = converted_conc
                else:
                    secondary_final_conc_mass = converted_conc
            
            # 创建化学物质对象
            unit_coeff = self.get_unit_coefficient(main_storage_unit)
            
            main_chemical = chemical_config.Chemical(
                unit_coefficient=unit_coeff,
                storage_conc_molar=main_storage_conc_molar,
                storage_conc_mass=main_storage_conc_mass,
                name=main_name,
                molecular_weight=main_mw,
                storage_conc_volume=main_storage_volume,
                final_conc_molar=main_final_conc_molar,
                final_conc_mass=main_final_conc_mass,
                reaction_ratio=main_ratio
            )
            
            secondary_chemical = chemical_config.Chemical(
                unit_coefficient=unit_coeff,
                storage_conc_molar=secondary_storage_conc_molar,
                storage_conc_mass=secondary_storage_conc_mass,
                name=secondary_name,
                molecular_weight=secondary_mw,
                storage_conc_volume=secondary_storage_volume,
                final_conc_molar=secondary_final_conc_molar,
                final_conc_mass=secondary_final_conc_mass,
                reaction_ratio=secondary_ratio
            )
            
            # 创建反应对象
            reaction = chemical_config.Reaction(
                ration_type=ration_type,
                substrate_main=main_chemical,
                substrate_secondary=secondary_chemical,
                reaction_volume=reaction_vol
            )
            
            # 显示所有Chemical类参数
            result_text = f"计算结果:\n"

            if (reaction.substrate_main.storage_conc_volume + reaction.substrate_secondary.storage_conc_volume) > reaction.reaction_volume:
                result_text += f"\n  母液浓度不够，无法满足反应需求!!!实际反应体积和浓度已修正!!!\n\n"
                reaction.reaction_volume = reaction.substrate_main.storage_conc_volume + reaction.substrate_secondary.storage_conc_volume
                if reaction.substrate_main.final_conc_mass is not None:
                    reaction.substrate_main.final_conc_mass = reaction.substrate_main.storage_conc_mass * reaction.substrate_main.storage_conc_volume / reaction.reaction_volume
                if reaction.substrate_main.final_conc_molar is not None:
                    reaction.substrate_main.final_conc_molar = reaction.substrate_main.storage_conc_molar * reaction.substrate_main.storage_conc_volume / reaction.reaction_volume
                if reaction.substrate_secondary.final_conc_mass is not None:
                    reaction.substrate_secondary.final_conc_mass = reaction.substrate_secondary.storage_conc_mass * reaction.substrate_secondary.storage_conc_volume / reaction.reaction_volume
                if reaction.substrate_secondary.final_conc_molar is not None:
                    reaction.substrate_secondary.final_conc_molar = reaction.substrate_secondary.storage_conc_molar * reaction.substrate_secondary.storage_conc_volume / reaction.reaction_volume
            else:
                result_text += f"\n  {main_name}的母液占总体积{reaction.substrate_main.storage_conc_volume / reaction.reaction_volume * 100:.2f}%, {secondary_name}的母液占总体积{reaction.substrate_secondary.storage_conc_volume / reaction.reaction_volume * 100:.2f}%\n\n"
            
            # 主底物所有参数
            result_text += f"主底物 ({main_name}) 所有参数:\n"
            result_text += f"  分子量: {self.format_number_with_unit(reaction.substrate_main.molecular_weight, 'mw') if reaction.substrate_main.molecular_weight is not None else 'N/A'}\n"
            result_text += f"  母液摩尔浓度: {self.format_number_with_unit(reaction.substrate_main.storage_conc_molar, 'molar_conc') if reaction.substrate_main.storage_conc_molar is not None else 'N/A'}\n"
            result_text += f"  母液质量浓度: {self.format_number_with_unit(reaction.substrate_main.storage_conc_mass, 'mass_conc') if reaction.substrate_main.storage_conc_mass is not None else 'N/A'}\n"
            result_text += f"  需要取母液体积: {self.format_number_with_unit(reaction.substrate_main.storage_conc_volume, 'volume') if reaction.substrate_main.storage_conc_volume is not None else 'N/A'}\n"
            result_text += f"  实际反应摩尔浓度: {self.format_number_with_unit(reaction.substrate_main.final_conc_molar, 'molar_conc') if reaction.substrate_main.final_conc_molar is not None else 'N/A'}\n"
            result_text += f"  实际反应质量浓度: {self.format_number_with_unit(reaction.substrate_main.final_conc_mass, 'mass_conc') if reaction.substrate_main.final_conc_mass is not None else 'N/A'}\n"
            result_text += f"  反应投料比: {reaction.substrate_main.reaction_ratio:.2f} \n\n"
            
            # 副底物所有参数
            result_text += f"副底物 ({secondary_name}) 所有参数:\n"
            result_text += f"  分子量: {self.format_number_with_unit(reaction.substrate_secondary.molecular_weight, 'mw') if reaction.substrate_secondary.molecular_weight is not None else 'N/A'}\n"
            result_text += f"  母液摩尔浓度: {self.format_number_with_unit(reaction.substrate_secondary.storage_conc_molar, 'molar_conc') if reaction.substrate_secondary.storage_conc_molar is not None else 'N/A'}\n"
            result_text += f"  母液质量浓度: {self.format_number_with_unit(reaction.substrate_secondary.storage_conc_mass, 'mass_conc') if reaction.substrate_secondary.storage_conc_mass is not None else 'N/A'}\n"
            result_text += f"  需要取母液体积: {self.format_number_with_unit(reaction.substrate_secondary.storage_conc_volume, 'volume') if reaction.substrate_secondary.storage_conc_volume is not None else 'N/A'}\n"
            result_text += f"  实际反应摩尔浓度: {self.format_number_with_unit(reaction.substrate_secondary.final_conc_molar, 'molar_conc') if reaction.substrate_secondary.final_conc_molar is not None else 'N/A'}\n"
            result_text += f"  实际反应质量浓度: {self.format_number_with_unit(reaction.substrate_secondary.final_conc_mass, 'mass_conc') if reaction.substrate_secondary.final_conc_mass is not None else 'N/A'}\n"
            result_text += f"  反应投料比: {reaction.substrate_secondary.reaction_ratio:.2f} \n\n"
            
            # 反应参数
            result_text += f"反应参数:\n"
            result_text += f"  反应体积: {self.format_number_with_unit(reaction.reaction_volume, 'volume') if reaction.reaction_volume is not None else 'N/A'}\n"
            result_text += f"  投料比类型: {'摩尔比' if reaction.ration_type else '质量比'}"
            
            self.result_textbox.insert(tk.END, result_text)
            
        except Exception as e:
            error_msg = f"计算错误: {str(e)}"
            self.error_label.config(text=error_msg)
            self.result_textbox.insert(tk.END, f"错误详情:\n{str(e)}")
    
    def clear_all(self):
        """清除所有输入和结果"""
        # 清除主底物
        self.main_name.set("主底物")
        self.main_mw.set("")
        self.main_mw_unit.set("Da")
        self.main_storage_conc.set("")
        self.main_storage_unit.set("mg/mL")
        self.main_final_conc.set("")
        self.main_final_unit.set("mg/mL")
        self.main_reaction_ratio.set("1")
        
        # 清除副底物
        self.secondary_name.set("副底物")
        self.secondary_mw.set("")
        self.secondary_mw_unit.set("Da")
        self.secondary_storage_conc.set("")
        self.secondary_storage_unit.set("mM")
        self.secondary_final_conc.set("")
        self.secondary_final_unit.set("mM")
        self.secondary_reaction_ratio.set("")
        
        # 清除反应参数
        self.reaction_volume.set("")
        self.reaction_volume_unit.set("mL")
        self.ration_type.set(True)
        
        # 清除结果显示
        self.result_textbox.delete(1.0, tk.END)
        self.error_label.config(text="")

def main():
    root = tk.Tk()
    app = ChemicalReactionGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
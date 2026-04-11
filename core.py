"""兼容保留文件。

当前 GUI 直接使用 chemical_config.Reaction 完成多底物计算，
保留 core.py 以兼容旧项目结构与导入路径。
"""

from chemical_config import Chemical, Reaction, UnitConverter

__all__ = ["Chemical", "Reaction", "UnitConverter"]

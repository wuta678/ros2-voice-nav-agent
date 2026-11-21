"""地点表加载与解析：读包内 config/locations.yaml，按名称/别名匹配。"""
import os

from ament_index_python.packages import get_package_share_directory

try:
    import yaml
except Exception:  # pragma: no cover
    yaml = None

_cfg_path = None
_table = None


def _load_path():
    global _cfg_path
    if _cfg_path is None:
        _cfg_path = os.path.join(
            get_package_share_directory("nav_bridge"), "config", "locations.yaml"
        )
    return _cfg_path


def load_locations():
    global _table
    if _table is not None:
        return _table
    if yaml is None:
        raise RuntimeError("PyYAML 未安装")
    with open(_load_path(), "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    _table = data.get("locations", {}) or {}
    return _table


def resolve_location(name):
    """输入地点名/别名 → (x, y, yaw) 或 None。忽略首尾空格，做包含匹配。"""
    if not name:
        return None
    table = load_locations()
    key = name.strip()
    if key in table:
        return _to_pose(table[key])
    for loc, conf in table.items():
        aliases = conf.get("aliases") or []
        if key == loc or any(key == a for a in aliases) or key in loc or any(a and a in key for a in aliases):
            return _to_pose(conf)
    return None


def _to_pose(conf):
    return (float(conf["x"]), float(conf["y"]), float(conf.get("yaw", 0.0)))
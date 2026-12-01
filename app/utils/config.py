"""统一系统配置 — 单一入口读写 ~/Documents/AutoBench/system_config.json。

旧版双平台配置（platform_mode + profiles）在读取时自动展平为单套 macOS 配置。
"""

import json
import os

from app.utils.constants import CHANNEL_CONFIG_PATH, CONFIG_DIR

SYSTEM_CONFIG_PATH = os.path.join(CONFIG_DIR, "system_config.json")


def _ensure_config_dir():
    """首次加载时创建配置目录。"""
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
    except OSError:
        pass


DEFAULTS = {
    "log_retention_days": 90,
    "log_path": "~/Documents/AutoBench",  # 数据根目录：日志/CSV 子目录在此之下
    "dut_baud_rate": 921600,
    "dut_location_id": "",
    "auto_test_mode": False,
    "auto_connect_instruments": True,   # 启动时自动检测连接仪器
    "fail_stop_test": True,
    "auto_scroll_log": True,
    "sfc_url": "",
    "sfc_online": False,
    "sfc_vip": "",
    # 多通道测试
    "multi_channel_mode": False,        # 是否启用多通道模式
    "channel_count": 4,                 # 通道数量 (1-8)
    "channel_location_ids": ["", "", "", ""],  # 每个通道的 DUT location ID
}


def _read_json(path: str) -> dict:
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        pass
    return {}


def _write_json(path: str, data: dict):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def _flatten(data: dict) -> dict:
    """把旧版双平台 profiles 配置展平为单套配置。"""
    profiles = data.get("profiles")
    if isinstance(profiles, dict):
        for key in ("macos", data.get("platform_mode"), "windows"):
            profile = profiles.get(key)
            if isinstance(profile, dict) and profile:
                return dict(profile)
        return {}
    return {
        key: value
        for key, value in data.items()
        if key not in ("profiles", "platform_mode")
    }


def load_config() -> dict:
    """加载系统配置，合并默认值。"""
    _ensure_config_dir()
    cfg = dict(DEFAULTS)
    cfg.update(_flatten(_read_json(SYSTEM_CONFIG_PATH)))
    return cfg


def save_config(cfg: dict):
    """保存系统配置。"""
    _ensure_config_dir()
    _write_json(SYSTEM_CONFIG_PATH, dict(cfg))


def load_channel_config() -> dict:
    """加载多通道配置。"""
    _ensure_config_dir()
    return _flatten(_read_json(CHANNEL_CONFIG_PATH))


def save_channel_config(data: dict):
    """保存多通道配置。"""
    _ensure_config_dir()
    _write_json(CHANNEL_CONFIG_PATH, dict(data))

from __future__ import annotations

"""Lightweight configuration client.

Many services in Nereus read configuration values directly from YAML
files or environment variables.  To make configuration management
consistent and to facilitate future centralisation (e.g. Consul,
etcd or a dedicated config service), this module exposes helper
functions to load nested configuration sections with sensible
defaults.  The current implementation reads from ``data/configs/config.yaml``
if it exists and falls back to environment variables or provided
defaults.

Usage::

    from nereus.libs.config.client import get_config
    nav_cfg = get_config("nav", {"report": {"interval_sec": 1}})
    interval = nav_cfg.get("report", {}).get("interval_sec", 1)

At a later time, this module can be extended to fetch remote
configuration from a central store.
"""


import os
from pathlib import Path
from typing import Any, Dict, Optional
import yaml

_CONFIG_PATH = Path("data/configs/config.yaml")


def _load_file() -> Dict[str, Any]:
    """Load the YAML configuration file if it exists.

    Returns an empty dictionary if the file is missing or cannot be
    parsed.  Errors are intentionally swallowed to avoid crashing
    services on startup.
    """
    if not _CONFIG_PATH.exists():
        return {}
    try:
        return yaml.safe_load(_CONFIG_PATH.read_text(encoding="utf-8")) or {}
    except Exception:
        return {}


def get_config(section: str, default: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Retrieve a configuration section.

    Args:
        section: dotted section name (e.g. ``"nav.report"``).  Nested
            sections are separated by ``.``.
        default: optional default dictionary returned if the section is
            absent.

    Returns:
        A dictionary representing the requested configuration section or
        the default.
    """
    cfg = _load_file()
    current: Any = cfg
    for part in section.split('.'):
        if not isinstance(current, dict):
            return default or {}
        current = current.get(part)
        if current is None:
            return default or {}
    if isinstance(current, dict):
        return current
    return default or {}
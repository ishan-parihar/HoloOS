"""Plugin registry and discovery for HoloOS.

Provides the PluginRegistry singleton that loads `_INSTRUMENTS/plugins/registry.yaml`
and offers lookups for plugin metadata, schema files, and synthesis layers.
Plugins are opt-in per holon via the ``framework_plugins`` field in ``_meta.yaml``.
"""

from pathlib import Path
from typing import Any, Optional
import yaml


# ── Paths ──────────────────────────────────────────────────────────────────────

def _plugins_dir() -> Path:
    from .paths import instruments_dir
    return instruments_dir() / "plugins"


def _registry_path() -> Path:
    return _plugins_dir() / "registry.yaml"


# ── PluginRegistry ─────────────────────────────────────────────────────────────

class PluginRegistry:
    """Singleton-like registry of available HoloOS framework plugins.

    Usage::

        registry = PluginRegistry()
        all_plugins = registry.list_plugins()
        integral = registry.get_plugin("integral")
        layers = registry.get_synthesis_layers("integral")
    """

    def __init__(self, registry_path: Optional[Path] = None) -> None:
        self._path = registry_path or _registry_path()
        self._plugins: dict[str, dict[str, Any]] = {}
        self._load()

    # ── Loading ───────────────────────────────────────────────────────────

    def _load(self) -> None:
        if not self._path.exists():
            self._plugins = {}
            return
        with open(self._path) as f:
            raw = yaml.safe_load(f) or {}
        loaded: dict[str, Any] = raw.get("plugins", {}) or {}
        self._plugins = {pid: info for pid, info in loaded.items() if isinstance(info, dict)}

    def reload(self) -> None:
        """Re-read the registry file from disk."""
        self._load()

    # ── Queries ───────────────────────────────────────────────────────────

    def list_plugins(self) -> dict[str, dict[str, Any]]:
        """Return dict of all registered plugins {plugin_id: info}."""
        return dict(self._plugins)

    def get_plugin(self, plugin_id: str) -> Optional[dict[str, Any]]:
        """Return plugin info for a given plugin ID, or None."""
        return self._plugins.get(plugin_id)

    def plugin_exists(self, plugin_id: str) -> bool:
        return plugin_id in self._plugins

    def get_provided_fields(self, plugin_id: str) -> list[str]:
        """List meta field names that a plugin provides."""
        info = self.get_plugin(plugin_id)
        if not info:
            return []
        return (info.get("provides") or {}).get("meta_fields") or []

    def get_synthesis_layers(self, plugin_id: str) -> list[str]:
        """List synthesis layer names that a plugin provides."""
        info = self.get_plugin(plugin_id)
        if not info:
            return []
        return (info.get("provides") or {}).get("synthesis_layers") or []

    def get_meta_schema(self, plugin_id: str) -> Optional[str]:
        """Return the schema filename for a plugin, or None."""
        info = self.get_plugin(plugin_id)
        if not info:
            return None
        return (info.get("provides") or {}).get("meta_schema") or None

    def get_meta_schema_path(self, plugin_id: str) -> Optional[Path]:
        """Resolve the full path to a plugin's meta schema file, or None."""
        fname = self.get_meta_schema(plugin_id)
        if not fname:
            return None
        from .paths import schemas_dir
        spath = schemas_dir() / fname
        return spath if spath.exists() else None

    # ── Holon-level queries ───────────────────────────────────────────────

    def get_active_plugins(self, meta: dict) -> list[tuple[str, dict[str, Any]]]:
        """Return list of (plugin_id, plugin_info) for plugins enabled on a holon.

        Reads ``framework_plugins`` from the holon's ``_meta.yaml``.
        If ``framework_plugins`` is absent/empty, defaults to ``["integral"]``
        for backward compatibility.
        """
        enabled: list[str] = meta.get("framework_plugins") or []
        if not enabled:
            # Default: implicit Integral for existing holons
            enabled = ["integral"]
        result: list[tuple[str, dict[str, Any]]] = []
        for pid in enabled:
            info = self.get_plugin(pid)
            if info:
                result.append((pid, info))
        return result

    def has_plugin(self, meta: dict, plugin_id: str) -> bool:
        """Check if a specific plugin is enabled on a holon."""
        enabled: list[str] = meta.get("framework_plugins") or ["integral"]
        return plugin_id in enabled


# ── Module-level convenience ───────────────────────────────────────────────────

_REGISTRY: Optional[PluginRegistry] = None


def get_registry() -> PluginRegistry:
    """Get or create the singleton PluginRegistry."""
    global _REGISTRY
    if _REGISTRY is None:
        _REGISTRY = PluginRegistry()
    return _REGISTRY


def reset_registry() -> None:
    """Reset the singleton (useful for tests)."""
    global _REGISTRY
    _REGISTRY = None


def validate_framework_plugins(meta: dict) -> list[tuple[str, str, str]]:
    """Validate that all plugins referenced in ``framework_plugins`` exist.

    Returns list of (severity, rule, message) tuples.
    Unknown plugin IDs produce warnings (not errors) for forward compatibility.
    """
    registry = get_registry()
    issues: list[tuple[str, str, str]] = []
    enabled = meta.get("framework_plugins")
    if not enabled:
        return issues
    if not isinstance(enabled, list):
        issues.append(("error", "framework-plugins-type",
                       "framework_plugins must be a list of strings"))
        return issues
    for pid in enabled:
        if not isinstance(pid, str):
            issues.append(("error", "framework-plugins-item-type",
                           f"framework_plugins entry {pid!r} must be a string"))
            continue
        if not registry.plugin_exists(pid):
            issues.append(("warning", "framework-plugin-unknown",
                           f"framework_plugins references unknown plugin '{pid}'. "
                           f"Known plugins: {', '.join(registry.list_plugins().keys())}"))
    return issues

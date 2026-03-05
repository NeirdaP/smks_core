try:
    from .version import __version__
    from .addon import (SmksCoreAddon, SMKS_CORE_ROOT_DIR)


    __all__ = ("__version__", "SmksCoreAddon", "SMKS_CORE_ROOT_DIR")
except ModuleNotFoundError as e:
    print(f"⚠️ smks_core initialisation encountered an error: {e}")

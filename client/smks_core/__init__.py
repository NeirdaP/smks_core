# Ayon Version
from .version import __version__

# Ayon Addon (might raise an error if Maya has not been opened with Ayon)
try:
    from .addon import SmksCoreAddon, SMKS_CORE_ROOT_DIR
except ModuleNotFoundError as e:
    SmksCoreAddon = None
    SMKS_CORE_ROOT_DIR = None

try:
    # SmksCore internals
    from .src.maya import maya_builder
    from .src.pymel import pymel_builder  # Pymel dependant

except ModuleNotFoundError as e:
    print(f"[!] smks_core initialisation encountered an error: {e}")
    maya_builder = None
    pymel_builder = None


__all__ = ["__version__",
           "SmksCoreAddon",
           "SMKS_CORE_ROOT_DIR",
           "maya_builder",
           "pymel_builder"
           ]

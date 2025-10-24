import os
from pathlib import Path
from typing import List, Optional

from smks_core.src.resources.exceptions import NoPairedIconError
from smks_core.src.smks_utils.python.object_types import check_type
from smks_core.src.resources.constants import EXTS, MAYA_ICONS
from smks_core.src.resources.exceptions import (ResourcesRegistrationError,
                                                MissingResourceError)

_ICON_FOLDERS = []
_ICONS_CACHE = {}


# region Public Functions
def register_icon_folder(folder: str):
    """
    Add given folder to the registered icon folders list, if not already in.
    Args:
        folder:
    """
    global _ICON_FOLDERS
    if not os.path.isdir(folder):
        raise OSError(f'folder {folder} is not valid.')
    if folder not in _ICON_FOLDERS:
        _ICON_FOLDERS.append(folder)


def get_icon_path_from_name(icon_name: str) -> Path:
    """
    Get an existing icon path from given icon name (without extension)
    Args:
        icon_name: icon name (without extension)

    Returns:
        existing icon file path
    """
    check_type(icon_name, str, 'icon_name')
    from smks_core.src.resources import icons
    global _ICON_FOLDERS
    if not _ICON_FOLDERS:
        raise ResourcesRegistrationError('Please register icon folders first.')

    cached_icon = _ICONS_CACHE.get(icon_name)
    if not cached_icon:
        # Look for an existing icon to add to the _CACHE
        _update_cache(icon_name)

    cached_icon = _ICONS_CACHE.get(icon_name)
    if cached_icon:
        return cached_icon
    raise MissingResourceError(f'Unable to find icon_path from icon_name: '
                               f'{icon_name} (type: {type(icon_name)})')

def get_paired_icon(file_path: Path, icon_extensions=None) -> Path:
    """

    Args:
        file_path: file path like C:\\my_script.py
        icon_extensions: Optional

    Returns:
        An existing icon file path

    Raises:
        NoPairedIconError: If no existing path can be retrieved.

    """
    if icon_extensions is None:
        icon_extensions = ['png', 'jpeg', 'jpg', 'svg']

    # icon = os.path.splitext(script_file_path)[0]  # deprecated
    basename = file_path.with_suffix('')

    for ext in icon_extensions:
        icon_path = basename.with_suffix(f'.{ext}')
        if icon_path.exists():
            return icon_path
    raise NoPairedIconError(f'No icon pared with script_file_path '
                            f'{file_path} could be found.')
# endregion


# region Private Functions
def _get_icon_path(folder: str, icon_name: str,
                   extensions: List[str]= EXTS) -> Optional[str]:
    """
    Get an existing icon path from given folder, icon_name and list of
    possible extensions. If no icon can be found, return None.
    Args:
        folder: root path containing icon files
        icon_name: name of the icon file (without extension)
        extensions: list of valid extension strings

    Returns:
        icon path if a file exists or None.
    """
    for ext in extensions:
        final_icon_name = icon_name
        if folder.endswith('maya'):
            final_icon_name = MAYA_ICONS.get(icon_name)
            if not final_icon_name:
                final_icon_name = icon_name
        icon_path = os.path.join(folder, '.'.join([final_icon_name, ext]))
        if os.path.isfile(icon_path):
            return icon_path
    return None

def _update_cache(icon_name: str):
    """
    Look for given icon name in every registered icon folder and updates the
    icons cache if an actual icon file is found.
    Args:
        icon_name: icon name (without extension)
    """
    global _ICON_FOLDERS
    global _ICONS_CACHE
    for folder in _ICON_FOLDERS:
        icon_path = _get_icon_path(folder, icon_name)
        if icon_path:
            _ICONS_CACHE[icon_name] = icon_path
            break
# endregion

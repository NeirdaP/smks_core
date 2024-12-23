from collections import OrderedDict
from typing import Optional, Tuple

from smks_core.logging import LOGGER
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions.assets import ExistingAssetStructureError
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.limbs.settings.tools import (get_default_limb_settings,
                                                   get_limb_settings)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_hierarchy import \
    get_next_global_index
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.limb_tools import (
    create_maya_limb_from_limb_settings, add_child_limb)
from smks_core.pymonk.maya.limb_hierarchy_tools import get_children_limbs
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb
from smks_core.python.object_types import check_type


class MayaAssetStructureManager(object):
    _CHILDREN_KEY = PymonkEnum.CHILDREN_KEY

    def __init__(self, root: MayaRootLimb):
        super().__init__()
        self._root = root

    @property
    def root(self):
        return self._root

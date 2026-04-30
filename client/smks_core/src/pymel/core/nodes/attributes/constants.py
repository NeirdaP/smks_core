from smks_core.src.maya.core.nodes.attributes.constants import \
    NON_RESETABLE_ATTRIBUTE_TYPES

# Core - Pymel (Safe to Import Low Level module)
from smks_core.src.pymel.core.virtual_instances.constants import (
    STR_TO_PYMEL_TYPE_DICT)

REPORT_ATTRIBUTE_IGNORE_TYPES = ('TdataCompound',)
PM_NON_RESETABLE_ATTRIBUTE_TYPES = [STR_TO_PYMEL_TYPE_DICT.get(_)
                                    for _ in NON_RESETABLE_ATTRIBUTE_TYPES]
GLOBAL_SCALE_ATTR_NAME = 'globalScale'
LINEUP_SIZE_ATTR_NAME = 'lineupSize'
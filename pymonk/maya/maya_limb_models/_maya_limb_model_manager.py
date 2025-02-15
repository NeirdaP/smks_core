import pymel.core as pm

from smks_core.maya.nodes.types.enums import RigDagType
from smks_core.maya.nodes.xforms.change_shape import set_items_shape_data

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.maya.limb_attributes import LimbAttribute


class _MayaLimbModelManager(object):
    """
    OBSOLETE (mostly dismantled as maya_limb_model_tools functions)
    TODO - REMOVE
    """
    _RIG_NODE_TYPE = RigDagType.LIMB
    _CHILDREN_KEY = PymonkEnum.CHILDREN_KEY

    def set_guide_joints_shape_data(self, shape_data_dict, recursive=False):
        set_items_shape_data(self.guide_joints, shape_data_dict)
        if recursive:
            for child in self.children:
                child.set_guide_joints_shape_data(shape_data_dict,
                                                  recursive=recursive)

    def set_anims_shape_data(self, shape_data_dict, recursive=False):
        set_items_shape_data(self.anims, shape_data_dict)
        if recursive:
            for child in self.children:
                child.set_anims_shape_data(shape_data_dict,
                                           recursive=recursive)



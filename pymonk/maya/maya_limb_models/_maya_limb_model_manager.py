import pymel.core as pm

from smks_core.maya.nodes.xforms.change_shape import set_items_shape_data
from smks_core.maya.rigging.script_curve import get_curve_scripts

from smks_core.maya.naming_conventions.enums import RiggingNodeType

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.maya.limb_attributes import LimbAttribute


class _MayaLimbModelManager(object):
    """
    OBSOLETE (mostly dismantled as maya_limb_model_tools functions)
    TODO - REMOVE
    """
    _RIG_NODE_TYPE = RiggingNodeType.LIMB
    _CHILDREN_KEY = PymonkEnum.CHILDREN_KEY

    def get_guide_joints_shape_data(self, recursive=False):
        shapes_dict = get_curve_scripts(self.guide_joints)
        if recursive:
            for child in self.children:
                shapes_dict.update(child.get_guide_joints_shape_data(
                    recursive=recursive))
        return shapes_dict

    def get_anims_shape_data(self, recursive=False):
        shapes_dict = get_curve_scripts(self.anims)
        if recursive:
            for child in self.children:
                shapes_dict.update(child.get_anims_shape_data(
                    recursive=recursive))

        return shapes_dict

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

    def add_limb_geometries(self, geometries):
        """
        Connect the given transform nodes to the LIMB_GEOMETRIES
        multi attribute of the models.
        """
        for geo in geometries:
            assert isinstance(geo, pm.nt.Transform), ('Expected transform node'
                                                      f', got: {geo} of type: '
                                                      f'{type(geo)}.')

        for geo in geometries:
            self.connect_multi_element(geo, LimbAttribute.LIMB_GEOMETRIES)

    def remove_limb_geometries(self):
        geometries = self.limb.element.get_multi(
                LimbAttribute.LIMB_GEOMETRIES)
        self.delete_attr(LimbAttribute.LIMB_GEOMETRIES)

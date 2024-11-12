import pymel.core as pm
from maya import cmds

from smks_core.logging import LOGGER, Indent
from smks_core.maya.nodes.enums import MayaNodeType

from smks_core.maya.display import get_rgb_code_from_index
from smks_core.maya.controllers.rigging_controller import MayaRiggingController
from smks_core.maya.nodes.shapes.enums import MayaShape

from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ar)
from smks_core.pymonk.assets.maya.limbs.settings.tools import get_limb_settings


class PymonkMayaController(MayaRiggingController):
    def __init__(self):
        super().__init__()

    @classmethod
    def is_guide_lock(cls, item):
        ind = Indent(0)
        LOGGER.info(f'{ind.nt()}Checking if item: {item} is a guide_lock...')
        LOGGER.info(f'{ind.nt(1)}Listing constrains...')
        for constraint in pm.listConnections(f'{item}', p=False,
                                             type='constraint'):
            LOGGER.info(f'{ind.nt(2)}- {constraint}')
            for connection in pm.listConnections(constraint, p=False,
                                                 type='transform'):
                if cls.is_guide(connection):
                    LOGGER.info(f'{ind.nt(3)}connection: {connection} is a '
                                f'guide!')
                    return connection
        return False

    @staticmethod
    def has_nurbs_shape(transform: str) -> bool:
        """
        Args:
            transform: transform to check the shapes of.

        Returns:
            True if given transform has a NURBs typed shape, False otherwise.
        """
        shapes = cmds.listRelatives(transform, s=True)
        return any([cmds.objectType(shape) == MayaShape.NURBS_CURVE
                    for shape in shapes])
        # return any([isinstance(shape, pm.nt.NurbsCurve) for shape in
        #             transform.getShapes()])

    @staticmethod
    def is_guide(item):
        LOGGER.info(f'Checking if item {item} is a guide...')
        try:
            attribute = f'{item}.{Ar.LIMB_PART_TYPE}'
            connections = pm.listConnections(attribute, p=True)
            return any([Ar.GUIDES in connection.attrName() for connection in
                        connections])
        except pm.MayaAttributeError:
            return False

    @staticmethod
    def get_limb_settings_from_pymel_limb(limb_model):
        limb_settings = get_limb_settings(
                build_type=cmds.getAttr(f'{limb_model}.{Ar.BUILD_TYPE}'),
                limb_label=cmds.getAttr(f'{limb_model}.otherType'),)
        LOGGER.info(f'limb_settings: {limb_settings}')
        return limb_settings

    @property
    def selected_limb_models(self):
        selected_limb_models = pm.ls(self.selected_joints,
                                     type=MayaLimbModel)
        print(f'selected_limb_models: {selected_limb_models}')
        return selected_limb_models

    @property
    def selected_guides(self):
        return [_ for _ in self.selected_transforms if self.is_guide(_)]

    @property
    def selected_guide_locks(self):
        return [_ for _ in self.selected_transforms if self.is_guide_lock(_)]

    @property
    def anim_controllers(self, recursive=True):
        transforms_ending_with_anim = pm.ls('*_anim',
                                            type=MayaNodeType.TRANSFORM,
                                            recursive=recursive)
        LOGGER.info(f'Found {len(transforms_ending_with_anim)} '
                    f'transforms_ending_with_anim.')
        anim_controllers = []
        for transform in transforms_ending_with_anim:
            if self.has_nurbs_shape(str(transform)):
                anim_controllers.append(transform)
        LOGGER.info(f'Found {len(anim_controllers)} anim_controllers.')
        return anim_controllers

    def get_guides_from_locks(self, guide_locks):
        ind = Indent(0)
        guides = []
        LOGGER.info(f'Returning guides from {len(guide_locks)} guide_locks...')
        for guide_lock in guide_locks:
            guides.append(self.is_guide_lock(guide_lock))
        return guides

    @staticmethod
    def set_maya_to_limbs_mode():
        """
        Disable Maya selection of all types except for nurbsSurface
        :return:
        :rtype:
        """
        pm.selectType(allObjects=False)
        pm.selectType(joint=True)

    @staticmethod
    def set_maya_to_guides_mode():
        """
        Disable Maya selection of all types except for nurbsSurface
        :return:
        :rtype:
        """
        pm.selectType(allObjects=False)
        pm.selectType(nurbsSurface=True)

    @staticmethod
    def set_maya_to_animation_mode():
        """
        Disable Maya selection of all types except for nurbsCurves
        """
        pm.selectType(allObjects=False)
        pm.selectType(nurbsCurve=True)

    @staticmethod
    def show_hidden(*args, **kwargs):
        LOGGER.info(f'args: {args}')
        LOGGER.info(f'kwargs: {kwargs}')
        LOGGER.info(f'Showing {args} {kwargs}...')
        pm.showHidden(*args, **kwargs)

    @staticmethod
    def hide(*args, **kwargs):
        LOGGER.info(f'args: {args}')
        LOGGER.info(f'kwargs: {kwargs}')
        LOGGER.info(f'Hiding {args} {kwargs}...')
        pm.hide(*args, **kwargs)

    @staticmethod
    def get_item_color(item):
        """
        Get the color name based on the shape's overrideColor of given item.
        :param item: Maya transform
        :type item: pm.nt.Transform, pm.nt.Joint
        :return: color name
        :rtype: str
        """
        color_index = item.getShape().overrideColor.get()
        return get_rgb_code_from_index(color_index)

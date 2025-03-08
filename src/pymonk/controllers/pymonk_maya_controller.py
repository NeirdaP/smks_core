from typing import List

import pymel.core as pm

from smks_core.src.logging import LOGGER

from smks_core.src.maya.display import get_rgb_code_from_index
from smks_core.src.maya.controllers.rigging_controller import MayaRiggingController
from smks_core.src.maya.nodes.shapes.get.cmds import has_nurbs_shape
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.pymonk.maya.limb_part_tools.guides.guide_checks import is_guide
from smks_core.src.pymonk.maya.limb_part_tools.guides.guide_locks import (
    is_guide_lock)

from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.python.maths.vectors.data_formats import Vector3


class PymonkMayaController(MayaRiggingController):

    # region Properties
    @property
    def selected_limb_models(self):
        selected_limb_models = pm.ls(self.selected_joints,
                                     type=MayaLimbModel)
        print(f'selected_limb_models: {selected_limb_models}')
        return selected_limb_models

    @property
    def selected_guides(self):
        return [_ for _ in self.selected_transforms if is_guide(_)]

    @property
    def selected_guide_names(self) -> List[str]:
        return [f'{_}' for _ in self.selected_guides]

    @property
    def selected_guide_locks(self):
        return [_ for _ in self.selected_transforms if is_guide_lock(_)]

    @property
    def anim_controllers(self, recursive=True):
        xforms = pm.ls('*_anim', type=MayaXform.TRANSFORM.value,
                       recursive=recursive)
        LOGGER.info(f'Found {len(xforms)} transforms_ending_with_anim.')
        anim_controllers = [_ for _ in xforms if has_nurbs_shape(f'{_}')]
        LOGGER.info(f'Found {len(anim_controllers)} anim_controllers.')
        return anim_controllers
    # endregion

    # region Static Methods
    @staticmethod
    def set_maya_to_limbs_mode():
        """
        Disable Maya selection of all rigging except for nurbsSurface
        :return:
        :rtype:
        """
        pm.selectType(allObjects=False)
        pm.selectType(joint=True)

    @staticmethod
    def set_maya_to_guides_mode():
        """
        Disable Maya selection of all rigging except for nurbsSurface
        :return:
        :rtype:
        """
        pm.selectType(allObjects=False)
        pm.selectType(nurbsSurface=True)

    @staticmethod
    def set_maya_to_animation_mode():
        """
        Disable Maya selection of all rigging except for nurbsCurves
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
        Args:
            item: Maya transform

        Returns:
             color rgb code
        """
        color_index = item.getShape().overrideColor.get()
        color_base_1 = Vector3(*get_rgb_code_from_index(color_index))
        return color_base_1.scale(255)  # get rgb code base 255
    # endregion

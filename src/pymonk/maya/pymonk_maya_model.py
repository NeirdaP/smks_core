from typing import List

import pymel.core as pm

from smks_core.src.logging import LOGGER

from smks_core.src.maya.nodes.dag.colors.utils import get_rgb_code_from_index
from smks_core.src.maya.models.rigging_model import MayaRiggingModel
from smks_core.src.maya.nodes.shapes.get.cmds import has_nurbs_shape
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.pymonk.maya.limb_part_tools.guides.guide_checks import is_guide
from smks_core.src.pymonk.maya.limb_part_tools.guides.guide_locks import (
    is_guide_lock)

from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.colors.data_formats import IntegerColor


class PymonkMayaModel(MayaRiggingModel):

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

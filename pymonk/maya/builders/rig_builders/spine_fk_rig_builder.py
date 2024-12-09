import pymel.core as pm

from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.attributes.lock import lock_item_xforms
from smks_core.maya.nodes.xforms.constants import MAYA_IDENTITY

from smks_core.maya.rigging.constants import (DEFAULT_AIM_AXIS,
                                              DEFAULT_FK_CONTROLLER)

from smks_core.pymonk.maya.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)
from smks_core.pymonk.maya.limb_attributes import (LimbAttribute as Ae,
                                                   LimbAttribute)
from supa.third_party.dwpicker.dwpicker.geometry import Transform


class SpineFkRigBuilder(FkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _create_spine_0_ctrl(self, name: str, shape_direction=None,
                             shape_preset=None, parent: Transform=None,
                             matrix=None, pymonk_type: CustomAttribute=None,
                             **kwargs) -> Transform:
        """
        Create a sys controller named after label and side
        Args:
            name: extra string to be added to the name after side and
            shape_direction:
            shape_preset: name of the shape preset ('Circle', 'Cube', etc...)
            parent: Transform parent (optional)
            matrix: optional transform matrix
            pymonk_type: optional pymonk item type. Default to fk_anims.
            **kwargs: keyword arguments dict (optional)

        Returns:
            transform node

        """
        if shape_direction is None:
            shape_direction = DEFAULT_AIM_AXIS

        if shape_preset is None:
            shape_preset = DEFAULT_FK_CONTROLLER

        if matrix is None:
            matrix = MAYA_IDENTITY

        if pymonk_type is None:
            pymonk_type = LimbAttribute.FK_ANIMS

        controller = self._create_sys_controller(
            name, shape_direction=shape_direction, shape_preset=shape_preset,
            parent=parent, matrix=matrix, pymonk_type=pymonk_type, **kwargs)

        controller.visibility.set(False, lock=True)
        lock_item_xforms(controller)
        return controller

    def _create_anims(self):
        """
        Create anim controllers for every guide_joint the limbs has
        """
        first_controller_parent = self._get_first_anim_parent()
        parent = None
        if not self.limb.fk_anim_grp:
            parent = first_controller_parent

        parent_controller = first_controller_parent
        anims = []
        for i, guide_jnt in enumerate(self.limb.guide_joints):
            # name = str(i + 1)
            name = str(i)
            kwargs = {'matrix': pm.xform(guide_jnt, q=True, ws=True,
                                         matrix=True)}

            null = self._create_null(name, parent=parent, **kwargs)
            self.limb.elements.connect.multi(null, Ae.FK_ANIM_NULLS,
                                             plug_name=Ae.LIMB_PART_LABEL)

            if i:
                anim = self._create_anim(name, parent=null,
                                         parent_controller=parent_controller,
                                         **kwargs)
                anims.append(anim)
                self._duplicate_guide_jnt_shape(guide_jnt, anim)

                # for spine specifically, parent the second spine anim to cog.
                parent = anim
                parent_controller = anim
            else:
                self._create_spine_0_ctrl(name, parent=null, **kwargs)

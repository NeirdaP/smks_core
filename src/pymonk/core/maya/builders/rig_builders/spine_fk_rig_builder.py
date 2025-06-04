import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.attributes.lock import lock_item_xforms
from smks_core.src.maya.nodes.xforms.constants import MAYA_IDENTITY
from smks_core.src.maya.nodes.xforms.enums import RotateOrder

from smks_core.src.maya.rigging.constants import (DEFAULT_AIM_AXIS,
                                                  DEFAULT_FK_CONTROLLER)

from smks_core.src.pymonk.core.maya.builders.rig_builders.fk_rig_builder\
    import FkRigBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class SpineFkRigBuilder(FkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """

    # region Private Methods
    def _create_spine_0_ctrl(
            self, name: str,
            shape_direction=DEFAULT_AIM_AXIS,
            shape_preset=DEFAULT_FK_CONTROLLER,
            parent: Transform=None,
            rotate_order: RotateOrder=RotateOrder.XYZ,
            matrix=MAYA_IDENTITY,
            pymonk_type: CustomAttribute=LimbAttribute.FK_ANIMS) -> Transform:
        """
        Create a sys controller named after label and side
        Args:
            name: extra string to be added to the name after side and
            shape_direction:
            shape_preset: name of the shape preset ('Circle', 'Cube', etc...)
            parent: Transform parent (optional)
            matrix: optional transform matrix
            pymonk_type: optional pymonk item type. Default to fk_anims.

        Returns:
            transform node

        """
        controller = self._create_sys_controller(
                name, shape_direction=shape_direction,
                shape_preset=shape_preset,
                parent=parent, matrix=matrix,
                rotate_order=rotate_order,
                pymonk_type=pymonk_type)

        controller.visibility.set(False, lock=True)
        lock_item_xforms(controller)
        return controller

    def _create_anims(self, hide_spine_0=False):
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
            matrix = pm.xform(guide_jnt, q=True, ws=True, matrix=True)
            rotate_order = get_transform_rotate_order(str(guide_jnt))

            null = self._create_null(name,
                                     parent=parent,
                                     matrix=matrix,
                                     rotate_order=rotate_order)
            self.connect_multi(null, LimbAttribute.FK_ANIM_NULLS,
                               plug_name=LimbAttribute.LIMB_PART_LABEL)

            if i or hide_spine_0 is False:
                anim = self._create_anim(name, parent=null,
                                         parent_anim=parent_controller,
                                         rotate_order=rotate_order,
                                         matrix=matrix)
                anims.append(anim)
                self._duplicate_guide_jnt_shape(guide_jnt, anim)

                # for spine specifically, parent the second spine anim to cog.
                parent = anim
                parent_controller = anim
            elif hide_spine_0 and i == 0:
                self._create_spine_0_ctrl(name, parent=null,
                                          rotate_order=rotate_order,
                                          matrix=matrix)
    # endregion

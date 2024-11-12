import pymel.core as pm

from smks_core.maya.nodes.xforms.constants import MAYA_IDENTITY

from smks_core.maya.rigging.constants import (DEFAULT_AIM_AXIS,
                                              DEFAULT_FK_CONTROLLER)

from smks_core.pymonk.assets.maya.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)
from smks_core.pymonk.assets.maya.builders.tools import lock_item_xforms
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)


class SpineFkRigBuilder(FkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _create_spine_0_ctrl(
            self, name, shape_direction=DEFAULT_AIM_AXIS,
            shape_preset=DEFAULT_FK_CONTROLLER, parent=None, matrix=MAYA_IDENTITY,
            pymonk_type=Ae.FK_ANIMS, **kwargs):
        """
        Create a sys controller named after label and side
        :param name: extra string to be added to the name after side and
        limb_name
        :type name: str
        :param shape_direction:
        :type shape_direction: tuple, list
        :param shape_preset: name of the shape preset ('Circle', 'Cube', etc...)
        :type shape_preset: str
        :param line_width: thickness of the nurbs lines
        :type line_width: float
        :param parent: optional transform parent (optional)
        :type parent: pm.nt.Transform
        :param matrix: optional transform matrix
        :type matrix: tuple, list
        :param pymonk_type: optional pymonk item type. Default is fk_anims
        :type pymonk_type: str
        :return: transform node
        :rtype: pm.nt.Transform
        """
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
        if not self.fk_anim_grp:
            parent = first_controller_parent

        parent_controller = first_controller_parent
        anims = []
        for i, guide_jnt in enumerate(self.guide_joints):
            # name = str(i + 1)
            name = str(i)
            kwargs = {'matrix': pm.xform(guide_jnt, q=True, ws=True,
                                         matrix=True)}

            null = self._create_null(name, parent=parent, **kwargs)
            self.connect_multi_element(
                null, Ae.FK_ANIM_NULLS,
                element_plug_attribute_name=Ae.LIMB_PART_LABEL)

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

import pymel.core as pm
from maya import cmds

from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.pymonk.core.maya.builders.rig_builders.fk_rig_builder\
    import FkRigBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class JawFkRigBuilder(FkRigBuilder):
    @property
    def fix_skin(self):
        return self.limb.fix_skin

    def _create_anims(self):
        """
        Create anim controllers for every guide_joint the limbs has
        """
        first_controller_parent = self._get_first_anim_parent()
        parent = None
        if not self.limb.fk_anim_grp:
            parent = first_controller_parent
        if self.is_valid_left_handed:
            parent = self._create_left_handed_group('anim', parent=parent)

        anims = []
        for i, guide_jnt in enumerate(self.limb.guide_joints):
            name = str(i + 1)
            kwargs = {'matrix': get_world_matrix(f'{guide_jnt}')}
            rotate_order = get_transform_rotate_order(str(guide_jnt))
            null = self._create_null(name, parent=parent,
                                     rotate_order=rotate_order, **kwargs)
            self.connect_multi(null, LimbAttribute.FK_ANIM_NULLS,
                               plug_name=LimbAttribute.LIMB_PART_LABEL)
            parent_controller = anims[-1] if i else first_controller_parent
            anim = self._create_anim(name, parent=null,
                                     parent_anim=parent_controller,
                                     rotate_order=rotate_order, **kwargs)
            anims.append(anim)
            self._duplicate_guide_jnt_shape(guide_jnt, anim)

            # DIRTY FIX - TODO -> CLEAN
            pm.setAttr(null.s, 1, 1, 1)  # Avoid having -1 scales on null

            parent = anim

    def _create_skin_joints(self):
        """
        Create skin joints for every guide_joint the limbs has
        """
        parent = None
        guide_joints = self.limb.guide_joints
        amount = len(guide_joints)
        if amount > 1:
            raise ValueError(f'Expected only 1 guide joint, got: {amount}')

        guide_jnt = guide_joints[0]
        name = str(1)
        guide_jnt_str = str(guide_jnt)
        matrix = get_world_matrix(guide_jnt_str)
        rotate_order = get_transform_rotate_order(guide_jnt_str)

        parent = self._get_skin_joint_parent(parent)
        radius = guide_jnt.radius.get()
        fix_skin = self._create_skin_joint(extra_part='fix',
                                           radius=radius,
                                           parent=parent,
                                           matrix=matrix,
                                           rotate_order=rotate_order,
                                           inverse_scale=False)
        cmds.setAttr(f'{fix_skin}.otherType', 'jaw_fix', type="string")
        self.connect_single(fix_skin, LimbAttribute.FIX_SKIN)

        jaw_skin = self._create_skin_joint(extra_part=name,
                                           radius=radius * .95,
                                           parent=parent, matrix=matrix,
                                           rotate_order=rotate_order,
                                           inverse_scale=False)

    def _create_blend_skin_joints(self):
        """
        for each couple of skin_joints and its parent, create a new
        blend_joint placed like the skin_join that holds an attribute to
        switch between the skin_joint's and its parent's orientation.
        """
        jaw_skin = self.limb.skin_joints[1]
        skin_grp = self.skin_grp

        for i in range(2):
            blend_joint = self._create_joint(
                    f'{i}_blend',
                    parent=skin_grp,
                    radius=jaw_skin.radius.get() * .75,
                    rotate_order=get_transform_rotate_order(str(jaw_skin)),
                    pymonk_type=LimbAttribute.BLEND_SKIN_JOINTS)
            blend_attr = self._blend_matrices(self.fix_skin, jaw_skin,
                                              blend_joint, i,
                                              orient_only=False)

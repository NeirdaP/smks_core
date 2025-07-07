from typing import Union, Tuple

import pymel.core as pm
from pymel.core.nodetypes import NurbsCurve, Transform, Joint

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
from smks_core.src.maya.nodes.xforms.constants import IDENTITY

from smks_core.src.pymonk.core.maya.builders.guide_builders.guide_builder\
    import GuideBuilder
from smks_core.src.pymonk.core.maya.limb_part_tools.enums import FkAnimColor
from smks_core.src.pymonk.core.maya.limb_part_tools.guide_joints.set import (
    reset_left_handed_joint, lock_joint_xforms)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limb_models.decorators import (
    unlock_limb_model)

from smks_core.src.maya.nodes.dag.shapes.colors.utils import set_color

from smks_core.src.maya.rigging.curve_tools import (
    add_shape_scale_factor_attribute)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import (
    MayaRootLimb)
from smks_core.src.pymonk.core.maya.limbs.attributes.root_limb_attributes\
    import RootLimbAttribute
from smks_core.src.python.object_types import check_type


class RootGuideBuilder(GuideBuilder):

    def __init__(self, limb):
        super().__init__(limb)
        self.naming.core_name = ''  # Root specific, remove any core_name

        self.controller_settings = {
            self.first_controller_name : {'color': FkAnimColor.SPECIAL.value},
            self.second_controller_name: {'shape': ShapePreset.ARROW4},
            self.third_controller_name : {'shape': ShapePreset.FLY}}

    @property
    def limb(self) -> MayaRootLimb:
        return self._limb

    @property
    def position_guide(self):
        return self.base_guide

    @property
    def traj_guide(self):
        return self.limb.guides[1]

    @property
    def fly_guide(self):
        return self.limb.guides[2]

    @unlock_limb_model
    def parent_root_model_to_limbs_grp(self):
        """
        Parent root models as a child of limb_grp
        """
        model = self.limb.model
        check_type(self.limb, MayaRootLimb)

        global_limbs_grp = self.root.limbs_grp
        pm.parent(model, global_limbs_grp)
        new_parent = model.getParent()
        assert new_parent == global_limbs_grp, (f'Expected {global_limbs_grp} '
                                                f'to be parent, got: '
                                                f'{new_parent}.')

    def _create_guide_controllers(self):
        for i, guide_joint in enumerate(self.limb.guide_joints):
            extra_part_name = self.controller_names[i]
            ctrl_dict = self.controller_settings.get(extra_part_name)
            if ctrl_dict is None:
                raise NameError(f'Expected a valid extra_part_name, got: '
                                f'{extra_part_name}.')
            color = ctrl_dict.get('color', FkAnimColor.CENTER.value)
            shape_preset = ctrl_dict.get('shape', ShapePreset.SQUARE)
            shapes = self._create_joint_shape(joint=guide_joint,
                                              shape_preset=shape_preset,
                                              color=color)
            LOGGER.debug(f'shapes: {shapes}')
            for shape in shapes:
                check_type(shape, NurbsCurve, 'shape')
                scale_factor_attribute = add_shape_scale_factor_attribute(
                    shape)
                LOGGER.debug(f'scale_factor_attribute: '
                             f'{scale_factor_attribute}')
                for axis in pm.listAttr(scale_factor_attribute)[1:]:
                    node = scale_factor_attribute.node()
                    destination_attribute = f'{node}.{axis}'
                    LOGGER.debug(f'destination_attributes: '
                                 f'{destination_attribute}')
                    pm.connectAttr(guide_joint.radius, destination_attribute)

    def _create_base_or_split_node(self, i):
        """
        Create either a base or a split guide node (to create tip node,
        use _create_tip_node method).
        Args:
            i: node index
        """
        extra_part = self.controller_names[i]
        ctrl_dict = self.controller_settings.get(extra_part)
        guide = self._create_guide_node(i, parent=self.limb.guides_grp)
        if not i:
            self.base_guide = guide
        color = ctrl_dict.get('color', 'yellow')
        set_color(f'{guide}', color)

    def _get_base_or_split_node_extra_part(self, i, side_override):
        if side_override:
            raise ValueError(f'Unexpected side_override {side_override} for '
                             f'RootGuideBuilder.')
        return self.controller_names[i]

    def _create_guide_joints(self):
        parent = self.limb.guide_joints_grp
        for i in range(self.limb.segments):
            guide = self.limb.guides[i]
            # self._create_base_or_split_node(i)

            guide_joint = self._create_guide_joint(
                    i, parent=parent, rotate_order=self.rotate_order)
            pm.parentConstraint(guide, guide_joint)
            parent = guide_joint

            if self.is_valid_left_handed:
                reset_left_handed_joint(guide_joint)
            # guide_joint.t.set(lock=True)
            # guide_joint.r.set(lock=True)
            # guide_joint.s.set(lock=True)
            # guide_joint.v.set(lock=True)
            lock_joint_xforms(guide_joint)


    def _get_default_split_position(self, i, splits):
        """
        Calculate split position base on guide index, splits amount on the
        limbs, limbs direction, limbs up direction and base limbs position.
        Args:
            i:
            splits:

        Returns:
            split 3d position

        """
        length = self.limb.length
        direction = self.limb.direction
        up_direction = self.limb.up_direction
        base_position = self.limb.base_position

        if i in (0, 1):
            return 0, 0, 0
        elif i in (2, 3):
            split_position = [
                (dir_ * length) + _base + (up_ * .02 * length)
                for dir_, up_, _base in zip(direction, up_direction,
                                            base_position)]
            return split_position
        else:
            split_position = [
                (dir_ * length * (i + 1) / splits) + _base +
                (up_ * .02 * length)
                for dir_, up_, _base
                in zip(direction, up_direction, base_position)]
            return split_position

    def _lock_guides(self):
        guides = self.limb.guides[:2]  # do not lock fly_guide
        for guide in guides:
            guide.t.set(lock=True)
            guide.r.set(lock=True)
            guide.v.set(False)


    def _init_guides_grp(self):
        if not self.root.guides_grp:
            rig_root_grp = self.root.rig_root_grp
            guides_grp = self._create_global_group(
                    'guides', parent=rig_root_grp,
                    pymonk_type=RootLimbAttribute.GLOBAL_GUIDE_GRPS)
            self.root.elements.connect.single(guides_grp,
                                              LimbAttribute.GUIDES_GRP)

    def _init_left_handed_guides_grp(self):
        if not self.root.left_handed_guides_grp:
            guides_grp = self.root.guides_grp
            lh_guides_grp = self._create_global_group(
                    'left_handed_guides', parent=guides_grp,
                    pymonk_type=RootLimbAttribute.GLOBAL_GUIDE_GRPS)
            self.root.elements.connect.single(
                    lh_guides_grp, LimbAttribute.LEFT_HANDED_GUIDES_GRP)
            lh_guides_grp.sx.set(-1)

    def _init_guide_joints_grp(self):
        if not self.root.guide_joints_grp:
            guides_grp = self.root.guides_grp
            guide_joints_grp = self._create_global_group(
                'guide_joints', parent=guides_grp,
                pymonk_type=RootLimbAttribute.GLOBAL_GUIDE_GRPS)
            self.root.elements.connect.single(guide_joints_grp,
                                              LimbAttribute.GUIDE_JOINTS_GRP)

    def _init_left_handed_guide_joints_grp(self):
        if not self.root.left_handed_guide_joints_grp:
            parent = self.root.guide_joints_grp
            lh_guide_joints_grp = self._create_global_group(
                'left_handed_guide_joints', parent=parent,
                pymonk_type=RootLimbAttribute.GLOBAL_GUIDE_GRPS)
            # pm.xform(lh_guide_joints_grp, ws=False, m=IDENTITY)  # useless?
            lh_guide_joints_grp.sx.set(-1)

            self.root.elements.connect.single(lh_guide_joints_grp,
                    LimbAttribute.LEFT_HANDED_GUIDE_JOINTS_GRP)

    def _init_guide_helpers_grp(self):
        if not self.root.guide_helpers_grp:
            guides_grp = self.root.guides_grp
            guide_helpers_grp = self._create_global_group(
                    'guide_helpers', parent=guides_grp,
                    pymonk_type=RootLimbAttribute.GLOBAL_GUIDE_GRPS)
            guide_helpers_grp.overrideEnabled.set(1)
            guide_helpers_grp.overrideDisplayType.set(2)
            self.root.elements.connect.single(guide_helpers_grp,
                                              LimbAttribute.GUIDE_HELPERS_GRP)

    def _init_guide_locks_grp(self):
        guide_locks_grp = self.root.guide_locks_grp
        guides_grp = self.root.guides_grp
        if not guide_locks_grp:
            guide_locks_grp = self._create_global_group(
                'guide_locks', parent=guides_grp,
                pymonk_type=RootLimbAttribute.GLOBAL_GUIDE_GRPS)
            self.root.elements.connect.single(guide_locks_grp,
                                              LimbAttribute.GUIDE_LOCKS_GRP)

    def _init_global_guide_groups(self):
        self._init_guides_grp()
        self._init_left_handed_guides_grp()
        self._init_guide_joints_grp()
        self._init_left_handed_guide_joints_grp()
        self._init_guide_helpers_grp()
        self._init_guide_locks_grp()
        self._init_global_msh_grp()

    def _get_split_position(
            self, i: int, splits_amount: int,
            guide_memory: Union[Transform, Joint]=None) \
            -> Tuple[float, float, float]:
        """
        Get split guide position either from optional guide_memory's world
        position, or based on the split guide index and the amount of splits in
        the limbs.
        Args:
            i: split index
            splits_amount: amount of splits in the limbs
            guide_memory: optional maya transform node

        Returns:
            3d vector
        """
        return self.base_position

    def build(self):
        """
        Create one or more guides from limb_loc stored data
        """
        LOGGER.info(f'Building {self}...')

        self._init_rig_root_grp()
        self._init_limbs_grp()
        self.parent_root_model_to_limbs_grp()
        self._check_root_model_parent('a')

        self._check_existing_guides()
        self._init_global_guide_groups()  # root specific

        self._create_and_constrain_guides_and_guide_joints()
        if not len(self.limb.guides) > 1:
            return
        self._create_guide_curve()
        self._place_tip_and_up_guides()
        self._restore_guides_position()
        # self._check_distance_between_guides()
        self._set_guides_display_mode()
        self._lock_guides()

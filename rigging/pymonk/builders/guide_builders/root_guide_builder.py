import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.builders.guide_builders.guide_builder import (
    GuideBuilder)
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_properties import \
    item_limb_property

from smks_core.utils.maya.display import set_color

from smks_core.rigging.curve_tools import add_shape_scale_factor_attribute


class RootGuideBuilder(GuideBuilder):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.name_args['core_name'] = ''

    base_guide = item_limb_property(Ae.BASE_GUIDE, None)

    @property
    def position_guide(self):
        return self.base_guide

    @property
    def traj_guide(self):
        return self.guides[1]

    @property
    def fly_guide(self):
        return self.guides[2]

    def _create_guide_controllers(self):
        for i, guide_joint in enumerate(self.guide_joints):
            extra_part_name = self.controller_names[i]
            ctrl_dict = self.controller_settings.get(extra_part_name)
            if ctrl_dict is None:
                raise NameError(f'Expected a valid extra_part_name, got: '
                                f'{extra_part_name}.')
            color = ctrl_dict.get('color', 'yellow')
            shape_preset = ctrl_dict.get('shape', 'Square')
            shapes = self._create_joint_shape(joint=guide_joint,
                                              shape_preset=shape_preset,
                                              color=color)
            LOGGER.debug(f'shapes: {shapes}')
            for shape in shapes:
                scale_factor_attribute = add_shape_scale_factor_attribute(
                    shape)
                LOGGER.debug(f'scale_factor_attribute: '
                             f'{scale_factor_attribute}')
                for axis in pm.listAttr(scale_factor_attribute)[1:]:
                    destination_attribute = f'{scale_factor_attribute.node()}.'\
                                            f'{axis}'
                    LOGGER.debug(f'destination_attributes: '
                                 f'{destination_attribute}')
                    pm.connectAttr(guide_joint.radius, destination_attribute)

    # def _create_groups(self):
    #     self.guides_root_grp = self._create_global_group('guides_root')
    #     self.guides_grp = self._create_global_group('guides')
    #     self.guide_joints_grp = self._create_global_group('guide_joints')
    #     self.guide_locks_grp = self._create_global_group('guide_locks')
    #     self._create_guide_helpers_grp()

    def _create_guide_node(self, i, parent, radius=1.0):
        return super()._create_guide_node(i, self.guides_grp, radius=radius)

    def _create_base_or_split_node(self, i):
        """
        Create either a base or a split guide node
        (to create tip node, use _create_tip_node method)
        :param i: node index
        """
        extra_part = self.controller_names[i]
        ctrl_dict = self.controller_settings.get(extra_part)
        guide = self._create_guide_node(i, parent=None)
        if not i:
            self.base_guide = guide
        color = ctrl_dict.get('color', 'yellow')
        set_color(guide, color)

    def _get_base_or_split_node_extra_part(self, i, side_override):
        if side_override:
            raise ValueError(f'Unexpected side_override {side_override} for '
                             f'RootGuideBuilder.')
        return self.controller_names[i]

    def _create_guide_joints(self):
        parent = self.guide_joints_grp
        for i in range(self.segments):
            guide = self.guides[i]
            # self._create_base_or_split_node(i)

            guide_joint = self._create_guide_joint(i, parent=parent)
            pm.parentConstraint(guide, guide_joint)
            parent = guide_joint

            guide_joint.t.set(lock=True)
            guide_joint.r.set(lock=True)
            guide_joint.s.set(lock=True)
            guide_joint.v.set(lock=True)

    def _get_default_split_position(self, i, splits_amount):
        """
        Calculate split position base on guide index, splits amount on the
        limbs, limbs direction, limbs up direction and base limbs position.
        :return: split 3d position
        :rtype: list
        """
        if i in (0, 1):
            return 0, 0, 0
        elif i in (2, 3):
            split_position = [
                (dir_ * self.length) + _base + (up_ * .02 * self.length)
                for dir_, up_, _base in zip(self.direction,
                                            self.up_direction,
                                            self.base_position)]
            return split_position
        else:
            split_position = [
                (dir_ * self.length * (i + 1) / splits_amount) + _base +
                (up_ * .02 * self.length)
                for dir_, up_, _base
                in zip(self.direction, self.up_direction, self.base_position)]
            return split_position


    def _lock_guides(self):
        guides = [guide for guide in self.guides if guide != self.fly_guide]
        for guide in guides:
            guide.t.set(lock=True)
            guide.r.set(lock=True)
            guide.v.set(False)

    def build(self):
        """
        Create one or more guides from limb_loc stored data
        """
        LOGGER.info(f'Building {self}...')

        LOGGER.info(f'Parenting root_model {self.root.model}...')
        self._init_global_rig_root_grp()
        self._init_limbs_grp()
        # pm.parent(self.model, self.limbs_grp)
        self.parent_model_to_limbs_grp()
        self._check_root_model_parent('a')

        self._check_existing_guides()
        self._init_global_guide_groups()  # root specific

        self._create_and_constrain_guides_and_guide_joints()
        guide = self.guides[1]
        if not len(self.guides) > 1:
            return
        self._create_guide_curve()
        self._place_tip_and_up_guides()
        self._restore_guides_position()
        # self._check_distance_between_guides()
        self._set_guides_display_mode()
        self._lock_guides()

import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.utils.maya.display import set_color

from smks_core.rigging.curve_tools import add_shape_scale_factor_attribute

from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.builders.guide_builders\
    .base_guide_builder import BaseGuideBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingGuidesError


class RootGuideBuilder(BaseGuideBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(RootGuideBuilder, self).__init__(pymel_limb, limb_settings)
        self.name_args['core_name'] = ''

        self.controller_settings = {
            self.first_controller_name: {'color': 'green'},
            self.second_controller_name: {'shape': 'Arrow4'},
            self.third_controller_name: {'shape': 'Fly'},
        }

    @property
    def position_guide(self):
        return self.guides[0]

    @property
    def traj_guide(self):
        return self.guides[1]

    @property
    def fly_guide(self):
        return self.guides[2]

    global_guides_root_grp = item_root_limb_property('guides_root_grp', None)
    guide_locks_grp = item_root_limb_property('guide_locks_grp', None)

    def _create_guide_controllers(self):
        for i, guide_joint in enumerate(self.guide_joints):
            extra_part = self.controller_names[i]
            ctrl_dict = self.controller_settings.get(extra_part)
            color = ctrl_dict.get('color', 'yellow')
            shape_preset = ctrl_dict.get('shape', 'Square')
            shapes = self._create_joint_shape(joint=guide_joint,
                                              shape_preset=shape_preset,
                                              color=color)
            LOGGER.info(f'shapes: {shapes}')
            for shape in shapes:
                scale_factor_attribute = add_shape_scale_factor_attribute(
                    shape)
                LOGGER.info(f'scale_factor_attribute: {scale_factor_attribute}')
                for axis in pm.listAttr(scale_factor_attribute)[1:]:
                    destination_attribute = f'{scale_factor_attribute.node()}.'\
                                            f'{axis}'
                    LOGGER.info(
                        f'destination_attributes: {destination_attribute}')
                    pm.connectAttr(guide_joint.radius, destination_attribute)

    # def _create_groups(self):
    #     self.guides_root_grp = self._create_global_group('guides_root')
    #     self.guides_grp = self._create_global_group('guides')
    #     self.guide_joints_grp = self._create_global_group('guide_joints')
    #     self.guide_locks_grp = self._create_global_group('guide_locks')
    #     self._create_guide_helpers_grp()

    def _create_guide_node(self, extra_part, parent=None):
        return super(RootGuideBuilder, self)._create_guide_node(
            extra_part, parent=self.guides_grp)

    def _create_base_or_split_node(self, i):
        """
        Create either a base or a split guide node
        (to create tip node, use _create_tip_node method)
        :param i: node index
        """
        extra_part = self.controller_names[i]
        ctrl_dict = self.controller_settings.get(extra_part)
        guide = self._create_guide_node(extra_part=extra_part)
        color = ctrl_dict.get('color', 'yellow')
        set_color(guide, color)

    # def _create_guides(self):
    #     """
    #     Create guides for as many segments as limb has + 1 for the tip guide
    #     :return:
    #     :rtype:
    #     """
    #     for i in range(self.limb_segments):
    #         self._create_base_or_split_node(i)

    def _create_guide_joints(self):
        parent = self.guide_joints_grp
        for i in range(self.limb_segments):
            guide = self.guides[i]
            # self._create_base_or_split_node(i)
            extra_part = self.controller_names[i]
            guide_joint = self._create_guide_joint(
                extra_part, parent=parent,
                pymonk_type=AttributesEnum.GUIDE_JOINTS)
            pm.parentConstraint(guide, guide_joint)
            parent = guide_joint

            guide_joint.t.set(lock=True)
            guide_joint.r.set(lock=True)
            guide_joint.s.set(lock=True)
            guide_joint.v.set(lock=True)

    # def _get_node_position(self, start_position, direction_vector):
    #     return get_end_position(start_position, direction_vector, 1.0)
    #
    # def _place_tip_and_up_guides(self):
    #     """
    #     Place tip and up guides.
    #     """
    #     base_p = self.base_position
    #     for guide, direc in ((self.tip_guide, (0, 1, 0)),
    #                          (self.up_guide, (0, 0, -1))):
    #         pm.xform(guide, ws=True, t=self._get_node_position(base_p, direc))

    def _create_guides(self):
        """
        Create guides for as many segments as limb has + 1 for the tip guide
        :return:
        :rtype:
        """
        pymel_limb = self.pymel_limb
        length = self.length
        limb_segments = self.limb_segments
        limb_type = self.limb_type

        self._create_base_and_split_guides(limb_segments)
        base_guide = self.base_guide

        self._constrain_pymel_limb()

        self._create_tip_and_up_guides(base_guide)
        # if self.limb_type != PymonkEnum.FOOT:
        #     self._create_reverse_foot_guides(
        self._set_guides_color()
        self._place_base_guide()

        guides = self.guides
        base_guide = self.base_guide

        if not len(guides) > 1:
            return

        self._place_tip_and_up_guides()

        splits = self.split_guides
        tip_guide = self.tip_guide
        up_guide = self.up_guide

        self._check_distance_between_guides(base_guide, tip_guide, up_guide,
                                            length, pymel_limb)

    def _lock_guides(self):
        guides = [guide for guide in self.guides if guide != self.fly_guide]
        for guide in guides:
            guide.t.set(lock=True)
            guide.r.set(lock=True)
            # guide.s.set(lock=True)
            if guide != self.base_guide:
                guide.v.set(False)

    def build(self):
        """
                Create one or more guides from limb_loc stored data
                """
        # Check if some guides connected to limb_loc already exist
        if self.guides:
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise ExistingGuidesError(
                'Some guides already exist for Limb {}'.format(self.limb_name))
        self._init_guides_global_groups()
        # self._init_global_groups()
        self._create_guides()
        self._create_guide_joints()
        self._create_guide_controllers()
        self._set_guides_display_mode()
        self._lock_guides()

    def delete(self):
        pass

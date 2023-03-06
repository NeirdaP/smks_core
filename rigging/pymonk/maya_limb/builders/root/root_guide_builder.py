import pymel.core as pm

from smks_core.utils.maya import display

from smks_core.rigging import create
from smks_core.rigging import ACTOR_DIRECTION

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.rigging.pymonk.maya_limb.builders.base_guide_builder import \
    BaseGuideBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingGuidesError


class RootGuideBuilder(BaseGuideBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RootGuideBuilder, self).__init__(pymel_limb, limb_settings)
        self.name_args['core_name'] = ''

    @property
    def first_controller_name(self):
        return self.naming_convention.get_first_controller_name()

    @property
    def second_controller_name(self):
        return self.naming_convention.get_second_controller_name()

    @property
    def third_controller_name(self):
        return self.naming_convention.get_third_controller_name()

    def _create_guides_grp(self):
        """
        create a new group and connect it in the PymelLimb.guides_grp attribute
        """
        self.global_guides_grp = self._create_global_group('guides')

    def _create_guide_helpers_grp(self):
        """
        create a new group and connect it in the PymelLimb.guide_helpers_grp
        attribute
        """
        self.guide_helpers_grp = self._create_global_group('guide_helpers')

        # self.guide_helpers_grp = self._create_group(
        #     'guide_helpers', parent=self.global_guides_grp,
        #     pymonk_type=AttributesEnum.GUIDE_HELPERS_GRP)
        self.guide_helpers_grp.overrideEnabled.set(1)
        self.guide_helpers_grp.overrideDisplayType.set(2)

    def _create_guide_joints_grp(self):
        """
        create a new group and connect it in the PymelLimb.guide_helpers_grp
        attribute
        """
        self.guide_joints_grp = self._create_global_group('guide_joints')
        # LOGGER.info(f'guide_joints_grp: {self.guide_joints_grp}')
        # self.guide_joints_grp = self._create_group(
        #     'guide_joints', parent=self.global_guides_grp,
        #     pymonk_type=AttributesEnum.GUIDE_JOINTS_GRP)

    def _create_groups(self):
        self._create_guides_grp()
        self._create_guide_helpers_grp()
        self._create_guide_joints_grp()

    def _create_guide_node(self, extra_part, parent=None):
        """
        Create a single guide node and connect it ti the pymel_Limb
        Return an appropriate name for specific guide_node, based on the
        current segment value (i) and the total amount of segments the limb has.
        """
        guide = create.frame(parent=self.global_guides_grp,
                             scale=(self.length,) * 3, **self.name_args)
        # Connect new guide to limb_loc specific attribute
        self.pymel_limb.connect_multi_element(guide, AttributesEnum.GUIDES)
        return guide

    def _create_guide_joints(self):
        self._create_joint('', parent=self.guide_joints_grp,
                           pymonk_type=AttributesEnum.GUIDE_JOINTS)

    def _create_guide_controllers(self):
        # actor.actorize()
        # """Create a position and traj anim controllers from selected items."""

        anims = []

        controllers_dict = {
            self.first_controller_name: {'color': 'green'},
            self.second_controller_name: {'shape': 'Arrow4'},
            self.third_controller_name: {'shape': 'Fly'},
        }
        settings = [self.first_controller_name,
                    self.second_controller_name,
                    self.third_controller_name]

        parent = self.global_guides_grp
        for i, core_name in enumerate(settings):
            ctrl_dict = controllers_dict.get(core_name)
            shape_preset = ctrl_dict.get('shape', 'Square')

            null = self._create_null(core_name, parent=parent)
            anim = self._create_controller(
                name=core_name, shape_direction=tuple(ACTOR_DIRECTION),
                shape_preset=shape_preset,
                parent=null)
            parent = anim

            # Set controller color
            color = ctrl_dict.get('color', 'yellow')
            display.set_color(anim, color)

            anims.append(anim)

    def _create_guides(self):
        """
        Create guides for as many segments as limb has + 1 for the tip guide
        :return:
        :rtype:
        """
        pass

    def _parent_groups(self):
        pm.parent(self.guide_helpers_grp, self.global_guides_grp)
        pm.parent(self.guide_joints_grp, self.global_guides_grp)

    def create(self):
        """
        Create one or more guides from limb_loc stored data
        """
        # Check if some guides connected to limb_loc already exist
        if self.guides:
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise ExistingGuidesError(
                'Some guides already exist for Limb {}'.format(self.limb_name))

        self._create_groups()
        self._parent_groups()
        self._create_guides()
        self._create_guide_joints()
        self._create_guide_controllers()

    def post_create(self):
        pass

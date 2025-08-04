import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.src.logging.singletons import LOGGER

from smks_core.src.python.object_types import check_type
from smks_core.src.python.maths.vectors.utils import get_axis_from_vector

from smks_core.src.pymonk.core.builder import Builder
from smks_core.src.pymonk.core.exceptions import PymonkException
from smks_core.src.pymonk.core.exceptions.limbs.limb import (
    MultipleChildrenLimbsError)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import (
    MayaRootLimb)
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs, get_parent_limb)
from smks_core.src.pymonk.core.maya.limb_tools import (
    get_limb_leader, get_limb_followers, get_or_create_mirror_limb)
from smks_core.src.pymonk.core.maya.maya_limb_managers.\
    maya_limb_naming_manager import MayaLimbNamingManager
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb_hierarchy_tools\
    import recursively_get_root_limb

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class MayaLimbCachedProperties(Builder):
    """
    Class that gather all cached properties.
    For each property, if the private attributes are None, they are assigned
    the corresponding value from limb once, resulting in cached values.
    Please use with properties that are not meant to be modified during
    builder runtime.
    """

    def __init__(self, limb: MayaLimb):
        super().__init__(limb)
        check_type(limb, MayaLimb)
        self.allowed_elements.update({LimbAttribute.PROTECTED_ELEMENTS,
                                      LimbAttribute.SYSTEM_NODES,
                                      LimbAttribute.FOLLOWERS,
                                      LimbAttribute.SKIN_JOINTS,
                                      LimbAttribute.FK_ANIMS})
        # cached attributes
        if not self.limb:
            raise PymonkException(f'Expected self.limb, got: {self.limb}')

        self._model = None

        self._parent = None
        self._grand_parent = None
        self._root = None

        self._limbs_grp = None
        self._rig_root_grp = None

        self._aim_vector = None
        self._abs_aim_vector = None
        self._up_vector = None
        self._abs_up_vector = None
        self._third_vector = None
        self._abs_third_vector = None

        self._aim_axis_name = None
        self._abs_aim_axis_name = None

        self._up_axis_name = None

        self._abs_third_axis_name = None

        self._anim_offset_grp = None
        self._radius = None

        self._color = None
        self._ik_color = None
        self._switch_color= None

        self._naming_convention = None

        # Get every necessary information from given limb_loc
        # self.auto_follow = self.auto_follow.get()

        nc = self.convention
        self.first_controller_name = nc.get_first_controller_name()
        self.second_controller_name = nc.get_second_controller_name()
        self.third_controller_name = nc.get_third_controller_name()

        self.base_position = pm.xform(self.limb.model, q=True, ws=True, t=True)

        # from settings
        limb_settings = limb.settings
        if hasattr(limb_settings, 'width'):
            self.width = limb_settings.width
        else:
            self.width = None

        self.naming.core_name = self.unique_label
        self.naming.side = self.side

    @property
    def limb(self) -> MayaLimb:
        if self._limb is None:
            raise PymonkException(f'Expected a limb, got : {self._limb}')
        return self._limb

    @property
    def model(self) -> MayaLimbModel:
        if self._model is None:
            self._model = self.limb.model
        return self._model

    #       ___  __  ___  __   __   __
    # \  / |__  /  `  |  /  \ |__) /__`
    #  \/  |___ \__,  |  \__/ |  \ .__/
    @property
    def aim_vector(self):
        if self._aim_vector is None:
            self._aim_vector = self.limb.aim_vector
        return self._aim_vector

    @property
    def abs_aim_vector(self):
        if self._abs_aim_vector is None:
            self._abs_aim_vector = self.limb.abs_aim_vector
        return self._abs_aim_vector

    @property
    def up_vector(self):
        if self._up_vector is None:
            self._up_vector = self.limb.up_vector
        return self._up_vector

    @property
    def abs_up_vector(self):
        if self._abs_up_vector is None:
            self._abs_up_vector = self.limb.abs_up_vector
        return self._abs_up_vector

    @property
    def third_vector(self):
        """Return the third (neither aim nor up) axis vector."""
        if self._third_vector is None:
            self._third_vector = self.limb.third_vector
        return self._third_vector

    @property
    def abs_third_vector(self):
        """Return the third (neither aim nor up) axis vector."""
        if self._abs_third_vector is None:
            self._abs_third_vector = self.limb.abs_third_vector
        return self._abs_third_vector

    # Axis names
    @property
    def aim_axis_name(self):
        if self._aim_axis_name is None:
            self._aim_axis_name = self.limb.aim_axis_name
        return self._aim_axis_name

    @property
    def abs_aim_axis_name(self):
        if self._abs_aim_axis_name is None:
            self._abs_aim_axis_name = self.limb.abs_aim_axis_name
        return self._abs_aim_axis_name

    @property
    def up_axis_name(self):
        if self._up_axis_name is None:
            self._up_axis_name = self.limb.up_axis_name
        return self._up_axis_name
        # return get_axis_from_vector(self.limb.up_vector)

    @property
    def abs_up_axis_name(self):
        return get_axis_from_vector(self.limb.abs_up_vector)

    @property
    def abs_third_axis_name(self):
        """Return the third (neither aim nor up) axis' name."""
        # major_axes = (self.abs_aim_axis_name, self.abs_up_axis_name)
        # for axis in AXES:
        #     if axis not in major_axes:
        #         return axis
        if self._abs_third_axis_name is None:
            self._abs_third_axis_name = self.limb.abs_third_axis_name
        return self.limb.abs_third_axis_name

    @property
    def sections(self):
        return self.limb.sections

    @property
    def unique_label(self):
        return self.limb.unique_label

    @property
    def shape_direction(self):
        return self.limb.aim_vector

    @property
    def color(self):
        if self._color is None:
            self._color = self.limb.color
        return self._color

    @property
    def ik_color(self):
        if self._ik_color is None:
            self._ik_color = self.limb.ik_color
        return self._ik_color

    @property
    def switch_color(self):
        if self._switch_color is None:
            self._switch_color = self.limb.switch_color
        return self._switch_color

    @property
    def naming_convention(self):
        if self._naming_convention is None:
            self._naming_convention = self.limb.naming_convention
        return self._naming_convention

    @property
    def rig_root_grp(self):
        if self._rig_root_grp is None:
            self._rig_root_grp = self.root.rig_root_grp
        return self._rig_root_grp

    @property
    def limbs_grp(self) -> Transform:
        if self._limbs_grp is None:
            self._limbs_grp = self.root.limbs_grp
        return self._limbs_grp

    @property
    def root_system_grp(self):
        return self.root.system_grp

    @property
    def root_msh_grp(self):
        return self.root.msh_grp

    @property
    def limb_system_grp(self):
        return self.limb.system_grp

    @property
    def limb_msh_grp(self):
        LOGGER.info(f'Accessing {self.limb}.msh_grp')
        return self.limb.msh_grp

    #         ___  __        __   __
    # |__| | |__  |__)  /\  |__) /  ` |__| \ /
    # |  | | |___ |  \ /~~\ |  \ \__, |  |  |
    @property
    def parent(self) -> MayaLimb:
        if self._parent is None:
            # self._parent = recursively_get_root_limb(self.limb)
            self._parent = get_parent_limb(self.limb)
        return self._parent

    @property
    def grand_parent(self) -> MayaLimb:
        if self._grand_parent is None:
            # self._parent = recursively_get_root_limb(self.limb)
            self._grand_parent = get_parent_limb(self.parent)
        return self._grand_parent

    @property
    def root(self) -> MayaRootLimb:
        if self._root is None:
            self._root = recursively_get_root_limb(self.limb)
        return self._root

    @property
    def child(self):
        # children = self.limb.children
        children = get_children_limbs(self.limb)
        if not children:
            return None
        if len(children) > 1:
            raise MultipleChildrenLimbsError(
                    f'{self} has more than one child.')
        return children[0]

    @property
    def leader(self):
        return get_limb_leader(self.limb)

    @property
    def followers(self):
        return get_limb_followers(self.limb)

    @property
    def mirror_limb(self):
        return get_or_create_mirror_limb(self.root, self.limb)

    @property
    def display_anim(self) -> Transform:
        """Return position_anim"""
        return self.root.fk_anims[0]

    @property
    def tip_guide(self):
        return self.limb.tip_guide

    @property
    def tip_guide_name(self) -> str:
        return str(self.limb.tip_guide)

    @property
    def guide_joints(self):
        return self.limb.guide_joints

    @property
    def radius(self):
        if self._radius is None:
            self._radius = self.limb.radius
        return self._radius

    @property
    def anim_offset_grp(self):
        if self._anim_offset_grp is None:
            self._anim_offset_grp = self.limb.anim_offset_grp
        return self._anim_offset_grp

    @property
    def naming(self) -> MayaLimbNamingManager:
        if self._naming is None:
            self._naming = MayaLimbNamingManager(self.limb)
        return self._naming

    @property
    def fk_joints(self):
        if self._fk_joints is None:
            self._fk_joints = self.limb.fk_joints
        return self._fk_joints

    @property
    def fk_joint(self):
        return self.fk_joints[0]

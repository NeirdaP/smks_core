import pymel.core as pm
from pymel.core.nodetypes import Joint

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.attributes.get.cmds import \
    get_transform_rotate_order
from smks_core.src.maya.nodes.dag.shapes.colors.utils import set_color
from smks_core.src.maya.nodes.dag.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.xforms.api.vectors import (
    get_lines_intersection_point)
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.maya.nodes.xforms.pymel import get_closest_axis
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.exceptions.builders import SegmentsError
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.rig_builder import (
    RigBuilder)
from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_maya_limb_of_build_type)
from smks_core.src.pymonk.core.maya.limbs.attributes.eye_limb_attributes\
    import EyeLimbAttribute
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_eye_limb import MayaEyeLimb
from smks_core.src.python.maths.vectors.utils import (
    get_distance_between_positions)


class EyeRigBuilder(RigBuilder):
    def __init__(self, limb: MayaEyeLimb):
        super().__init__(limb)
        self._eye_ray_length = None
        self._anim_null = None
        self._aim_anim = None
        self._aim_anim_null = None
        self._aim_anim_orig_null = None
        self._eyes_anim = None
        self._aim_skin_joint = None

    # region Properties
    @property
    def limb(self) -> MayaEyeLimb:
        return self._limb

    @property
    def eye_ray_length(self):
        return self._eye_ray_length

    @property
    def eye_system_skin(self) -> Joint:
        return self.limb.eye_system_skin

    @eye_system_skin.setter
    def eye_system_skin(self, eye_skin: Joint):
        self.limb.connect_single(eye_skin, EyeLimbAttribute.EYE_SYSTEM_SKIN)

    @property
    def anim_null(self):
        if not self._anim_null:
            self._anim_null = self.limb.anim_null
        return self._anim_null

    @anim_null.setter
    def anim_null(self, anim_null):
        self.limb.connect_single(anim_null, LimbAttribute.ANIM_NULL)

    @property
    def aim_anim_orig_null(self):
        if not self._aim_anim_orig_null:
            self._aim_anim_orig_null = self.limb.aim_anim_orig_null
        return self._aim_anim_orig_null

    @aim_anim_orig_null.setter
    def aim_anim_orig_null(self, anim_null):
        self.limb.connect_single(anim_null, LimbAttribute.AIM_ANIM_ORIG_NULL)

    @property
    def aim_anim(self):
        if not self._aim_anim:
            self._aim_anim =  self.limb.aim_anim
        return self._aim_anim

    @aim_anim.setter
    def aim_anim(self, aim_anim):
        self.limb.connect_single(aim_anim, LimbAttribute.AIM_ANIM)

    @property
    def aim_anim_null(self):
        return self._aim_anim_null

    @aim_anim_null.setter
    def aim_anim_null(self, aim_anim_null):
        self._aim_anim_null = aim_anim_null

    @property
    def eyes_anim(self):
        if self._eyes_anim is None:
            self._eyes_anim = self._get_eyes_anim()
        return self._eyes_anim

    @property
    def aim_skin_joint(self):
        return self._aim_skin_joint

    @property
    def aim_anim_name(self) -> str:
        return str(self.aim_anim)
    # endregion

    # region Public Methods
    @log_build
    def build(self):
        # LOGGER.info(f'{get_(1)}Building rig for: {self} ...')
        self._add_skin_system()
        self._add_aim_system()
        # LOGGER.info(f'Done building rig for {self}.\n')
    # endregion

    # region Private Methods
    def _get_eyes_anim_deprecated(self):
        """
        Deprecated - This requires to parent left and right eye under eyes limb
        """
        return self._get_first_anim_parent()  # bad design

    @staticmethod
    def _get_eyes_anim():
        eyes_limb = get_maya_limb_of_build_type(PymonkEnum.EYES)
        eyes_anims = eyes_limb.fk_anims
        assert len(eyes_anims) == 1, (f'Expected exactly 1 eyes_anim, got: '
                                      f'{eyes_anims}')
        return eyes_limb.fk_anims[0]

    def _get_eye_ray_length(self):

        eyes_anim = self.eyes_anim
        kwargs = {'q': True, 'ws': True, 't': True}
        eye_center = pm.xform(self.model, **kwargs)
        eyes_center = pm.xform(eyes_anim, **kwargs)
        eye_tip = pm.xform(self.tip_guide, **kwargs)
        eyes_x_offset = [origin + offset for origin, offset
                         in zip(eyes_center, [1, 0, 0])]
        intersection = get_lines_intersection_point(eye_center, eye_tip,
                                                    eyes_center, eyes_x_offset)
        return get_distance_between_positions(eye_center, intersection)

    def _create_aim_anim(self):
        """Create aim_anim and it parent nulls."""
        aim_vector = self.aim_vector
        color = self.color
        shape_scale = (self.radius,) * 3
        guide_joint_str = str(self.guide_joint)
        matrix = get_world_matrix(guide_joint_str)
        rotate_order = get_transform_rotate_order(guide_joint_str)
        eyes_anim = self.eyes_anim

        self.aim_anim_orig_null = self._create_null('aim_anim_orig',
                                                    parent=eyes_anim,
                                                    matrix=matrix,
                                                    rotate_order=rotate_order)
        self.aim_anim_null = self._create_null('aim_anim',
                                               parent=self.aim_anim_orig_null,
                                               matrix=matrix,
                                               rotate_order=rotate_order)
        self.aim_anim = self._create_anim('aim',
                                          parent=self.aim_anim_null,
                                          shape_preset=ShapePreset.SQUARE,
                                          shape_direction=aim_vector,
                                          scale=shape_scale, matrix=matrix,
                                          rotate_order=rotate_order,
                                          pymonk_type=LimbAttribute.IK_ANIMS)
        set_color(f'{self.aim_anim}', color)

    def _place_aim_anim_null(self):
        """Place aim_anim_null based on a projection of eye ray onto eyes."""
        self._eye_ray_length = self._get_eye_ray_length()
        self.aim_anim_null.translate.set([_ * self.eye_ray_length
                                          for _ in self.aim_vector])

    def _create_aim_anim_loc(self):
        """
        Create an aim_anim_loc system to track inherited transformations from
        the eyes_anim controller added to the aim_anim_loc
        """
        eyes_anim = self._get_first_anim_parent()  # TODO - improve filter
        eyes_anim_null = eyes_anim.getParent()
        self.aim_anim_loc_null = self._create_null('aim_anim_loc',
                                                   parent=eyes_anim_null)
        self.aim_anim_loc = self._create_locator('aim_anim',
                                                 parent=self.aim_anim_loc_null)

        matrix = pm.xform(self.aim_anim, q=True, ws=True, matrix=True)
        pm.xform(self.aim_anim_loc_null, ws=True, m=matrix)

        LOGGER.debug(f'self.aim_anim_loc_null: {self.aim_anim_loc_null}')
        LOGGER.debug(f'self.aim_anim_loc: {self.aim_anim_loc}')

        pm.parentConstraint(self.aim_anim, self.aim_anim_loc)

    def _create_aim_system_grp(self):
        self.aim_system_grp = self._create_group('aim_system')
        pm.parent(self.aim_system_grp, self.limb_system_grp)

    # def _create_aim_loc_old(self):
    #     self.aim_loc = self._create_locator('eye_aim')
    #
    #     offset = (0, ) * 3
    #
    #     self.aim_loc_null = self._create_null('aim_loc')
    #
    #     pm.parent(self.aim_loc, self.aim_loc_null)
    #     pm.parent(self.aim_loc_null, self.aim_system_grp)
    #
    #     old_offset = [a + b * self.limb.radius
    #                   for a, b in zip(offset, self.aim_vector)]
    #
    #     offset = [_ * self.eye_ray_length for _ in self.aim_vector]
    #
    #     pm.move(*offset, self.aim_loc_null, objectSpace=True, relative=True)
    #     pm.connectAttr(self.aim_anim_loc.t, self.aim_loc.t)
    #     pm.connectAttr(self.aim_anim_null.t, self.aim_loc_null.t)

    # def _create_up_loc_old(self):
    #     self.up_loc = self._create_locator('eye_up')
    #     pm.parent(self.up_loc, self.aim_system_grp)
    #
    #     offset = (0, ) * 3
    #     up_axis = get_closest_axis(self.limb.model,
    #                                ignore_axis=self.aim_vector,
    #                                target_world_axis=self.up_vector)
    #
    #     offset = [a + b * self.limb.radius for a, b in zip(offset, up_axis)]
    #     pm.move(*offset, self.up_loc, objectSpace=True, relative=True)

    def _create_up_loc(self):
        matrix = get_world_matrix(str(self.limb.guide_joints[0]))
        self.up_loc = self._create_locator('eye_up', matrix=matrix)

        pm.parent(self.up_loc, self.limb.fk_anims[-1])

        offset = (0, ) * 3
        up_axis = get_closest_axis(self.limb.model,
                                   ignore_axis=self.aim_vector,
                                   target_world_axis=self.up_vector)

        offset = [a + b * self.limb.radius for a, b in zip(offset, up_axis)]
        pm.move(*offset, self.up_loc, objectSpace=True, relative=True)

    def _connect_aim_system(self):
        aim_vector = self.aim_vector
        up_vector = self.up_vector
        base_anim = self.limb.fk_anims[0]
        base_skin_joint = self.limb.skin_joints[0]
        aim_skin_joint = self.aim_skin_joint
        eye_system_skin = self.eye_system_skin
        aim_anim = self.aim_anim
        up_loc = self.up_loc

        LOGGER.debug(f'aim_anim: {aim_anim}')
        LOGGER.debug(f'eye_skin: {eye_system_skin}')
        LOGGER.debug(f"pm.aimConstraint('{aim_anim}', '{aim_skin_joint}', "
                     f"aimVector={aim_vector}, upVector={up_vector}, "
                     f"worldUpType='object', worldUpObject='{up_loc}')")
        pm.pointConstraint(base_anim, base_skin_joint, mo=False)
        pm.aimConstraint(aim_anim, aim_skin_joint,
                         aimVector=aim_vector,
                         upVector=up_vector,
                         worldUpType='object',
                         worldUpObject=up_loc)
        aim_skin_joint.r.connect(eye_system_skin.r)

    def _create_skin_joints(self):
        """
        Create skin joints for every guide_joint the limbs has
        """
        guide_joints = self.limb.guide_joints
        amount = len(guide_joints)
        if not amount == 1:
            raise SegmentsError(f'Expected exactly one guide_joint, got: '
                                f'{amount}')

        guide_joint = guide_joints[0]
        guide_joint_str = f'{guide_joint}'
        matrix = get_world_matrix(guide_joint_str)
        rotate_order = get_transform_rotate_order(guide_joint_str)
        name = '1'
        radius = guide_joint.radius.get()
        parent = self._get_skin_joint_parent(name,
                                             parent=None,
                                             matrix=matrix,
                                             rotate_order=rotate_order)
        parent = self._create_skin_joint(name,
                                         radius=radius,
                                         parent=parent,
                                         matrix=matrix,
                                         rotate_order=rotate_order)
        self._aim_skin_joint = self._create_skin_joint(
                'aim',
                radius=radius * .75,
                parent=parent,
                matrix=matrix,
                rotate_order=rotate_order)

    def _add_skin_system(self):
        self._create_skin_system_grp()
        self._create_skin_joints()
        self.eye_system_skin = self._create_base_joint(
                '', radius=self.radius, parent=self.skin_system_grp)

    def _create_skin_system_grp(self):
        self.skin_system_grp = self._create_group('skin_system')
        pm.parent(self.skin_system_grp, self.root_system_grp)

    def _add_aim_system(self):
        self._create_anims()
        self._create_aim_anim()
        self._place_aim_anim_null()
        # self._create_aim_anim_loc()
        self._create_aim_system_grp()
        # self._create_aim_loc()
        self._create_up_loc()
        self._connect_aim_system()
    # endregion

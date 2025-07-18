import pymel.core as pm
from pymel.core.nodetypes import Joint

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.nodes.xforms.api.vectors import (
    get_lines_intersection_point)
from smks_core.src.maya.nodes.xforms.cmds import (get_world_matrix,
                                                  get_world_position)
from smks_core.src.maya.nodes.xforms.utils import get_closest_axis
from smks_core.src.pymonk.core.exceptions.builders import SegmentsError
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.ik_rig_builder\
    import IkRigBuilder
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.get import (
    get_eyes_anim)
from smks_core.src.pymonk.core.maya.limbs.attributes.eye_limb_attributes\
    import EyeLimbAttribute
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_eye_limb import MayaEyeLimb
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.maths.vectors.utils import (
    get_distance_between_positions)


class EyeIkRigBuilder(IkRigBuilder):
    def __init__(self, limb: MayaEyeLimb):
        super().__init__(limb)
        self._eye_ray_length = None
        self._anim_null = None
        self._aim_anim = None
        self._aim_anim_null = None
        self._aim_anim_orig_null = None
        self._eyes_anim = None
        self._aim_skin_joint = None

    # region Proparties
    @property
    def limb(self) -> MayaEyeLimb:
        return self._limb

    @property
    def eyes_anim(self):
        if self._eyes_anim is None:
            self._eyes_anim = get_eyes_anim()
        return self._eyes_anim

    @property
    def eye_ray_length(self):
        if self._eye_ray_length is None:
            self._eye_ray_length = self._get_eye_ray_length()
        return self._eye_ray_length

    @property
    def aim_skin_joint(self):
        return self._aim_skin_joint

    @property
    def aim_anim(self):
        if not self._aim_anim:
            self._aim_anim =  self.limb.aim_anim
        return self._aim_anim

    @aim_anim.setter
    def aim_anim(self, aim_anim):
        self.limb.connect_single(aim_anim, LimbAttribute.AIM_ANIM)

    @property
    def aim_anim_name(self) -> str:
        return str(self.aim_anim)

    @property
    def eye_system_skin(self) -> Joint:
        return self.limb.eye_system_skin

    @eye_system_skin.setter
    def eye_system_skin(self, eye_skin: Joint):
        self.limb.connect_single(eye_skin, EyeLimbAttribute.EYE_SYSTEM_SKIN)

    @property
    def fk_orient_anim(self):
        return self.limb.get_single(EyeLimbAttribute.FK_ORIENT_ANIM)
    # endregion

    # region Public Methods
    @log_build
    def build(self):
        self._init_attributes()
        self._rig_fk_attr()
        self._create_switch_anim()
        self._create_up_loc()
        self._create_aim_anim()
        self._place_aim_anim_null()
        self._create_aim_system_grp()

        self._create_remote_skin_system_grp()
        self._create_aim_skin_joint()
        self._connect_aim_system()
    # endregion

    # region Private Methods
    def _place_switch_anim_null(self, switch_anim_null, length):
        self._offset_item_along_axis(switch_anim_null, self.abs_third_vector,
                                     length)
        pm.xform(switch_anim_null, ws=True, ro=(0, 0, 0))

    def _get_eye_ray_length(self):
        # eyes_anim = self.eyes_anim
        # kwargs = {'q': True, 'ws': True, 't': True}
        # eye_center = pm.xform(self.model, **kwargs)
        # eyes_center = pm.xform(eyes_anim, **kwargs)
        # eye_tip = pm.xform(self.tip_guide, **kwargs)
        # eyes_x_offset = [origin + offset for origin, offset in
        #                  zip(eyes_center, [1, 0, 0])]

        eye_center = get_world_position(self.model_name)
        eyes_center = get_world_position(str(self.eyes_anim))
        eye_tip = get_world_position(self.tip_guide_name)
        x_offset = Vector3(1, 0, 0)
        eyes_x_offset = eyes_center + x_offset
        intersection = get_lines_intersection_point(eye_center, eye_tip,
                                                    eyes_center, eyes_x_offset)
        return get_distance_between_positions(eye_center, intersection)

    def _create_up_loc(self):
        """Create and up locator for the aim constraint"""
        guide_joint_name = self.guide_joint_name
        matrix = get_world_matrix(guide_joint_name)
        self.up_loc = self._create_locator('eye_up', matrix=matrix)

        pm.parent(self.up_loc, self.first_fk_anim)

        offset = (0, ) * 3
        up_axis = get_closest_axis(guide_joint_name,
                                   ignore_axis=self.aim_vector,
                                   target_world_axis=self.up_vector)

        offset = [a + b * self.limb.radius for a, b in zip(offset, up_axis)]
        pm.move(*offset, self.up_loc, objectSpace=True, relative=True)

    def _create_aim_anim(self):
        """Create aim_anim and it parent nulls."""
        aim_vector = self.aim_vector
        color = self.color
        shape_scale = (self.radius,) * 3
        guide_joint_name = self.guide_joint_name
        matrix = get_world_matrix(guide_joint_name)
        rotate_order = get_transform_rotate_order(guide_joint_name)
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
                                          scale=shape_scale,
                                          color=color,
                                          matrix=matrix,
                                          rotate_order=rotate_order,
                                          pymonk_type=LimbAttribute.IK_ANIMS)

    def _place_aim_anim_null(self):
        """Place aim_anim_null based on a projection of eye ray onto eyes."""
        self.aim_anim_null.translate.set([_ * self.eye_ray_length
                                          for _ in self.aim_vector])

    def _create_aim_system_grp(self):
        self.aim_system_grp = self._create_group('aim_system')
        pm.parent(self.aim_system_grp, self.limb_system_grp)

    def _create_remote_skin_system_grp(self):
        """
        Eye has a particular setup where the rotation is remotely applied
        pre-deformation, to a geometry at the world's origin.
        """
        skin_system_grp = self._create_group('skin_system',
                                             parent=self.limb_system_grp)
        pm.parent(skin_system_grp, self.root_system_grp)

        self.eye_system_skin = self._create_base_joint('system_rotation',
                radius=self.radius, parent=skin_system_grp)

    def _create_aim_skin_joint(self):
        guide_joints = self.limb.guide_joints
        amount = len(guide_joints)
        if not amount == 1:
            raise SegmentsError(f'Expected exactly one guide_joint, got: '
                                f'{amount}')
        self._aim_skin_joint = self._create_single_sided_skin_joint(
                index=1,
                guide_jnt=guide_joints[0],
                rig_mode=self.limb.rig_mode,
                parent=self.skin_joints[0],
                extra_part='aim',
                radius_factor=.75,
                inverse_scale=False)

        # fix left-handed
        self.aim_skin_joint.jo.set(0, 0, 0)
        self.aim_skin_joint.scale.set(1, 1, 1)

    def _connect_aim_system(self):
        aim_vector = self.aim_vector
        up_vector = self.up_vector
        base_anim = self.first_fk_anim
        base_skin_joint = self.first_skin_joint
        aim_skin_joint = self.aim_skin_joint
        eye_system_skin = self.eye_system_skin
        aim_anim = self.aim_anim
        up_loc = self.up_loc
        fk_orient_anim = self.fk_orient_anim

        LOGGER.info(f'aim_anim: {aim_anim}')
        LOGGER.info(f'eye_skin: {eye_system_skin}')
        LOGGER.info(f"pm.aimConstraint('{aim_anim}', '{aim_skin_joint}', "
                     f"aimVector={aim_vector}, upVector={up_vector}, "
                     f"worldUpType='object', worldUpObject='{up_loc}')")
        pm.pointConstraint(base_anim, base_skin_joint, mo=False)
        pm.aimConstraint(aim_anim, aim_skin_joint,
                         aimVector=aim_vector,
                         upVector=up_vector,
                         worldUpType='object',
                         worldUpObject=up_loc)

        # aim_skin_joint.r.connect(eye_system_skin.r)

        blended_rot = self._get_blended_double3_attr(
                aim_skin_joint, fk_orient_anim, attr='r',
                blender=self.switch_anim.ik, extra_part='switch')
        pm.connectAttr(blended_rot, eye_system_skin.r)

    # endregion

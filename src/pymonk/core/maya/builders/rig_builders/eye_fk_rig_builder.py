# Pymel
import pymel.core as pm
from pymel.core.nodetypes import Joint

from smks_core.src.colors.data_formats import Color
# Core
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.core.maya.builders.rig_builders.fk_rig_builder\
    import FkRigBuilder
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.get import (
    get_eyes_anim)

# Core - Python - Math - Vectors
from smks_core.src.python.maths.vectors.utils import (
    get_distance_between_positions)

# Core - Maya
from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.nodes.xforms.api.vectors import (
    get_lines_intersection_point)
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix

# Core - Pymonk
from smks_core.src.pymonk.core.exceptions.builders import SegmentsError

# Core - Pymonk - Maya
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.limbs.attributes.eye_limb_attributes\
    import EyeLimbAttribute
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_eye_limb import MayaEyeLimb


class EyeFkRigBuilder(FkRigBuilder):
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
        if self._eye_ray_length is None:
            self._eye_ray_length = self._get_eye_ray_length()
        return self._eye_ray_length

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
            self._eyes_anim = get_eyes_anim()
        return self._eyes_anim

    @property
    def aim_skin_joint(self):
        return self._aim_skin_joint

    @property
    def aim_anim_name(self) -> str:
        return str(self.aim_anim)

    @property
    def guide_jnt(self):
        return self.limb.guide_joints[0]

    @property
    def fk_orient_anim(self):
        return self.limb.get_single(EyeLimbAttribute.FK_ORIENT_ANIM)
    # endregion

    # region Public Methods
    @log_build
    def build(self):
        self._init_attributes()
        self._create_skin_joints()
        self._create_anims()
        self._create_fk_orient_anim()
    # endregion

    # region Private Methods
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

    def _create_single_sided_skin_joints(self):
        """
        Overrides _BaseRigBuilder._create_single_sided_skin_joint to apply
        only on a single guide_jnt since eyes are not meant to have more
        than 1 segment, and create two separate joints from this single
        guide_jnt.
        Raises:
            SegmentsError: if self.limb has not exactly 1 guide_joint
        """
        guide_joints = self.limb.guide_joints
        amount = len(guide_joints)
        if not amount == 1:
            raise SegmentsError(f'Expected exactly one guide_joint, got: '
                                f'{amount}')

        guide_jnt = guide_joints[0]
        rig_mode = self.limb.rig_mode
        eye_skin = self._create_single_sided_skin_joint(
                index=0, guide_jnt=guide_jnt, rig_mode=rig_mode, parent=None)


    def _create_fk_orient_null_and_anim(
            self, index: int, guide_jnt: Joint,
            shape_preset: ShapePreset=ShapePreset.LINE, scale=(1.0, 1.0, 1.0),
            color: Color=None,
            parent=None):
        name = str(index + 1)
        kwargs = {'matrix': get_world_matrix(f'{guide_jnt}')}
        rotate_order = get_transform_rotate_order(str(guide_jnt))
        null = self._create_null(name, parent=parent,
                                 rotate_order=rotate_order, **kwargs)
        self.connect_multi(null, LimbAttribute.FK_ANIM_NULLS,
                           plug_name=LimbAttribute.LIMB_PART_LABEL)
        anim = self._create_anim(name, parent=null,
                                 parent_anim=parent, shape_preset=shape_preset,
                                 scale=scale,
                                 color=color,
                                 rotate_order=rotate_order, **kwargs)
        # self._duplicate_guide_jnt_shape(guide_jnt, anim)

        # DIRTY FIX - TODO -> CLEAN
        pm.setAttr(null.s, 1, 1, 1)  # Avoid having -1 scales on null
        return anim

    def _create_fk_orient_anim(self):
        fk_orient_anim = self._create_fk_orient_null_and_anim(
                index=1,
                guide_jnt=self.guide_jnt,
                scale=(self.eye_ray_length,) * 3,
                color=self.color,
                shape_preset=ShapePreset.LINE,
                parent=self.first_fk_anim)
        self.connect_single(fk_orient_anim, EyeLimbAttribute.FK_ORIENT_ANIM)
        return fk_orient_anim
    # endregion

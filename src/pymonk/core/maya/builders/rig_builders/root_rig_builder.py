import pymel.core as pm

from smks_core.src.logging import LOGGER, Indent
from smks_core.src.maya.nodes.attributes.get.cmds import \
    get_transform_rotate_order
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.maya.nodes.xforms.enums import RotateOrder
from smks_core.src.maya.rigging.actor_config import ActorizeModes

from smks_core.src.maya.rigging.attributes.add import add_scale_attributes
from smks_core.src.maya.rigging.connections import (
    get_xform_incoming_connection_nodes)

from smks_core.src.pymonk.core.maya.builders.decorators import log_build

from smks_core.src.pymonk.core.maya.builders.rig_builders.rig_builder import (
    RigBuilder)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import (
    MayaRootLimb)
from smks_core.src.pymonk.core.maya.limbs.attributes.root_limb_attributes\
    import RootLimbAttribute


class RootRigBuilder(RigBuilder):

    def __init__(self, limb: MayaRootLimb):
        super().__init__(limb)
        self.allowed_elements.update({RootLimbAttribute.GLOBAL_GROUPS,
                                      LimbAttribute.ANIM_SETS,
                                      LimbAttribute.REMOTE_SKIN_JOINTS})
        self.naming.core_name = ''

    # region Properties
    @property
    def global_scale_null(self):
        return self.root.global_scale_grp

    @property
    def remote_skin_grp(self):
        return self.root.remote_skin_grp

    @property
    def position_anim(self):
        return self.limb.fk_anims[0]

    @property
    def position_anim_name(self):
        return f'{self.position_anim}'
    # endregion

    # region Public Method
    @log_build
    def build(self):
        # self._pre_build()
        self._init_global_rig_groups()
        self._initialize_fix_skin()
        # self._create_skin_joints()
        self._create_anims()
        self._connect_global_scale()

        self._add_global_level_of_detail()
        self._connect_global_msh_grp_visibility()
        add_scale_attributes(self.position_anim)

        self.root.set_animation_mode()

        self._create_or_update_limb_anim_set()
        try:
            self._add_last_root_anim_to_gpu_controller_set()
        except Exception as e:
            LOGGER.warning(str(e))
        # self._post_build()

    def actorize_msh_grp(self, mode=None):
        if mode is None:
            mode = ActorizeModes.CONSTRAINTS

        last_root_controller = self.root.last_root_controller
        msh_grp = self.root.msh_grp
        if mode is ActorizeModes.MATRIX:
            LOGGER.info('Actorizing msh grp with matrix connections...')
            self._matrix_constraint(last_root_controller, [msh_grp,], mo=True)
        elif mode is ActorizeModes.CONSTRAINTS:
            LOGGER.info('Actorizing msh grp with constraints...')
            args = (last_root_controller, msh_grp)
            pm.parentConstraint(*args, maintainOffset=True)
            pm.scaleConstraint(*args, maintainOffset=True)

    def unactorize_msh_grp(self):
        """
        Delete any incoming node connected to the global_msh_grp's xform
        attributes (tx, ty, tz, rx, ry, rz, sx, sy, sz) to avoid geometries
        offset (especially when the fly is not at the identity).
        """
        try:
            msh_grp = self.root.msh_grp
            rig_root_grp = self.root.rig_root_grp
        except MissingLimbModelAttributeError as e:
            LOGGER.info(str(e))
            return
        # self._parent_transforms(msh_grp, rig_root_grp, unlock=True)

        incoming_connection_nodes = get_xform_incoming_connection_nodes(
                msh_grp)
        pm.delete(incoming_connection_nodes)
    # endregion

    # region Private Methods
    def _init_global_rig_groups(self):
        self._init_root_system_grp()
        self._init_global_skin_grp()
        self._init_global_scale_grp()
        self._init_global_remote_skin_grp()
        self._init_global_blend_skin_grp()
        self._init_global_anim_grp()

    def _initialize_fix_skin(self):
        LOGGER.info('Initializing fix_skin...')
        rotate_order = get_transform_rotate_order(self.guide_joint_name)
        fix_skin = self._create_remote_skin_joint('fix',
                                                  parent=self.remote_skin_grp,
                                                  rotate_order=rotate_order)
        LOGGER.info(f'fix_skin: {fix_skin}')
        self.connect_single(fix_skin, LimbAttribute.FIX_SKIN)

    def _create_anims(self):
        """
        Create anim controllers for every guide_joint the limbs has
        """
        parent = self._get_first_anim_parent()
        for i, guide_jnt in enumerate(self.limb.guide_joints):
            guide_jnt_str = str(guide_jnt)
            matrix = get_world_matrix(guide_jnt_str)
            rotate_order = get_transform_rotate_order(guide_jnt_str)
            null = self._create_null(self.controller_names[i],
                                     parent=parent,
                                     matrix=matrix,
                                     rotate_order=rotate_order)
            controller = self._create_anim(self.controller_names[i],
                                           parent=null,
                                           matrix=matrix,
                                           level_of_detail=0,
                                           rotate_order=rotate_order)
            self._duplicate_guide_jnt_shape(guide_jnt, controller)
            parent = controller

    def _connect_global_scale(self):
        """Use position_anim to constraint global_scale_null's scale."""
        pm.scaleConstraint(self.limb.anims[0], self.global_scale_null)

    def _connect_global_msh_grp_visibility(self):
        geometry_visibility_attr = add_model_attribute(
                self.position_anim_name, LimbAttribute.GEOMETRY_VISIBILITY)
        geometry_visibility_attr.connect(self.root_msh_grp.v)

    def _add_global_level_of_detail(self):
        lod_attr = add_model_attribute(self.position_anim_name,
                                       LimbAttribute.LEVEL_OF_DETAIL)

        lod_grp = self._create_group(LimbAttribute.LEVEL_OF_DETAIL,
                                     parent=self.root_system_grp)
        self.connect_single(lod_grp, RootLimbAttribute.LEVEL_OF_DETAIL_GRP)
        lod_grp_name = str(lod_grp)

        for i, attr_model in enumerate([LimbAttribute.LEVEL_OF_DETAIL_1,
                                  LimbAttribute.LEVEL_OF_DETAIL_2,
                                  LimbAttribute.LEVEL_OF_DETAIL_3]):
            n = i + 1
            attr = add_model_attribute(lod_grp_name, attr_model)
            cnd = self._create_node(MayaDgType.CONDITION, extra_part=f'lod{n}')
            lod_attr.connect(cnd.firstTerm)  # connect input integer value
            cnd.operation.set(3)  # Greater or Equal mode
            cnd.secondTerm.set(n)  # 1, 2 or 3
            cnd.colorIfTrueR.set(1)  # Output 1 when True
            cnd.colorIfFalseR.set(0)  # Output 0 when False
            cnd.outColorR.connect(attr)  # connect the output result into attr


    def _init_global_scale_grp(self):
        global_scale_null = self._create_group('global_scale',
                                               parent=self.skin_grp)
        self.connect_single(global_scale_null,
                            RootLimbAttribute.GLOBAL_SCALE_GRP)

    def _pre_build(self):
        LOGGER.info(f'Rigging {self}...')

    def _post_build(self):
        for child in get_children_limbs(self.limb):
            if child.skin_joints:
                child.set_parent(self)

        LOGGER.info(f'{self} Rig Done.')
        print('')

    def _create_or_update_limb_anim_set(
            self, anim_type_attributes=(LimbAttribute.FK_ANIMS,)):
        ind = Indent(0)
        controller_sets = []
        for attr_name in anim_type_attributes:
            LOGGER.debug(f'{ind.nt(1)}- {attr_name}')
            try:
                controller_sets.append(self._create_anim_type_set(attr_name))
            except MissingLimbModelAttributeError as e:
                LOGGER.debug(str(e))

        all_anim_set = pm.sets(controller_sets,
                               n=RootLimbAttribute.ALL_ANIM_SET)
        self.connect_multi(all_anim_set, LimbAttribute.SYSTEM_NODES)
        self.limb.all_anim_set = all_anim_set

    def _add_last_root_anim_to_gpu_controller_set(self):
        from smks_core.src.pipe.kabaret.burrow.tasks.rig import (
            add_selected_to_gpu_controller_set)
        selection = pm.ls(sl=True)
        pm.select(self.root.last_root_controller, r=True)
        try:
            add_selected_to_gpu_controller_set()
        except Exception as e:
            LOGGER.error(f'Unable to add last root anim to gpu controller set '
                         f'because: {str(e)}.')
        pm.select(selection, r=True)
    # endregion

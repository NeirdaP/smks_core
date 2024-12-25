import pymel.core as pm

from smks_core.logging import LOGGER, Indent
from smks_core.maya.nodes.attributes.set.pymel import hide_item
from smks_core.maya.rigging.actor_config import ActorizeModes

from smks_core.maya.rigging.attributes import add_scale_attributes
from smks_core.maya.rigging.connections import (
    get_xform_incoming_connection_nodes)
from smks_core.pymonk.exceptions import PymonkException

from smks_core.pymonk.maya.builders.rig_builders.rig_builder import RigBuilder
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.maya.nodes.tools import add_model_attribute
from smks_core.pymonk.maya.limb_hierarchy_tools import get_children_limbs
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb


class RootRigBuilder(RigBuilder):

    def __init__(self, limb: MayaRootLimb):
        super().__init__(limb)
        self.allowed_elements.update({LimbAttribute.GLOBAL_GROUPS,
                                      LimbAttribute.ANIM_SETS})
        self.naming.core_name = ''


    @property
    def system_grp(self):
        return self.root.system_grp

    @property
    def global_scale_null(self):
        return self.root.global_scale_null

    @property
    def position_anim(self):
        return self.limb.fk_anims[0]

    @property
    def position_anim_name(self):
        return f'{self.position_anim}'

    def _create_anims(self):
        """
        Create anim controllers for every guide_joint the limbs has
        """
        parent = self._get_first_anim_parent()
        for i, guide_jnt in enumerate(self.limb.guide_joints):
            matrix = pm.xform(guide_jnt, q=True, ws=True, matrix=True)
            null = self._create_null(self.controller_names[i], parent=parent,
                                     matrix=matrix)
            controller = self._create_anim(self.controller_names[i],
                                           parent=null, matrix=matrix)
            self._duplicate_guide_jnt_shape(guide_jnt, controller)
            parent = controller

    def _connect_global_msh_grp_visibility(self):
        geometry_visibility_attr = add_model_attribute(
                self.position_anim_name, LimbAttribute.GEOMETRY_VISIBILITY)
        geometry_visibility_attr.connect(self.msh_grp.v)

    def _create_global_scale_null(self):
        global_scale_null = self._create_group('global_scale',
                                               parent=self.system_grp)
        self.connect_single(global_scale_null, LimbAttribute.GLOBAL_SCALE_NULL)
        pm.scaleConstraint(self.limb.anims[0], self.global_scale_null)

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
        LOGGER.debug(f'{ind.nt()}Creating root controllers selection set...')
        controller_sets = []
        for attr_name in anim_type_attributes:
            LOGGER.debug(f'{ind.nt(1)}- {attr_name}')
            try:
                controller_sets.append(self._create_anim_type_set(attr_name))
            except MissingLimbModelAttributeError as e:
                LOGGER.debug(str(e))

        all_anim_set = pm.sets(controller_sets,
                               n=LimbAttribute.ALL_ANIM_SET)
        self.connect_multi(all_anim_set, LimbAttribute.SYSTEM_NODES)
        self.limb.all_anim_set = all_anim_set

    def _add_last_root_anim_to_gpu_controller_set(self):
        selection = pm.ls(sl=True)
        pm.select(self.root.last_root_controller, r=True)
        try:
            from smks_core.pipe.kabaret.burrow.tasks.rig import (
                add_selected_to_gpu_controller_set)
            add_selected_to_gpu_controller_set()
        except Exception as e:
            LOGGER.error(f'Unable to add last root anim to gpu controller set '
                         f'because: {str(e)}.')
        pm.select(selection, r=True)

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

    def _init_root_system_grp(self) -> bool:
        """
        Returns:
            True if the group did not exist and needed to be created, or False.
        """
        root_system_grp = self.root.system_grp
        LOGGER.info(f'root_system_grp: {root_system_grp}')
        if root_system_grp:
            LOGGER.info(f'root_system_grp already exists.')
            return False
        LOGGER.info(f'root_system_grp does not exist, creating it...')

        rig_root_grp = self.root.rig_root_grp
        LOGGER.info(f'rig_root_grp: {rig_root_grp}')
        if not rig_root_grp:
            raise PymonkException(f'Expected a rig_root_grp, got: '
                                  f'{rig_root_grp}.')

        system_grp = self._create_global_group('system', parent=rig_root_grp)
        self.connect_single(system_grp, LimbAttribute.SYSTEM_GRP)
        hide_item(self.root.system_grp)
        return True

    def _init_global_rig_groups(self):
        self._init_global_anim_grp()
        self._init_root_system_grp()
        self._init_global_skin_grp()

    def build(self):
        self._pre_build()
        self._init_global_rig_groups()
        # self._create_skin_joints()
        self._create_anims()
        self._connect_global_msh_grp_visibility()
        add_scale_attributes(self.limb.anims[0])
        self._create_global_scale_null()

        self.root.set_animation_mode()

        self._create_or_update_limb_anim_set()
        try:
            self._add_last_root_anim_to_gpu_controller_set()
        except Exception as e:
            LOGGER.warning(str(e))
        self._post_build()

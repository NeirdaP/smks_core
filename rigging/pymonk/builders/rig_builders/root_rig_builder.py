import pymel.core as pm

from smks_core.logging import LOGGER, Indent
from smks_core.pipe.kabaret_tools.burrow_tools import \
    add_selected_to_gpu_controller_set

from smks_core.rigging.attributes import add_scale_attributes
from smks_core.rigging.pymonk.builders.rig_builders.base_rig_builder import \
    BaseRigBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import MissingPymelLimbAttributeError


class RootRigBuilder(BaseRigBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(RootRigBuilder, self).__init__(pymel_limb, limb_settings)
        self.name_args['core_name'] = ''
        self.naming_args['core_name'] = ''

    # def _create_skin_joints(self):
    #     """
    #     Create skin joints for every guide_joint the limbs has
    #     :return:
    #     :rtype:
    #     """
    #     if self.parent_pymel_limb is None:
    #         parent = None
    #     elif not self.parent_skin_joints:
    #         # self.init_skin_grp()
    #         parent = self.global_skin_grp
    #     else:
    #         parent = self.parent_skin_joints[-1]
    #     for i, guide_jnt in enumerate(self.guide_joints):
    #         parent = self._create_joint(self.controller_names[i], parent=parent,
    #                                     matrix=pm.xform(guide_jnt, q=True,
    #                                                    ws=True, matrix=True))
    #         parent.radius.set(guide_jnt.radius.get())

    def _create_anims(self):
        """
        Create anim controllers for every guide_joint the limbs has

        """
        parent = self._get_first_anim_parent()
        for i, guide_jnt in enumerate(self.guide_joints):
            kwargs = {'matrix': pm.xform(guide_jnt, q=True, ws=True,
                                         matrix=True)}
            null = self._create_null(self.controller_names[i], parent=parent,
                                     **kwargs)
            # kwargs.update(self.naming_args)
            controller = self._create_anim(self.controller_names[i],
                                           parent=null, **kwargs)
            self._duplicate_guide_jnt_shape(guide_jnt, controller)

            # pm.parentConstraint(controller, self.skin_joints[i])
            parent = controller

    def _create_global_scale_null(self):
        self.global_scale_null = self._create_group(
            'global_scale', parent=self.global_system_grp)
        pm.scaleConstraint(self.controllers[0], self.global_scale_null)

    def _pre_build(self):
        LOGGER.info(f'Rigging {self.pymel_limb}...')

    def _post_build(self):
        for child in self.pymel_limb.get_children():
            if child.get_skin_joints():
                self._reparent_child(child)

        LOGGER.info('{} Rig Done.'.format(self.pymel_limb))
        print('')

    def _create_or_update_limb_anim_set(self, anim_type_attributes=(AttributesEnum.FK_ANIMS,)):
        ind = Indent(0)
        LOGGER.debug(f'{ind.nt()}Creating root controllers selection set...')
        controller_sets = []
        for attr_name in anim_type_attributes:
            LOGGER.debug(f'{ind.nt(1)}- {attr_name}')
            try:
                controller_sets.append(self._create_anim_type_set(attr_name))
            except MissingPymelLimbAttributeError as e:
                LOGGER.debug(str(e))

        all_anim_set = pm.sets(controller_sets, n=AttributesEnum.ALL_ANIM_SET)
        self.pymel_limb.connect_multi_element(all_anim_set,
                                              AttributesEnum.SYSTEM_NODES)
        self.all_anim_set = all_anim_set

    def _add_fly_to_gpu_controller_set(self):
        selection = pm.ls(sl=True)
        pm.select(self.fly_controller, r=True)
        add_selected_to_gpu_controller_set()
        pm.select(selection, r=True)

    def actorize_msh_grp(self):
        lock = pm.lockNode(self.global_msh_grp, q=True, lock=True)
        if lock:
            pm.lockNode(self.global_msh_grp, lock=False)
        pm.parent(self.global_msh_grp, self.fly_controller)
        if lock:
            pm.lockNode(self.global_msh_grp, lock=lock)

    def unactorize_msh_grp(self):
        lock = pm.lockNode(self.global_msh_grp, q=True, lock=True)
        if lock:
            pm.lockNode(self.global_msh_grp, lock=False)
        pm.parent(self.global_msh_grp, self.global_rig_root_grp)
        if lock:
            pm.lockNode(self.global_msh_grp, lock=lock)

    def build(self):
        self._pre_build()
        self._init_global_groups()
        # self._create_skin_joints()
        self._create_anims()
        add_scale_attributes(self.controllers[0])
        self._create_global_scale_null()
        self._set_anim_display_mode()
        self._create_or_update_limb_anim_set()
        try:
            self._add_fly_to_gpu_controller_set()
        except Exception as e:
            LOGGER.warning(str(e))
        self._post_build()

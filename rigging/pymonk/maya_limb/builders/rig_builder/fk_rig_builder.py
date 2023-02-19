import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging import constraint_switch
from smks_core.rigging import create
from smks_core.rigging import rig_tools
from smks_core.rigging import update_item_shape
from smks_core.rigging.display import set_auto_color

from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MissingGuidesError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingRigError
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum

from .root_rig_builder import RootRigBuilder


class FkRigBuilder(RootRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(FkRigBuilder, self).__init__(pymel_limb, limb_settings)

    def _create_joints(self, guides_list=None, suffix='skin', suffix_orig='jnt',
                       attr=AttributesEnum.SKIN_JOINTS, reorient=True,
                       match_orient=True):

        if not pm.hasAttr(self.pymel_limb, attr):
            pm.addAttr(self.pymel_limb, ln=attr, multi=True)
        # create and place the joints on the guides positions and parent them
        # depending on the guide order
        prev_jnt = None
        if guides_list is None:
            if self.pymel_limb.get_guide_joints():
                guides_list = self.pymel_limb.get_guide_joints()
            else:
                guides_list = self.pymel_limb.get_guides()
                guides_list.pop()
        if self.parent_skin_joints:
            prev_jnt = self.parent_skin_joints[-1]
        # list_length = len()
        for i, guide in enumerate(guides_list):
            # guide = guides_list[i]
            LOGGER.info('guide name : {}'.format(guide))
            # jnt_name = guide.replace('_{}'.format(suffix_orig),
            #                          '_{}'.format(suffix))
            jnt_name = self.naming_convention.get_name(self.limb_name,
                                                       'base_joint',
                                                       side=self.side_name,
                                                       extra_part=str(i))
            LOGGER.info('jnt name : {}'.format(jnt_name))
            pm.select(clear=True)
            jnt = pm.joint(n=jnt_name)
            pm.matchTransform(jnt_name, guide, pos=True, rot=match_orient)
            self.pymel_limb.connect_element(jnt, attr)

            if prev_jnt is not None:
                pm.parent(jnt, prev_jnt)

            prev_jnt = jnt

        if reorient:
            # reorient the joints
            first_jnt = self.pymel_limb.get_connected_elements(attr)[0]
            pm.makeIdentity(first_jnt, apply=True, rotate=True)
            # pm.joint(first_jnt, edit=True, oj='xzy', sao='zup', ch=True,
            #          zso=True)
            pm.joint(first_jnt, edit=True, ch=True, zso=True)
            length = len(self.pymel_limb.get_connected_elements(attr)) - 1
            if length > 0:
                last_jnt_attr = '{}.jo'.format(
                    self.pymel_limb.get_connected_elements(attr)[length])
                pm.setAttr(last_jnt_attr, 0, 0, 0, type="double3")

        if self.side_name == 'left':
            if self.limb_type == PymonkEnum.SOLE:
                self._mirror_joints_with_scale(suffix=suffix, attr=attr)
            else:
                self._mirror_joints(suffix=suffix, attr=attr)

    def _get_leaders_for_constraint_switch(self, pymel_limb, is_mirror=False):
        if pymel_limb.label == PymonkEnum.ROOT:
            leaders_list=[]
            leaders_list.append('World')
            for ctrl in pymel_limb.get_controllers():
                leaders_list.append(ctrl)
            return leaders_list
        else:
            leaders_list = self._get_leaders_for_constraint_switch(
                pymel_limb.get_parent(), is_mirror)
            if is_mirror and pymel_limb.get_side_name() == 'left':
                leaders_list.append(pymel_limb.get_controllers_mirror()[-1])
            else:
                leaders_list.append(pymel_limb.get_controllers()[-1])
            return leaders_list

    def _create_controllers(self, is_mirror=False, ik_fk=False, joints=None):
        # create the controllers on the joints positions, parent them the
        # same way and constraint the joints to them
        prev_ctrl = None
        try:
            prev_ctrl = self.parent_controllers[-1]
        except (pm.MayaAttributeError, IndexError) as e:
            LOGGER.warning('Ignoring {}'.format(e))

        attr_ctrl = AttributesEnum.CONTROLLERS
        attr_sys_nodes = AttributesEnum.SYSTEM_NODES
        if joints is None:
            joints = self.pymel_limb.get_skin_joints()
        parent_jnt = self.parent_skin_joints[-1]

        if ik_fk and not is_mirror:
            attr_ctrl = AttributesEnum.CONTROLLERS_FK
            pm.addAttr(self.pymel_limb, ln=attr_ctrl,
                       multi=True)
            fk_attr = AttributesEnum.FK
        if is_mirror:
            attr_ctrl = AttributesEnum.CONTROLLERS_MIRROR
            if ik_fk:
                attr_ctrl = AttributesEnum.CONTROLLERS_MIRROR_FK
                fk_attr = AttributesEnum.FK_MIRROR
            else:
                joints = self.pymel_limb.get_skin_joints_mirror()
            attr_sys_nodes = AttributesEnum.SYSTEM_NODES
            pm.addAttr(self.pymel_limb, ln=attr_ctrl,
                       multi=True)
            try:
                prev_ctrl = self.parent_controllers_mirror[-1]
            except (pm.MayaAttributeError, IndexError) as e:
                LOGGER.warning('Ignoring: {}'.format(e))
            try:
                parent_jnt = self.parent_skin_joints_mirror[-1]
            except pm.MayaAttributeError as e:
                LOGGER.warning('Ignoring {}'.format(e))
        if pm.getAttr(self.parent_pymel_limb.ik_fk) == 1:
            del joints[0]
        # i = 0
        # create a ctrl with their null for each joint of the pymel_limb
        for i, joint in enumerate(joints):
            # if ik_fk:
            #     ctrl_name = joint.replace('_jnt', '')
            # else:
            #     ctrl_name = joint.replace('_skin', '')
            ctrl = create.controller(
                core_name=self.limb_name,
                matrix=pm.xform(joint, q=True, ws=True, matrix=True),
                side=self.side_name,
                extra_part=str(i),
                naming_convention=self.naming_convention,
                shape_preset=PymonkEnum.DEFAULT_FK_CONTROLLER,
                line_width=PymonkEnum.CONTROLLER_WIDTH
            )
            # pm.xform(ctrl, ws=True,
            #          matrix=)
            null = rig_tools.add_null(ctrl)

            # connect them in the limb at the right place
            self.pymel_limb.connect_element(ctrl, attr_ctrl)
            self.pymel_limb.connect_element(null, attr_sys_nodes)

            # if not the first ctrl parent them to the previous one
            if prev_ctrl is None:
                pm.parent(null, 'anim_grp')
                pm.parentConstraint(parent_jnt, null, mo=True)
            else:
                pm.parent(null, prev_ctrl)
                if i == 0 and self.parent_pymel_limb.ik_fk.get() == 1:
                    pm.parentConstraint(parent_jnt, null, mo=True)

            if i == 0:
                if ik_fk or pm.getAttr(self.pymel_limb.orient_switch) == 1:
                    leaders_list = self._get_leaders_for_constraint_switch(
                        self.pymel_limb.get_parent(), is_mirror)
                    constraint_switch.constraint_switch(['orient'],
                                                        leaders_list, [null],
                                                        ctrl,
                                                        len(leaders_list)-1)
                    if ik_fk:
                        pm.connectAttr('{}.{}'.format(self.pymel_limb, fk_attr),
                                       '{}.visibility'.format(null))
            if i < len(self.pymel_limb.get_guide_joints()):
                guide_jnt = self.pymel_limb.get_guide_joints()[i]
                update_item_shape.update_items_shape([ctrl], guide_jnt,
                                                     line_width=2)

            # then constrain the related joint to it
            prev_ctrl = ctrl
            pm.parentConstraint(ctrl, joint, mo=True)
            i = i + 1
            if is_mirror:
                set_auto_color([ctrl])

    def _create_rig(self):
        """
        create the whole rig of this limb
        :return:
        :rtype:
        """
        super(FkRigBuilder, self)._create_rig()
        if self.limb_type not in (PymonkEnum.ROOT, PymonkEnum.SOLE):
            self._create_joints()
            if self.limb_type != PymonkEnum.TOES:
                self._create_controllers()

    def create(self):
        if not self.pymel_limb.get_guides():
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise MissingGuidesError(
                'No guides exist for this limb, please create them first.')
        # Check if some skin_joints connected to pymel_limb already exist
        if self.pymel_limb.get_skin_joints():
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise ExistingRigError(
                'Some joints already exist for Limb {}'.format(self.limb_name))

        self._create_rig()
        for child in self.pymel_limb.get_children():
            if child.get_skin_joints():
                self._reparent_child(child)
        return

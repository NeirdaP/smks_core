import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging import constraint_switch
from smks_core.rigging import create
from smks_core.rigging import rig_tools
from smks_core.rigging import update_item_shape
from smks_core.rigging.display import set_auto_color

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MissingGuidesError, ExistingRigError
from smks_core.rigging.pymonk.maya_limb.builders.base_builder import BaseBuilder


class BaseRigBuilder(BaseBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(BaseRigBuilder, self).__init__(pymel_limb, limb_settings)

    @property
    def skin_joints(self):
        return self.pymel_limb.get_skin_joints()

    @property
    def base_skin_joint(self):
        return self.skin_joints[0]

    def _create_joints(self, guides_list=None,
                       attr=AttributesEnum.SKIN_JOINTS, reorient=True,
                       match_orient=True, suffix='_skin'):
        # create and place the joints on the guides positions and parent them
        # depending on the guides order

        if not pm.hasAttr(self.pymel_limb, attr):
            pm.addAttr(self.pymel_limb, ln=attr, multi=True)

        prev_jnt = None

        # by default the guides_list are the guide joints (if they don't exist
        # some code parts won't work anymore
        if guides_list is None:
            if self.pymel_limb.get_guide_joints():
                guides_list = self.pymel_limb.get_guide_joints()
            else:
                guides_list = self.pymel_limb.get_guides()
                guides_list.pop()
        if self.parent_skin_joints:
            prev_jnt = self.parent_skin_joints[-1]

        # creates the joints with the right name
        for i, guide in enumerate(guides_list):
            LOGGER.info('guide name : {}'.format(guide))
            jnt_name = self.naming_convention.get_name(self.limb_name,
                                                       'base_joint',
                                                       side=self.side_name,
                                                       extra_part=str(i))
            jnt_name = jnt_name.replace('_jnt', suffix)
            pm.select(clear=True)
            jnt = pm.joint(n=jnt_name)
            pm.matchTransform(jnt_name, guide, pos=True, rot=match_orient)
            self.pymel_limb.connect_multi_element(jnt, attr)

            # parent the new jnt at the right place
            if prev_jnt is not None:
                pm.parent(jnt, prev_jnt)

            prev_jnt = jnt

        if reorient:
            # reorient the joints
            first_jnt = self.pymel_limb.get_connected_elements(attr)[0]
            pm.makeIdentity(first_jnt, apply=True, rotate=True)
            pm.joint(first_jnt, edit=True, ch=True, zso=True)
            length = len(self.pymel_limb.get_connected_elements(attr)) - 1
            if length > 0:
                last_jnt_attr = '{}.jo'.format(
                    self.pymel_limb.get_connected_elements(attr)[length])
                pm.setAttr(last_jnt_attr, 0, 0, 0, type="double3")

    def _reparent_child(self, child_limb):
        LOGGER.info('reparent_child')
        LOGGER.info('child_limb : {}'.format(child_limb))
        child_mirror = False
        last_joint_mirror = self.pymel_limb.get_skin_joints()[-1]
        last_ctrl_mirror = self.pymel_limb.get_controllers()[-1]
        if pm.hasAttr(child_limb, AttributesEnum.SKIN_JOINTS_MIRROR):
            child_mirror = True
            if pm.hasAttr(self.pymel_limb, AttributesEnum.SKIN_JOINTS_MIRROR):
                last_joint_mirror = self.pymel_limb.get_skin_joints_mirror()[-1]
                last_ctrl_mirror = self.pymel_limb.get_controllers_mirror()[-1]
        # reparent joints
        pm.parent(child_limb.get_skin_joints()[0],
                  self.pymel_limb.get_skin_joints()[-1])

        if child_mirror:
            pm.parent(child_limb.get_skin_joints_mirror()[0],
                      last_joint_mirror)

        if child_limb.get_controllers():
            child_ctrl_null = pm.listRelatives(
                child_limb.get_controllers()[0], p=True)[0]
            if pm.getAttr(self.parent_pymel_limb.ik_fk) == 1:
                pm.parentConstraint(self.pymel_limb.get_skin_joints()[-1],
                                    child_ctrl_null,
                                    mo=True)
                if child_mirror:
                    child_ctrl_null_mirror = pm.listRelatives(
                        child_limb.get_controllers_mirror()[0], p=True)[0]
                    pm.parentConstraint(last_joint_mirror,
                                        child_ctrl_null_mirror,
                                        mo=True)
            else:
                if pm.getAttr(self.pymel_limb.ik_fk) == 0:
                    pm.parent(child_ctrl_null,
                              self.pymel_limb.get_controllers()[-1])
                    if child_mirror:
                        child_ctrl_null_mirror = pm.listRelatives(
                            child_limb.get_controllers_mirror()[0], p=True)[0]
                        pm.parent(child_ctrl_null_mirror, last_ctrl_mirror)

    def _create_controllers(self, ik_fk=False, joints=None,
                            core_name=None):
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

        try:
            parent_jnt = self.parent_skin_joints[-1]
        except IndexError:
            parent_jnt = self.root.skin_grp

        if core_name is None:
            core_name = self.limb_name

        if ik_fk:
            attr_ctrl = AttributesEnum.CONTROLLERS_FK
            pm.addAttr(self.pymel_limb, ln=attr_ctrl,
                       multi=True)
            fk_attr = AttributesEnum.FK
        if pm.getAttr(self.parent_pymel_limb.ik_fk) == 1:
            del joints[0]

        # create a ctrl with their null for each joint of the pymel_limb
        for i, joint in enumerate(joints):
            ctrl = create.controller(
                core_name=core_name,
                matrix=pm.xform(joint, q=True, ws=True, matrix=True),
                side=self.side_name,
                extra_part=str(i+1),
                naming_convention=self.naming_convention,
                shape_preset=PymonkEnum.DEFAULT_FK_CONTROLLER,
                line_width=PymonkEnum.CONTROLLER_WIDTH
            )
            null = rig_tools.add_null(ctrl)

            # connect them in the limb at the right place
            self.pymel_limb.connect_multi_element(ctrl, attr_ctrl)
            self.pymel_limb.connect_multi_element(null, attr_sys_nodes)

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
                        self.pymel_limb.get_parent())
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

    def _get_leaders_for_constraint_switch(self, pymel_limb):
        # returns all the elements we need for a constraint switch :
        # all the parent ctrls + World
        # for that we're using a recursive function
        # returns a string list
        if pymel_limb.label == PymonkEnum.ROOT:
            leaders_list = ['World']
            for ctrl in pymel_limb.get_controllers():
                leaders_list.append(ctrl)
            return leaders_list
        else:
            leaders_list = self._get_leaders_for_constraint_switch(
                pymel_limb.get_parent())
            leaders_list.append(pymel_limb.get_controllers()[-1])
            return leaders_list

    def _pre_create(self):
        LOGGER.info('Rigging {}...'.format(self.pymel_limb))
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

    def _post_create(self):
        for child in self.pymel_limb.get_children():
            if child.get_skin_joints():
                self._reparent_child(child)

        controller = self.pymel_limb.get_controllers()
        if controller:
            set_auto_color(controller)
        LOGGER.info('{} Rig Done.'.format(self.pymel_limb))
        print('')

    def create(self):
        self._pre_create()
        self._post_create()







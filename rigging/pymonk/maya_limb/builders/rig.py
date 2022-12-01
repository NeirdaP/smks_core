from .base_builder import BaseBuilder
from smks_core.utils.maya import display
from smks_core.rigging import create
from smks_core.rigging import rig_tools
# import maya.cmds as cmds
import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.rigging import ACTOR_DIRECTION
from smks_core.rigging import actor
from smks_core.rigging import constraint_switch
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import *


class RigBuilder(BaseBuilder):
    def __init__(self, pymel_limb):
        super(RigBuilder, self).__init__(pymel_limb)

    @property
    def parent_skin_joints(self):
        return self.parent_pymel_limb.get_skin_joints()

    @property
    def parent_skin_joints_mirror(self):
        return self.parent_pymel_limb.get_skin_joints_mirror()

    @property
    def parent_controllers(self):
        return self.parent_pymel_limb.get_controllers()

    @property
    def parent_controllers_mirror(self):
        return self.parent_pymel_limb.get_controllers_mirror()

    def _create_joints(self):
        # create and place the joints on the guides positions and parent them
        # depending on the guide order
        prev_jnt = None
        if self.parent_skin_joints:
            prev_jnt = self.parent_skin_joints[-1]
        list_length = len(self.pymel_limb.get_guides())
        for i in range(0, list_length-1):
            guide = self.pymel_limb.get_guides()[i]
            jnt_name = guide.replace('_guide', '_skin')
            pm.select(clear=True)
            jnt = pm.joint(n=jnt_name)
            pm.matchTransform(jnt_name, guide)
            self.pymel_limb.connect_element(jnt, AttributesEnum.SKIN_JOINTS)

            if prev_jnt is not None:
                pm.parent(jnt, prev_jnt)

            prev_jnt = jnt

        # reorient the joints
        first_jnt = self.pymel_limb.get_skin_joints()[0]
        pm.joint(first_jnt, edit=True, oj='xzy', sao='zup', ch=True,
                 zso=True)
        length = len(self.pymel_limb.get_skin_joints()) - 1
        last_jnt_attr = '{}.jo'.format(
            self.pymel_limb.get_skin_joints()[length])
        pm.setAttr(last_jnt_attr, 0, 0, 0, type="double3")

        if self.side_name == 'left':
            self._mirror_joints()

    def _create_root_elements(self):
        # actor.actorize()
        # """Create a position and traj anim controllers from selected items."""
        DEFAULT_SHAPE = 'Square'
        DEFAULT_COLOR = 'yellow'
        size = -1
        add_fly = False
        add_setup_root_grp = True
        add_anim_grp = True
        add_skin_grp = True
        naming_convention = DEFAULT_NAMING_CONVENTION
        anims = []
        setup_root_grp = None
        if add_setup_root_grp:
            setup_root_grp = actor.get_grp(
                'setup_root', naming_convention=naming_convention)
            self.pymel_limb.connect_element(setup_root_grp,
                                            AttributesEnum.SYSTEM_NODES)
            system_grp = actor.get_grp(
                'system', naming_convention=naming_convention)
            self.pymel_limb.connect_element(system_grp,
                                            AttributesEnum.SYSTEM_NODES)
            pm.hide(system_grp)
            pm.parent(system_grp, setup_root_grp)

        # Define anim_grp ---------------------------------------------------------
        anim_grp = None
        if add_anim_grp:
            anim_grp = actor.get_grp('anim', naming_convention=naming_convention)
            self.pymel_limb.connect_element(anim_grp,
                                            AttributesEnum.SYSTEM_NODES)
            if setup_root_grp:
                pm.parent(anim_grp, setup_root_grp)

        # Define skin_grp ---------------------------------------------------------
        if add_skin_grp:
            skin_grp = actor.get_grp('skin',
                                     naming_convention=naming_convention)
            self.pymel_limb.connect_element(skin_grp,
                                            AttributesEnum.SKIN_JOINTS)
            if setup_root_grp:
                pm.parent(skin_grp, setup_root_grp)
        # -------------------------------------------------------------------------

        CONTROLLERS_DICT = {
            naming_convention.get_first_controller_name(): {
                'color': 'green'},
            naming_convention.get_second_controller_name(): {
                'shape': 'Arrow4'},
            naming_convention.get_third_controller_name(): {'shape': 'Fly'},
        }
        settings = [
            naming_convention.get_first_controller_name(),
            naming_convention.get_second_controller_name()
        ]
        if add_fly:
            settings.append(naming_convention.get_third_controller_name())

        for core_name in settings:
            ctrl_dict = CONTROLLERS_DICT.get(core_name)
            shape_preset = ctrl_dict.get('shape', DEFAULT_SHAPE)

            anim = create.controller(
                core_name=core_name,
                naming_convention=naming_convention,
                side='center',
                scale=(size, ) * 3,
                shape_direction=tuple(ACTOR_DIRECTION),
                shape_preset=shape_preset
            )
            self.pymel_limb.connect_element(anim,
                                            AttributesEnum.CONTROLLERS)
            # Set controller color
            color = ctrl_dict.get('color', DEFAULT_COLOR)
            display.set_color(anim, color)

            anim = pm.PyNode(anim)
            if anims:
                pm.parent(anim, anims[-1])
                null = rig_tools.add_null(
                    anim, naming_convention=naming_convention)
                self.pymel_limb.connect_element(null,
                                                AttributesEnum.SYSTEM_NODES)
            else:
                if anim_grp:
                    pm.parent(anim, anim_grp)
                else:
                    if setup_root_grp:
                        pm.parent(anim, setup_root_grp)
            anims.append(anim)

    def _mirror_joints(self):
        pm.addAttr(self.pymel_limb, ln=AttributesEnum.SKIN_JOINTS_MIRROR,
                   multi=True)

        # create right joints
        l_joints = self.pymel_limb.get_skin_joints()
        r_first_joint = pm.duplicate(l_joints[0])
        r_joints = []
        r_joints.extend(pm.listRelatives(r_first_joint[0], ad=True))
        r_joints.extend(r_first_joint)
        r_joints.reverse()
        pm.parent(r_joints[0], w=True)
        tmp_grp = pm.group(em=True)
        pm.parent(r_joints[0], tmp_grp)
        pm.setAttr('{}.scaleX'.format(tmp_grp), -1)

        if self.parent_skin_joints_mirror:
            pm.parent(r_joints[0], self.parent_skin_joints_mirror[-1])
        else:
            pm.parent(r_joints[0], self.parent_skin_joints[-1])
        pm.delete(tmp_grp)

        pm.rename(r_joints[0], r_joints[0].replace('_skin1', '_skin'))
        # connect every new joint to the pymel_limb
        for r_joint_name in r_joints:
            r_joint = pm.PyNode(r_joint_name)
            self.pymel_limb.connect_element(r_joint,
                                            AttributesEnum.SKIN_JOINTS_MIRROR)
            pm.rename(r_joint_name, r_joint_name.replace('l_', 'r_'))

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

    def _create_ik_controllers(self, ik_chain, ik_handle, pv_loc, switch_ctrl,
                               is_mirror=False):
        if is_mirror:
            ctrl_attr = AttributesEnum.CONTROLLERS_MIRROR_IK
        else:
            ctrl_attr = AttributesEnum.CONTROLLERS_IK

        pm.addAttr(self.pymel_limb, ln=ctrl_attr, multi=True)

        pv_ctrl_name = ik_chain[-1].replace('_jnt', '_elbow')
        pv_ctrl = create.controller(core_name=pv_ctrl_name,
                                    shape_preset='Sphere')
        pm.xform(pv_ctrl, ws=True,
                 matrix=pm.xform(pv_loc, q=True, ws=True,
                                 matrix=True))
        pv_null = rig_tools.add_null(pv_ctrl)
        pm.poleVectorConstraint(pv_ctrl, ik_handle)
        self.pymel_limb.connect_element(pv_ctrl,
                                        ctrl_attr)
        self.pymel_limb.connect_element(pv_null,
                                        AttributesEnum.SYSTEM_NODES)

        ctrl_name = ik_chain[-1].replace('_jnt', '')
        ctrl = create.controller(core_name=ctrl_name, shape_preset='Square')
        pm.xform(ctrl, ws=True,
                 matrix=pm.xform(ik_chain[-1], q=True, ws=True,
                                 matrix=True))
        pm.parent(ik_handle, ctrl)
        pm.orientConstraint(ctrl, ik_chain[-1])
        null = rig_tools.add_null(ctrl)
        self.pymel_limb.connect_element(ctrl,
                                        ctrl_attr)
        self.pymel_limb.connect_element(null,
                                        AttributesEnum.SYSTEM_NODES)

        pm.parent(null, 'anim_grp')
        pm.parent(pv_null, 'anim_grp')
        pm.connectAttr('{}.ik'.format(switch_ctrl),
                       '{}.visibility'.format(null))
        pm.connectAttr('{}.ik'.format(switch_ctrl),
                       '{}.visibility'.format(pv_null))

        leaders_list = self._get_leaders_for_constraint_switch(
            self.pymel_limb.get_parent(), is_mirror)
        constraint_switch.constraint_switch(['parent'], leaders_list, [null],
                                            ctrl, 2)

    def _create_ik_fk(self, is_mirror=False):
        # create IK and FK joints
        if is_mirror:
            skin_joints = self.pymel_limb.get_skin_joints_mirror()
            side = 'r_'
            ik_jnt_attr = AttributesEnum.IK_JOINTS_MIRROR
            fk_pv_attr = AttributesEnum.FK_PV_MIRROR
        else:
            skin_joints = self.pymel_limb.get_skin_joints()
            side = 'l_'
            ik_jnt_attr = AttributesEnum.IK_JOINTS
            fk_pv_attr = AttributesEnum.FK_PV

        pm.addAttr(self.pymel_limb, ln=ik_jnt_attr, multi=True)
        pm.addAttr(self.pymel_limb, ln=fk_pv_attr, multi=True)

        grp_name = '{}{}_system_grp'.format(side, self.pymel_limb.label)
        pm.group(em=True, n=grp_name,
                 parent=self.pymel_limb.root.get_system_nodes()[1])

        # setting the ik_fk_switch ctrl with its attributes
        switch_ctrl_name = '{}{}_ikfk_switch'.format(side,
                                                     self.pymel_limb.label)
        switch_ctrl = create.controller(core_name=switch_ctrl_name,
                                        shape_preset='Square')

        pm.xform(switch_ctrl, ws=True, matrix=pm.xform(skin_joints[0], q=True,
                                                       ws=True, matrix=True))
        switch_null = rig_tools.add_null(switch_ctrl)
        for attr in pm.listAttr(switch_ctrl, k=True):
            pm.setAttr('{}.{}'.format(switch_ctrl, attr), cb=False, l=True)
        if is_mirror:
            pm.addAttr(self.pymel_limb, ln=AttributesEnum.CONTROLLERS_MIRROR,
                       multi=True)
            self.pymel_limb.connect_element(switch_ctrl,
                                            AttributesEnum.CONTROLLERS_MIRROR)
        else:
            self.pymel_limb.connect_element(switch_ctrl,
                                            AttributesEnum.CONTROLLERS)
        self.pymel_limb.connect_element(switch_null,
                                        AttributesEnum.SYSTEM_NODES)
        pm.addAttr(switch_ctrl, longName='ik', type='double', k=1, min=0, max=1)
        pm.addAttr(switch_ctrl, longName='fk', type='double', k=1, min=0, max=1)
        mult_div = pm.createNode('multiplyDivide')
        pm.connectAttr('{}.ik'.format(switch_ctrl),
                       '{}.input1X'.format(mult_div))
        mult_div.input2X.set(-1)
        add_node = pm.createNode('addDoubleLinear')
        pm.setAttr('{}.input1'.format(add_node), 1)
        pm.connectAttr('{}.outputX'.format(mult_div),
                       '{}.input2'.format(add_node))
        pm.connectAttr('{}.output'.format(add_node),
                       '{}.fk'.format(switch_ctrl))
        pm.parent(switch_null,
                  self.pymel_limb.get_parent().get_controllers()[-1])
        if is_mirror and self.parent_pymel_limb.get_side_name() == 'left':
            pm.parent(switch_null,
                      self.pymel_limb.get_parent().get_controllers_mirror()[-1])
        else:
            pm.parent(switch_null,
                      self.pymel_limb.get_parent().get_controllers()[-1])

        # create the FK chain
        fk_name = skin_joints[0].replace('_skin', '_fk_jnt')
        first_fk_joint = pm.duplicate(skin_joints[0], n=fk_name)
        pm.hide(first_fk_joint)
        fk_joints = pm.listRelatives(first_fk_joint[0], ad=True)
        fk_joints.extend(first_fk_joint)
        fk_joints.reverse()

        for fk_joint_name in fk_joints:
            pm.rename(fk_joint_name, fk_joint_name.replace('_skin', '_fk_jnt'))
            fk_joint = pm.PyNode(fk_joint_name)
            self.pymel_limb.connect_element(fk_joint,
                                            AttributesEnum.SYSTEM_NODES)
        self._create_controllers(is_mirror=is_mirror, ik_fk=True,
                                 joints=fk_joints, switch_ctrl=switch_ctrl)

        fk_loc = pm.spaceLocator(n='{}{}_loc'.format(side,
                                                     self.pymel_limb.label))
        fk_pv_loc = pm.spaceLocator(n='{}{}_pv_loc'.format(
            side, self.pymel_limb.label))
        pm.parent(fk_pv_loc, fk_loc)
        tx_1 = pm.getAttr('{}.translateX'.format(fk_joints[1]))
        tx_2 = pm.getAttr('{}.translateX'.format(fk_joints[-1]))
        tx_sum = tx_1 + tx_2
        pc1_value = tx_1 / tx_sum
        pc2_value = tx_2 / tx_sum
        pc = pm.pointConstraint(fk_joints[0], fk_loc)
        pc1_attr = pm.listAttr(pc)[-1]
        pm.setAttr('{}.{}'.format(pc, pc1_attr), pc1_value)
        pm.pointConstraint(fk_joints[-1], fk_loc)
        pc2_attr = pm.listAttr(pc)[-1]
        pm.setAttr('{}.{}'.format(pc, pc2_attr), pc2_value)
        pm.aimConstraint(fk_joints[1], fk_loc)
        pm.setAttr('{}.translateX'.format(fk_pv_loc), tx_sum)
        self.pymel_limb.connect_element(fk_loc,
                                        AttributesEnum.SYSTEM_NODES)
        self.pymel_limb.connect_element(fk_pv_loc, fk_pv_attr)

        # create the IK chain
        ik_name = skin_joints[0].replace('_skin', '_ik_jnt')
        first_ik_joint = pm.duplicate(skin_joints[0], n=ik_name)
        pm.hide(first_ik_joint)
        ik_joints = pm.listRelatives(first_ik_joint[0], ad=True)
        ik_joints.extend(first_ik_joint)
        ik_joints.reverse()

        for ik_joint_name in ik_joints:
            ik_joint = pm.PyNode(ik_joint_name)
            self.pymel_limb.connect_element(ik_joint, ik_jnt_attr)
            pm.rename(ik_joint_name, ik_joint_name.replace('_skin', '_ik_jnt'))

        ik_handle = pm.ikHandle(sj=ik_joints[0], ee=ik_joints[-1],
                                n='{}{}_ikHandle'.format(
                                    side, self.pymel_limb.name()))
        pm.hide(ik_handle)

        self.pymel_limb.connect_element(ik_handle[0],
                                        AttributesEnum.SYSTEM_NODES)

        self._create_ik_controllers(ik_joints, ik_handle[0], fk_pv_loc,
                                    switch_ctrl, is_mirror=is_mirror)

        # constraint the skin chan to the new chains
        for i in range(0, len(skin_joints)):
            constr = pm.parentConstraint(fk_joints[i], skin_joints[i])
            last_attr = pm.listAttr(constr)[-1]
            pm.connectAttr('{}.fk'.format(switch_ctrl),
                           '{}.{}'.format(constr, last_attr))
            pm.parentConstraint(ik_joints[i], skin_joints[i])
            last_attr = pm.listAttr(constr)[-1]
            pm.connectAttr('{}.ik'.format(switch_ctrl),
                           '{}.{}'.format(constr, last_attr))

        pm.parent(fk_joints[0], switch_ctrl)
        pm.parent(ik_joints[0], switch_ctrl)
        pm.parent(fk_loc, grp_name)

    def _create_controllers(self, is_mirror=False, ik_fk=False, joints=None,
                            switch_ctrl=None):
        # create the controllers on the joints positions, parent them the
        # same way and constraint the joints to them
        prev_ctrl = self.parent_controllers[-1]
        attr_ctrl = AttributesEnum.CONTROLLERS
        attr_sys_nodes = AttributesEnum.SYSTEM_NODES
        if joints is None:
            joints = self.pymel_limb.get_skin_joints()
            if not ik_fk:
                del joints[-1]
        parent_jnt = self.parent_skin_joints[-1]

        if ik_fk and not is_mirror:
            attr_ctrl = AttributesEnum.CONTROLLERS_FK
            pm.addAttr(self.pymel_limb, ln=attr_ctrl,
                       multi=True)
        if is_mirror:
            attr_ctrl = AttributesEnum.CONTROLLERS_MIRROR
            if ik_fk:
                attr_ctrl = AttributesEnum.CONTROLLERS_MIRROR_FK
            else:
                joints = self.pymel_limb.get_skin_joints_mirror()
                del joints[-1]
            attr_sys_nodes = AttributesEnum.SYSTEM_NODES_MIRROR
            pm.addAttr(self.pymel_limb, ln=attr_ctrl,
                       multi=True)
            pm.addAttr(self.pymel_limb, ln=attr_sys_nodes,
                       multi=True)
            if self.parent_controllers_mirror:
                prev_ctrl = self.parent_controllers_mirror[-1]
            if self.parent_skin_joints_mirror:
                parent_jnt = self.parent_skin_joints_mirror[-1]
        if pm.getAttr(self.parent_pymel_limb.ik_fk) == 1:
            del joints[0]
        i = 0
        # create a ctrl with their null for each joint of the pymel_limb
        for joint in joints:
            if ik_fk:
                ctrl_name = joint.replace('_jnt', '_anim')
            else:
                ctrl_name = joint.replace('_skin', '_anim')
            ctrl = pm.circle(n=ctrl_name)[0]
            pm.xform(ctrl_name, ws=True,
                     matrix=pm.xform(joint, q=True, ws=True,
                                     matrix=True))
            null = rig_tools.add_null(ctrl)

            if i == 0:
                if ik_fk or pm.getAttr(self.pymel_limb.orient_switch) == 1:
                    leaders_list = self._get_leaders_for_constraint_switch(
                        self.pymel_limb.get_parent(), is_mirror)
                    constraint_switch.constraint_switch(['orient'],
                                                        leaders_list, [null],
                                                        ctrl,
                                                        len(leaders_list)-1)
                    if ik_fk:
                        pm.connectAttr('{}.fk'.format(switch_ctrl),
                                       '{}.visibility'.format(null))
            # connect them in the limb at the right place
            self.pymel_limb.connect_element(ctrl, attr_ctrl)
            self.pymel_limb.connect_element(null, attr_sys_nodes)

            # if not the first ctrl parent them to the previous one
            if prev_ctrl is not None:
                pm.parent(null, prev_ctrl)
                if i == 0 and pm.getAttr(self.parent_pymel_limb.ik_fk) == 1:
                    pm.parentConstraint(parent_jnt, null, mo=True)
            else:
                pm.parent(null, 'anim_grp')
                pm.parentConstraint(parent_jnt, null, mo=True)
            # then constrain the related joint to it
            prev_ctrl = ctrl
            pm.parentConstraint(ctrl, joint, mo=True)
            i = i + 1

    def _create_rig(self):
        # create the whole rig of this limb
        if self.limb_type == PymonkEnum.ROOT:
            self._create_root_elements()
        else:
            self._create_joints()
            if self.ik_fk == 1:
                self._create_ik_fk()
                if self.side_name == 'left':
                    self._create_ik_fk(True)
            else:
                self._create_controllers()
                if self.side_name == 'left':
                    self._create_controllers(True)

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

        # If limb_loc is not a root and no root_guides were created
    #    if self.limb_type != 'root' and not self.root_guides:
            # Raise an error concerning missing Root Guides
    #        raise MissingRootGuidesError(
    #            'Root guide does not exist yet, please build it first.')
        self._create_rig()
        return

# def build_limb(self):
#     """
#     Create joints and controllers from limb_loc stored data
#     """
#     name = self.limb_name
#     LOGGER.info('name: {}'.format(name))
#
#     limb_type = self.pymel_limb.get_value('limb_type')
#     LOGGER.info('limb_type: {}'.format(limb_type))
#
#     segments = self.pymel_limb.get_value('segments')
#     LOGGER.info('segments: {}'.format(segments))
#
#     build_fk = self.pymel_limb.get_value('build_fk')
#     LOGGER.info('build_fk: {}'.format(build_fk))
#
#     build_ik = self.pymel_limb.get_value('build_ik')
#     LOGGER.info('build_ik: {}'.format(build_ik))
#
#     self.create_joints(positions_list)
#
#     self.create_controllers(positions_list, colors_list)
#
#     raise NotImplementedError('Not implemented yet.')


# def unbuild_limb(self):
#     """
#     Delete joints and controllers associated to limb_loc
#     """
#     joints = self.pymel_limb.get_value('joints')
#     LOGGER.info('joints: {}'.format(joints))
#
#     controllers = self.pymel_limb.get_value('controllers')
#     LOGGER.info('controllers: {}'.format(controllers))
#
#     system_nodes = self.pymel_limb.get_value('system_nodes')
#     LOGGER.info('system_nodes: {}'.format(system_nodes))
#
#     raise NotImplementedError('Not implemented yet.')


def body_build(self):
    """
    create a basic limb from one or multiple guides linked to the limb_loc.
    This uses parent constraints so it's more useful for body limbs.
    """

    # reset attributes or else they will keep they length even if they're
    # not connected to nodes anymore
    self.reset_multi_attr('skin_joints')
    self.reset_multi_attr('controllers')
    self.reset_multi_attr('system_nodes')

    # get the guide nodes
    guide_list = self.get_limb_loc_connections('guides')

    previous_jnt = None
    previous_ctrl = None

    # create and place the joints on the guides positions and parent them
    # depending on the guide order
    for guide in guide_list:
        cmds.select(None)
        jnt_name = guide.replace('_loc', '_skin')
        cmds.joint(n=jnt_name)
        cmds.matchTransform(jnt_name, guide)
        self.add_and_link_limb_loc_attribute(jnt_name, 'skin_joints')
        if (previous_jnt is not None):
            cmds.parent(jnt_name, previous_jnt)
        previous_jnt = jnt_name

    # reorient the joints
    cmds.joint(self.get_limb_loc_connections('skin_joints')[0],
               edit=True, oj='xzy', sao='zup', ch=True, zso=True)
    length = len(cmds.getAttr(self.name() + '.skin_joints')[0]) - 1
    cmds.setAttr(str(self.get_limb_loc_connections('skin_joints')[length])
                 + '.jo', 0, 0, 0,
                 type="double3")

    joint_list = self.get_limb_loc_connections('skin_joints')

    # create the controllers on the joints positions, parent them the
    # same way and constraint the joints to them
    for joint in joint_list:
        ctrl_name = joint.replace('_skin', '_anim')
        cmds.circle(n=ctrl_name)
        cmds.matchTransform(ctrl_name, joint)
        self.add_and_link_limb_loc_attribute(ctrl_name, 'controllers')
        if (previous_ctrl is not None):
            cmds.parent(ctrl_name, previous_ctrl)
        previous_ctrl = ctrl_name
        cmds.parentConstraint(ctrl_name, joint)


def other_facial_build(self):
    """
    create a facial limb with multiple segments and no blendshape ctrl
    it uses direct connections
    """

    # get the guide nodes
    guide_list = self.get_limb_loc_connections('guides')

    previous_jnt = None
    previous_ctrl = None

    # create and place the joints on the guides positions and parent them
    # depending on the guide order
    for guide in guide_list:
        cmds.select(None)
        jnt_name = guide.replace('_loc', '_skin')
        cmds.joint(n=jnt_name)
        cmds.matchTransform(jnt_name, guide)
        self.add_and_link_limb_loc_attribute(jnt_name, 'skin_joints')
        if (previous_jnt is not None):
            cmds.parent(jnt_name, previous_jnt)
        previous_jnt = jnt_name

    # reorient the joints
    cmds.joint(self.get_limb_loc_connections('skin_joints')[0],
               edit=True, oj='xzy', sao='zup', ch=True, zso=True)
    length = len(cmds.getAttr(self.name() + '.skin_joints')[0]) - 1
    cmds.setAttr(str(self.get_limb_loc_connections('skin_joints')[length])
                 + '.jo', 0, 0, 0,
                 type="double3")

    joint_list = self.get_limb_loc_connections('skin_joints')

    # create the controllers on the joints positions, parent them the
    # same way and connect the joints to them
    for joint in joint_list:
        ctrl_name = joint.replace('_skin', '')
        ctrl = create.controller(core_name=ctrl_name, shape_preset='Square')
        display.set_color(ctrl, 'yellow')
        ctrl_name = str(ctrl_name) + '_anim'
        cmds.matchTransform(ctrl_name, joint)
        self.add_and_link_limb_loc_attribute(ctrl_name, 'controllers')
        if (previous_ctrl is not None):
            cmds.parent(ctrl_name, previous_ctrl)
        previous_ctrl = ctrl_name
        jnt = pm.ls(joint)[0]
        self.connect_new_limbs(jnt, ctrl)


def facial_build(self):
    """
    Create a default facial limb (joint, skin ctrl, bs ctrl) depending
    on the first guide of the limb loc
    """
    limb_type = cmds.getAttr(self.name() + '.limb_type')

    if len(cmds.getAttr(self.name() + '.guides')[0]) > 1:
        LOGGER.warning('a facial limb should not have more than one guide '
                       'yet')

    # get the guide nodes
    guide = self.get_limb_loc_connections('guides')[0]

    # create and place the joints on the guide position
    cmds.select(None)
    jnt_name = guide.replace('_loc', '_skin')
    cmds.joint(n=jnt_name)
    cmds.matchTransform(jnt_name, guide)

    # create the controller on the joint position
    ctrl_name = jnt_name.replace('_skin', '')
    if limb_type == 'cheek' or limb_type == 'nostril':
        ctrl = create.controller(core_name=ctrl_name, shape_preset='Square')
    else:
        ctrl = create.controller(core_name=ctrl_name, shape_preset='Square',
                                 shape_direction=(0, 0, 1))
    display.set_color(ctrl, 'yellow')
    ctrl_name = str(ctrl_name) + '_anim'
    cmds.matchTransform(ctrl_name, guide)

    # create the blendshape controller on the joint position and apply
    # all the parameters and constraints we want
    ctrl_bs_name = jnt_name.replace('_skin', 'bs')
    self.create_bs_ctrl(ctrl_bs_name)
    ctrl_bs_name = str(ctrl_bs_name) + '_anim'
    cmds.matchTransform(ctrl_bs_name, guide)
    ctrl_bs = pm.ls(ctrl_bs_name)[0]
    display.set_color(ctrl_bs, 'yellow')
    rig_tools.add_cancel_null(ctrl_bs)
    cmds.transformLimits(
        ctrl_bs_name, etx=(True, True), ety=(True, True), etz=(True, True))

    ctrl = pm.ls(ctrl_name)[0]
    jnt = pm.ls(jnt_name)[0]

    self.connect_new_limbs(jnt, ctrl)
    self.add_and_link_limb_loc_attribute(ctrl_bs_name, 'controllers')


def build(self):
    """
    calls the right build function depending on the limb_type
    """
    if self.limb_type.get() in self.BODY_LIMB_TYPES:
        self.body_build()
    elif self.limb_type.get() == 'other_facial':
        self.other_facial_build()
    elif self.limb_type.get() in self.FACIAL_LIMB_TYPES:
        self.facial_build()
    else:
        raise TypeError('Unrecognized limb_type {}'.format(
            self.limb_type.get()))


def unbuild(self):
    """
    unbuild the limb
    """
    to_reset = ['controllers', 'skin_joints', 'system_nodes']
    for element in to_reset:
        self.delete_nodes(element)
        self.reset_multi_attr(element)


def rebuild(self):
    """
    rebuild the limb
    """
    self.unbuild()
    self.build()


def add_and_link_pymel_limb_attribute(self, maya_node_name, node_type):
    """
    Create an attribute 'pymel_limb_boolean' to the maya node and link it to
    the right parameter of the limb loc
    depending on the type.
    :type maya_node_name: string
    :type maya_node_name: string
    :param node_type:
    :type node_type:
    """
    maya_node_name = str(maya_node_name)
    LOGGER.info('maya_node_name: {} (type: {})'.format(
        maya_node_name, type(maya_node_name)))

    if not self.is_valid_type(node_type):
        raise TypeError('Expected a valid node_type, got {}'.format(
            node_type))

    index = len(cmds.getAttr(self.name() + '.' + node_type)[0])
    if not cmds.objExists('{}.{}'.format(maya_node_name,
                                         PymonkEnum.MEMBERS_ATTRIBUTE)):
        self.addAttr(
            longName=PymonkEnum.MEMBERS_ATTRIBUTE, attributeType='bool')

    connections = cmds.listConnections('{}.{}'.format(
        self, PymonkEnum.MEMBERS_ATTRIBUTE), d=False, s=True)
    if not connections:
        cmds.connectAttr(
            self.name() + '.' + node_type + '[' + str(index) + ']',
            '{}.{}'.format(self, PymonkEnum.MEMBERS_ATTRIBUTE))


def link_null_nodes(self, base_name):
    """
    link all new null nodes to the limb loc
    :param base_name: string
    """
    for null_node in pm.ls(base_name + '*_null'):
        self.add_and_link_pymel_limb_attribute(
            str(null_node), self.AttributesEnum.SYSTEM_NODES)


def get_all_connections(self):
    """
    Get all the nodes connected to the limb loc
    :return: list of maya nodes
    """
    list_type = [self.AttributesEnum.GUIDES,
                 self.AttributesEnum.CONTROLLERS,
                 self.AttributesEnum.SKIN_JOINTS,
                 self.AttributesEnum.SKIN_JOINTS]
    connections_dict = {}
    for type in list_type:
        connections_dict[type] = self.get_pymel_limb_connections(type)
    return connections_dict


def get_r_name(name):
    """
    function that return the corresponding name for the right side
    :param name: string
    :return: string
    """
    # checks if the name starts with l_ (usually the case) and if it is,
    # just changes the first character into r
    if name.startswith('l_'):
        r_name = name[1:]
        return 'r' + r_name
    else:
        return 'r_' + name


def mirror_element(l_name, r_name, tmp_grp_name):
    """
    Mirror an element by duplicating it and putting it in a group with
    scale X
    -1
    :param l_name: string
    :param r_name: string
    :param tmp_grp_name: string
    :return:
    """
    cmds.duplicate(l_name, n=r_name)
    if cmds.listRelatives(r_name, f=True, typ='transform') is not None:
        for i in range(0, len(cmds.listRelatives(r_name))):
            if r_name not in cmds.listRelatives(r_name)[i]:
                cmds.delete(cmds.listRelatives(r_name, f=True)[i])
    cmds.transformLimits(
        r_name, etx=(False, False), ety=(False, False), etz=(False, False))
    cmds.group(n=tmp_grp_name, em=True)
    cmds.parent(r_name, tmp_grp_name)
    cmds.setAttr(tmp_grp_name + '.scaleX', -1)

def connect_new_limbs(self, jnt, ctrl):
    """
    Is used when a new limb is created : apply cancel null and link the new
    nodes to the limb loc
    :param jnt: pymel instance
    :param ctrl: pymel instance
    """
    rig_tools.add_cancel_null(ctrl)
    rig_tools.connect_items(jnt, ctrl)

    self.add_and_link_pymel_limb_attribute(jnt.name(),
                                           self.AttributesEnum.SKIN_JOINTS)
    self.add_and_link_pymel_limb_attribute(ctrl.name(),
                                           self.AttributesEnum.CONTROLLERS)

    base_name = ctrl.replace('_anim', '')
    self.link_null_nodes(base_name)


def mirror_facial_limb(self):
    """
    Mirror a facial limb by getting the left limb, duplicating it, mirroring
    it on the right side, applying the right constraints and linking all the
    new nodes to the limb loc.
    """
    # get all the element we need to mirror the limb
    l_joint_name = self.get_limb_loc_connections('skin_joints')[0]
    l_ctrl_name = self.get_limb_loc_connections('controllers')[0]
    l_ctrl_bs_name = self.get_limb_loc_connections('controllers')[1]

    r_joint_name = self.get_r_name(l_joint_name)
    r_ctrl_name = self.get_r_name(l_ctrl_name)
    r_ctrl_bs_name = self.get_r_name(l_ctrl_bs_name)
    jnt_tmp_grp_name = r_joint_name.replace('_skin', '_skin_tmp_grp')
    ctrl_tmp_grp_name = r_ctrl_name.replace('_anim', '_anim_tmp_grp')
    ctrl_bs_tmp_grp_name = r_ctrl_bs_name.replace('_anim', '_anim_tmp_grp')

    l_ctrl = pm.ls(l_ctrl_name)[0]
    l_ctrl_bs = pm.ls(l_ctrl_bs_name)[0]
    ctrl = pm.ls(r_ctrl_name)[0]
    jnt = pm.ls(r_joint_name)[0]
    ctrl_bs = pm.ls(r_ctrl_bs_name)[0]

    # mirror the elements without their group and constraints
    self.mirror_element(l_joint_name, r_joint_name, jnt_tmp_grp_name)
    self.mirror_element(l_ctrl.name(), r_ctrl_name, ctrl_tmp_grp_name)
    self.mirror_element(l_ctrl_bs.name(), r_ctrl_bs_name,
                        ctrl_bs_tmp_grp_name)

    # apply  the constraint between the joint and its controller
    self.connect_new_limbs(jnt, ctrl)

    # get rid of the groups that helped to mirror the elements
    cmds.parent(cmds.listRelatives(jnt_tmp_grp_name)[0], w=True)
    cmds.delete(jnt_tmp_grp_name)
    cmds.parent(cmds.listRelatives(ctrl_tmp_grp_name)[0], w=True)
    cmds.delete(ctrl_tmp_grp_name)

    rig_tools.add_cancel_null(ctrl_bs)

    # change the ctrl's color depending on its side
    display.set_color(l_ctrl, 'blue')
    display.set_color(l_ctrl_bs, 'blue')
    display.set_color(ctrl, 'red')
    display.set_color(ctrl_bs, 'red')

    base_bs_name = ctrl_bs.replace('_anim', '')
    self.link_null_nodes(base_bs_name)

    cmds.parent(cmds.listRelatives(ctrl_bs_tmp_grp_name)[0], w=True)
    cmds.delete(ctrl_bs_tmp_grp_name)

    cmds.transformLimits(
        r_ctrl_bs_name,
        etx=(True, True), ety=(True, True), etz=(True, True))

def mirror_other_facial_limb(self):
    """
    Mirror a facial limb with multiple segments by getting the left limb,
    duplicating it, mirroring it on the right side, applying the right
    constraints and linking all the new nodes to the limb loc.
    """
    nb_segments = self.segments.get()

    previous_jnt = None
    previous_ctrl = None

    # get all the left joints and ctrls
    for i in range(0, nb_segments):
        l_jnt_name = self.get_limb_loc_connections('skin_joints')[i]
        r_jnt_name = self.get_r_name(l_jnt_name)
        jnt_tmp_grp_name = r_jnt_name.replace('_skin', '_skin_tmp_grp')
        l_ctrl_name = self.get_limb_loc_connections('controllers')[i]
        r_ctrl_name = self.get_r_name(l_ctrl_name)
        ctrl_tmp_grp_name = r_ctrl_name.replace('_anim', '_anim_tmp_grp')

        self.mirror_element(l_jnt_name, r_jnt_name, jnt_tmp_grp_name)
        self.mirror_element(l_ctrl_name, r_ctrl_name, ctrl_tmp_grp_name)

        l_ctrl = pm.ls(l_ctrl_name)[0]
        r_ctrl = pm.ls(r_ctrl_name)[0]
        r_jnt = pm.ls(r_jnt_name)[0]

        # change the ctrl's color depending on its side
        display.set_color(l_ctrl, 'blue')
        display.set_color(r_ctrl, 'red')

        # parent the right elements the same way as the left ones
        if (previous_jnt is not None) and (previous_ctrl is not None):
            cmds.parent(r_jnt_name, previous_jnt)
            cmds.parent(r_ctrl_name, previous_ctrl)
        else:
            cmds.parent(r_jnt_name, w=True)
            cmds.parent(r_ctrl_name, w=True)
            trans_node = cmds.listRelatives(r_jnt_name, p=True)[0]
            self.add_and_link_limb_loc_attribute(trans_node, 'system_nodes')

        self.connect_new_limbs(r_jnt, r_ctrl)

        # get rid of the groups that helped to mirror the elements
        cmds.delete(jnt_tmp_grp_name)
        cmds.delete(ctrl_tmp_grp_name)

        basename = r_jnt_name.replace('_skin', '')
        self.link_null_nodes(basename)

        previous_jnt = r_jnt_name
        previous_ctrl = r_ctrl_name

def mirror_limb(self):
    """
    calls the right mirror method depending on the limb type
    """
    l_joint_name = self.get_limb_loc_connections('skin_joints')[0]
    if not l_joint_name.startswith('l_'):
        types = ['controllers', 'skin_joints', 'system_nodes']
        for type in types:
            for element in self.get_limb_loc_connections(type):
                cmds.rename(element, 'l_' + element)
    if self.limb_type.get() in self.BODY_LIMB_TYPES:
        raise TypeError('Not implemented yet, only facial')
    elif self.limb_type.get() == 'other_facial':
        self.mirror_other_facial_limb()
    elif self.limb_type.get() in self.FACIAL_LIMB_TYPES:
        self.mirror_facial_limb()
    else:
        raise TypeError('Unrecognized limb_type {}'.format(
            self.limb_type.get()))


def create_bs_ctrl(self, ctrl_name):
    """
    create a bs ctrl with the shape depending on the typy of limb
    :param ctrl_name: string
    """
    type = self.limb_type

    if type == 'mouth':
        create.controller(core_name=ctrl_name, shape_preset='Arrow4',
                          shape_direction=(0, 0, 1))
    elif type == 'brow':
        create.controller(core_name=ctrl_name, shape_preset='Brow',
                          shape_direction=(0, 1, 0))
    elif type == 'cheek':
        create.controller(core_name=ctrl_name, shape_preset='Circle')
    else:
        create.controller(core_name=ctrl_name, shape_preset='SenzuBean')


def create_controllers(self):
    raise NotImplementedError('Please implement first')
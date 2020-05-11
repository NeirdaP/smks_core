"""Ribbon Module."""
import traceback
import logging
import maya.cmds
import pymel.core as pm
from supa.tools.lib.py_tools.maya import attributes, axes
from supa.tools.lib.py_tools.rigging import rig_tools, mass_compensation
from supa.tools.lib.py_tools.rigging import skin_proxy as skin_proxy_tools

SPACE = ' ' * 4


class Ribbon(object):

    @staticmethod
    def _get_string_axis(axis):
        if all([axis[0] != 0, not axis[1], not axis[2]]):
            return 'x'

    def __init__(self):
        """Constructor."""
        self.sections = 5

        self.width = 1
        self.length = self.sections

        self.base_name = 'new_ribbon'

        self.axis = (1, 0, 0)
        self.controls = 2  # start, mid, end

        # Items to be created
        self.geometry = None
        self.system_grp = None
        self.anim_grp = None
        self.curves = []
        self.leader_skin_joints = []
        self.follower_joints = []

        self.use_history = True

    def create_system_grp(self):
        self.system_grp = maya.cmds.createNode(
            'transform', name='.'.join([self.base_name, 'system', 'grp']))
        ribbon_attr = attributes.add_attr(
            self.system_grp, attr_type='string', ln='ribbon',
            dv=str(self.__dict__))
        maya.cmds.setAttr(ribbon_attr, str(self.__dict__), type='string')
        return self.system_grp

    def create_anim_grp(self):
        self.anim_grp = maya.cmds.createNode(
            'transform', name='.'.join([self.base_name, 'anim', 'grp']))
        return self.anim_grp

    def create_geometry(self):
        # Create curves
        self.curves = []
        for i, offset in enumerate([-self.length * .5, self.length * .5]):
            curve = maya.cmds.curve(
                d=1,
                p=[(0, 0, self.width * .5), (0, 0, -self.width * .5)],
                k=[0, 1],
                name='_'.join([self.base_name, str(i), 'build', 'crv']))
            position = [a * offset for a in self.axis]
            maya.cmds.xform(curve, ws=True, t=position)
            self.curves.append(curve)
        maya.cmds.parent(self.curves, self.system_grp)

        # Create Loft
        loft_surface, loft_node = maya.cmds.loft(
            self.curves,
            degree=1,
            autoReverse=False,
            name='_'.join([self.base_name, 'loft']))

        self.geometry, rebuild_node = maya.cmds.rebuildSurface(
            loft_surface,
            constructionHistory=1,
            replaceOriginal=1,
            rebuildType=0,
            endKnots=1,
            keepRange=0,
            keepControlPoints=0,
            keepCorners=0,
            spansU=self.sections,
            degreeU=3,
            spansV=1,
            degreeV=1,
            tolerance=1000,
            fitRebuild=0,
            direction=2)

        maya.cmds.select(clear=True)
        return self.geometry

    def add_follicles(self):
        # Store initial selection
        initial_selection = maya.cmds.ls(sl=True)

        if not self.geometry:
            message = 'No geometry.'
            logging.error(message)
            raise RuntimeError(message)

        if not maya.cmds.objExists(self.geometry):
            message = "Geometry doesn't exist"
            logging.error(message)
            raise RuntimeError(message)

        maya.cmds.select(self.geometry, replace=True)

        previous_hair_systems = maya.cmds.ls(type='hairSystem')
        logging.debug('previous_hair_systems: {}'.format(previous_hair_systems))

        previous_nucleus_nodes = maya.cmds.ls(type='nucleus')
        logging.debug(
            'previous_nucleus_nodes: {}'.format(previous_nucleus_nodes))

        # Pymel's evals are easier to debug and more robust
        pm.language.Mel.eval(
            'createHair {} 1 2 0 0 0 0 1 0 2 2 1;'.format(self.sections))

        current_hair_systems = maya.cmds.ls(type='hairSystem')
        current_nucleus_nodes = maya.cmds.ls(type='nucleus')

        new_hair_systems = [
            n for n in current_hair_systems if n not in previous_hair_systems]
        if len(new_hair_systems) > 1:
            raise IndexError('More than one hairSystem has been created.')
            return False

        new_nucleus_nodes = [
            n for n in current_nucleus_nodes
            if n not in previous_nucleus_nodes]
        if len(new_nucleus_nodes) > 1:
            raise IndexError('More than one nucleus has been created.')
            return False

        created_hairsystem = pm.PyNode(new_hair_systems[0])
        logging.debug('created_hairsystem: {}'.format(created_hairsystem))

        created_nucleus_node = pm.PyNode(new_nucleus_nodes[0])
        logging.debug('created_nucleus_node: {}'.format(created_nucleus_node))

        # Rename Follicles group
        follicles_created = created_hairsystem.listFuture(
            type='follicle')
        follicles_group = pm.nodetypes.DagNode(
            follicles_created[0]).getParent(generations=2)
        logging.debug('follicles_group: {}'.format(follicles_group))
        maya.cmds.rename(
            str(follicles_group), '{}_follicles_grp'.format(self.base_name))

        # Remove curves
        curves_created = created_hairsystem.listFuture(type='nurbsCurve')
        logging.debug('curves_created: {}'.format(curves_created))
        curves_group = pm.nodetypes.DagNode(
            curves_created[0]).getParent(generations=2)

        # Restore initial selection
        maya.cmds.select(initial_selection, replace=True)

        maya.cmds.delete(
            str(created_hairsystem.getParent()),
            str(created_nucleus_node),
            str(curves_group)
        )
        for i, follicle in enumerate(follicles_created):
            transform = str(follicle.getParent())
            transform_children = maya.cmds.listRelatives(
                transform, type='transform')
            maya.cmds.rename(
                transform, '_'.join([self.base_name, str(i + 1), 'follicle']))
            if transform_children:
                maya.cmds.delete(transform_children)
        if self.system_grp:
            maya.cmds.parent(str(follicles_group), self.system_grp)

        follicles = []
        for follicle_shape in follicles_created:
            follicles.append(str(follicle_shape.getParent()))

        return follicles

    def add_mass_compensation(self):
        """Add Mass Compensation."""
        loft_shape = maya.cmds.listRelatives(self.geometry, shapes=True)[0]
        curve_from_surf_node = maya.cmds.createNode(
            'curveFromSurfaceIso',
            name='{}_crvFromSurf'.format(self.base_name))
        curve_info_node = maya.cmds.createNode(
            'curveInfo', name='{}_curveInfo'.format(self.base_name))
        maya.cmds.connectAttr(
            '{}.worldSpace[0]'.format(loft_shape),
            '{}.inputSurface'.format(curve_from_surf_node))
        maya.cmds.setAttr(
            '{}.isoparmDirection'.format(curve_from_surf_node), 0)
        maya.cmds.setAttr('{}.isoparmValue'.format(curve_from_surf_node), .5)
        maya.cmds.connectAttr(
            '{}.outputCurve'.format(curve_from_surf_node),
            '{}.inputCurve'.format(curve_info_node))

        attributes.add_attr(
            self.system_grp, attr_type='separator', ln='length_info',
            nn='[LENGTH INFO]')
        rest_length_attr = attributes.add_attr(
            self.system_grp, 'double', 'rest_length', dv=self.length)
        current_length_attr = attributes.add_attr(
            self.system_grp, 'double', 'current_length', dv=self.length)
        attributes.add_attr(
            self.system_grp, attr_type='separator', ln='stretch_info',
            nn='[STRETCH INFO]')
        stretch_ratio_attr = attributes.add_attr(
            self.system_grp, 'double', 'stretch_ratio', dv=1.0)
        mass_comp_attr = attributes.add_attr(
            self.system_grp, 'double', 'mass_compensation', dv=1.0)

        maya.cmds.connectAttr(
            '{}.arcLength'.format(curve_info_node), current_length_attr)
        # divide to get stretch ratio
        stretch_ratio_md = maya.cmds.createNode(
            'multiplyDivide',
            n='_'.join([self.base_name, 'stretch', 'ratio', 'md']))
        maya.cmds.setAttr('{}.operation'.format(stretch_ratio_md), 2)
        maya.cmds.connectAttr(
            current_length_attr, '{}.input1X'.format(stretch_ratio_md))
        maya.cmds.connectAttr(
            rest_length_attr, '{}.input2X'.format(stretch_ratio_md))
        maya.cmds.connectAttr(
            '{}.outputX'.format(stretch_ratio_md), stretch_ratio_attr)

        mass_comp_output = mass_compensation.add_mass_compensation(
            input_attr=stretch_ratio_attr, base_name=self.base_name)
        maya.cmds.connectAttr(mass_comp_output, mass_comp_attr)

        for joint in self.follower_joints:
            for axis in 'xyz':
                if axis == axes.get_axis_from_vector(self.axis):
                    source = stretch_ratio_attr
                else:
                    source = mass_comp_attr
                destination = '{}.s{}'.format(joint, axis)
                connections = maya.cmds.listConnections(destination, p=True)
                if connections:
                    logging.info(
                        'Found {} already existing connection on destination '
                        'attr {}'.format(len(connections), destination))
                    for connection in connections:
                        logging.info('{}- {}'.format(SPACE, connection))
                        mult = maya.cmds.createNode(
                            'multDoubleLinear',
                            name='_'.join(
                                [self.base_name, 'mass', 'comp', 'mult']))
                        maya.cmds.connectAttr(
                            connection, '.'.join([mult, 'input1']))
                        maya.cmds.connectAttr(
                            '.'.join([mult, 'output']),
                            destination,
                            force=True)
                        destination = '.'.join([mult, 'input2'])
                maya.cmds.connectAttr(source, destination)

    def add_skin_proxy(self):
        """Add Skin Proxy."""
        if not self.follower_joints:
            logging.error('No follower_joints created yet.')
        if not self.leader_skin_joints:
            logging.error('No leader_skin_joints created yet.')
        amount = len(self.leader_skin_joints)
        if amount != 2:
            logging.error(
                'There should only be 2 leader_skin_joints and not {}.'.format(
                    amount))

        joints_list = list(self.follower_joints)
        joints_list.insert(0, self.leader_skin_joints[0])
        joints_list.append(self.leader_skin_joints[-1])
        skin_proxy, build_grp = skin_proxy_tools.create_skin_proxy(joints_list)
        maya.cmds.parent([skin_proxy, build_grp], self.system_grp)

    def skin_build_curves(self):
        """Skin Build Curves."""
        for curve, joint in zip(self.curves, self.leader_skin_joints):
            maya.cmds.skinCluster(curve, joint, tsb=True)

    def skin_geometry(self):
        """Skin Geometry."""
        maya.cmds.skinCluster(self.geometry, self.leader_skin_joints, tsb=True)

    def add_controllers(self):
        """Add Controllers to Ribbon."""
        if not self.create_anim_grp():
            raise RuntimeError('No anim_grp could be created')

        settings = (
            (self.follower_joints, 'Square', (1,) * 3, 'follower'),
            (self.leader_skin_joints, 'RoundArrow', (1.2,) * 3, 'leader')
        )
        for joints, shape_type, scale, label in settings:
            anim_grp = maya.cmds.createNode(
                'transform', name='_'.join(
                    [self.base_name, label, 'anim', 'grp']))
            maya.cmds.parent(anim_grp, self.anim_grp)
            rig_tools.rig_items(
                joints,
                shape_type=shape_type,
                direction=self.axis,
                rig_mode='connection',
                scale=scale,
                force_parent=anim_grp)

    def create(self):
        """Create a n subdivisions nurbs plane with sticked joints on it."""
        maya.cmds.undoInfo(openChunk=True)
        try:
            # Create system_grp
            if not self.create_system_grp():
                raise RuntimeError('No system_grp were created.')

            # Create plane
            # self.geometry, node = maya.cmds.nurbsPlane(
            #     axis=normal,
            #     width=self.sections,
            #     lengthRatio=1.0 / self.sections,
            #     patchesU=self.sections,
            #     patchesV=1,
            #     name='_'.join([self.base_name, 'geo']))
            if not self.create_geometry():
                raise RuntimeError('No geometry were created.')

            maya.cmds.parent(self.geometry, self.system_grp)

            # Create Follicles
            follicles = self.add_follicles()
            logging.debug('follicles: {}'.format(follicles))

            # Create follower joints
            for i, follicle in enumerate(follicles):
                maya.cmds.select(follicle, replace=True)
                joint = maya.cmds.joint(
                    radius=self.width,
                    n='_'.join([self.base_name, str(i + 1), 'skin']))
                maya.cmds.xform(joint, ws=True, ro=(0, 0, 0))
                self.follower_joints.append(joint)
            maya.cmds.makeIdentity(self.follower_joints, apply=True)

            # Create leader skin joints
            for offset, label in (
                    (-self.length, 'start'), (self.length, 'end')):
                maya.cmds.select(clear=True)
                pos = [float(n) * offset * .5 for n in self.axis]
                self.leader_skin_joints.append(
                    maya.cmds.joint(
                        p=pos,
                        radius=self.width,
                        n='_'.join([self.base_name, label, 'skin']))
                )

            if self.use_history:
                self.skin_build_curves()
            else:
                self.skin_geometry()

            self.add_controllers()
            self.add_mass_compensation()
            self.add_skin_proxy()
            maya.cmds.select(self.system_grp, replace=True)

        except Exception:
            traceback.print_exc()
        maya.cmds.undoInfo(closeChunk=True)

    def attach_ribbon():
        """Constrain Ribbon."""
        pass

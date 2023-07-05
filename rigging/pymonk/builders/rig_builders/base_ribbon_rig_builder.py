import pymel.core as pm

from smks_core.logging import LOGGER, SPACE, Indent
from smks_core.rigging.pymonk.builders.rig_builders._abstract_nurbs_rig_builder\
    import _AbstractNurbsRigBuilder
from smks_core.rigging.ribbon_tools import attach_ribbon
from smks_core.utils.maya.node_types import NodeTypes

from smks_core.utils.python.math_tools import perpendicular_vector

from smks_core.rigging.script_curve import get_curve_dict_from_transforms
from smks_core.rigging.skinning import copy_skin
from smks_core.rigging.blendshape_tools import add_input_blendshape

from smks_core.utils.python.math_tools import similar_float_lists, \
    compare_list_values
from smks_core.utils.maya import axes
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.display import set_color

from smks_core.rigging import mass_conservation
from smks_core.rigging.shapes_lib import ShapePresets
from smks_core.rigging.xforms import position_to_matrix

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import ExistingTipJointError, \
    MissingPymelLimbAttributeError
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_limb_property
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum
from smks_core.rigging.pymonk.builders.rig_builders.skin_proxy_builder \
    import SkinProxyBuilder

SYSTEM_NODES = AttributesEnum.SYSTEM_NODES


class BaseRibbonRigBuilder(_AbstractNurbsRigBuilder):
    """
    Ribbon Rig builder that creates Ribbon from skin_joints.
    """

    def __init__(self, pymel_limb, limb_settings):
        super(BaseRibbonRigBuilder, self).__init__(pymel_limb, limb_settings)

        try:
            self.sections = self.pymel_limb.ribbon_sections.get()
        except MissingPymelLimbAttributeError as e:
            # TO REMOVE LATER
            LOGGER.warning(f'{e}. Forcing 5 sections.')
            self.sections = 5

        self.base_name = self.pymel_limb.label
        self._controls = None
        self.add_mid_anims = self.pymel_limb.add_mid_anims

        self.curves = []
        self.follicles = []
        self.constraint_nulls = []
        self.radii = []

        self.periodic = False

        self.u_joints = 1
        self.v_joints = int(self.sections)

        self.use_history = True
        self.name_args['core_name'] = f'{self.limb_name}_ribbon'

        self._skin_proxy_builder = SkinProxyBuilder(pymel_limb, limb_settings)

    # Properties for items to be created
    ribbon_geometry = item_limb_property('ribbon_geometry', None)

    @property
    def leader_skin_joints(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.RIBBON_LEADER_SKIN_JOINTS)

    @property
    def follower_skin_joints(self):
        follower_skin_joints = self.pymel_limb.get_connected_elements(
            AttributesEnum.RIBBON_FOLLOWER_SKIN_JOINTS)
        LOGGER.debug(f'follower_skin_joints: {follower_skin_joints}')
        return follower_skin_joints

    @property
    def leader_anim_nulls(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.RIBBON_LEADER_ANIM_NULLS)

    @property
    def leader_anims(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.RIBBON_LEADER_ANIMS)

    @property
    def follower_anims(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.RIBBON_FOLLOWER_ANIMS)

    @property
    def ribbon_leaders_display_attr(self):
        return self.pymel_limb.get_attribute(
            AttributesEnum.RIBBON_LEADERS_DISPLAY)

    @property
    def ribbon_followers_display_attr(self):
        return self.pymel_limb.get_attribute(
            AttributesEnum.RIBBON_FOLLOWERS_DISPLAY)

    def _initialize_parameters(self):
        LOGGER.debug(f'skin_joints: {self.skin_joints}')
        mid_joint = self.skin_joints[-1]
        LOGGER.debug(f'mid_joint: {mid_joint}')
        self.ribbon_width = mid_joint.radius.get() * .5
        controllers = self.extended_skin_joints
        radius = 1.0

        for i, jnt in enumerate(self.extended_skin_joints):
            LOGGER.info(f'i: {i}')
            radius = jnt.radius.get()
            LOGGER.info(f'    appending radius: {radius}...')
            self.radii.append((radius, jnt))
            if self.add_mid_anims and i != len(self.extended_skin_joints) - 1:
                LOGGER.info(f'    appending radius: {radius}...')
                self.radii.append((radius, None))

        if self.add_mid_anims:
            self.controls = len(controllers) * 2 - 1  # start, mid, end
        else:
            self.controls = len(controllers)

        LOGGER.debug('self.skin_joints:')
        for i, joint in enumerate(self.skin_joints):
            LOGGER.debug(f'    - [{i}] {joint}')

    def _create_system_grp(self):
        super(BaseRibbonRigBuilder, self)._create_system_grp()
        # ribbon_attr = self._add_attr(attr_type='string', ln='ribbon',
        #                              dv=str(self.__dict__))
        # pm.setAttr(ribbon_attr, str(self.__dict__), type='string')

    def _create_loft_surface(self):
        """
        Create a loft surface
        """
        name = self.naming_convention.get_name(self.name_args.get('core_name'),
                                               'loft',
                                               side=self.name_args.get('side'))
        self.ribbon_geometry, loft_node = pm.loft(self.curves, degree=1,
                                                  autoReverse=False, name=name)

    def _create_nurbs_surface_geometry(self):
        self._create_build_curves()
        self._create_loft_surface()
        ribbon_geometry = self.ribbon_geometry
        LOGGER.debug(f'ribbon_geometry: {ribbon_geometry} '
                     f'({type(ribbon_geometry)})')
        pm.select(clear=True)
        pm.parent(ribbon_geometry, self.system_grp)
        if not self.ribbon_geometry:
            raise RuntimeError('No geometry were created.')

    def _create_follicles(self):
        nurbs_surface = self.ribbon_geometry
        # Créez un nouveau follicle pour chaque point de surface sur la
        # surface NURBS
        self.follicles = []
        follicles_grp = self._create_group('follicles', parent=self.system_grp)
        for u in range(self.u_joints):  # Pour chaque point en U
            u_step = 1.0 / self.u_joints
            for v in range(self.v_joints):  # Pour chaque point en V
                v_step = 1.0 / self.v_joints
                name = f'{u}_{v}'

                # follicle_transform = self._create_transform(
                #     extra_part=name, parent=follicles_grp)
                follicle_transform = self._create_node(
                    'transform', extra_part=f'{name}_fol',
                    parent=follicles_grp)
                follicle_shape = self._create_node(
                    'follicle', extra_part=f'{name}',
                    parent=follicle_transform)

                # Attach follicle to NURBS surface
                pm.connectAttr(nurbs_surface.local,
                               follicle_shape.inputSurface)
                pm.connectAttr(nurbs_surface.getShape().worldMatrix[0],
                               follicle_shape.inputWorldMatrix)

                pm.connectAttr(follicle_shape.outRotate,
                               follicle_transform.rotate)
                pm.connectAttr(follicle_shape.outTranslate,
                               follicle_transform.translate)

                # Définissez les paramètres du follicule en fonction des
                # coordonnées UV de la surface NURBS
                pm.setAttr(follicle_shape.parameterU, u_step * .5 + u * u_step)
                pm.setAttr(follicle_shape .parameterV, v_step * .5 + v * v_step)
                self.follicles.append(follicle_transform)

    def _get_length_curve_from_ribbon_geometry(self):
        ind = Indent(0)
        curve_from_surf_node = self._create_node(
            NodeTypes.CURVE_FROM_SURFACE_ISO)
        LOGGER.debug(f'{ind.nt(1)}curve_from_surf_node: {curve_from_surf_node}')
        pm.connectAttr(self.ribbon_geometry.getShape().worldSpace[0],
                       curve_from_surf_node.inputSurface)
        curve_from_surf_node.isoparmDirection.set(1)
        curve_from_surf_node.isoparmValue.set(1)
        self._length_curve = curve_from_surf_node.outputCurve
        return self.length_curve

    def _add_skin_proxy(self):
        """Add Skin Proxy."""
        if not self.follower_skin_joints:
            LOGGER.error('No follower_joints created yet.')
        if not self.leader_skin_joints:
            LOGGER.error('No leader_skin_joints created yet.')
        amount = len(self.leader_skin_joints)
        # if amount != 2:
        #     LOGGER.warning(f'Expected 2 leader_skin_joints, got: {amount}.')

        joints_list = list(self.follower_skin_joints)
        joints_list.insert(0, self.leader_skin_joints[0])
        joints_list.append(self.leader_skin_joints[-1])
        super(BaseRibbonRigBuilder, self)._add_skin_proxy_on_joints(joints_list)

    # def skin_width_build_curves(self):
    #     """Skin Build Curves."""
    #     for curve, joint in zip(self.curves, self.leader_skin_joints):
    #         pm.skinCluster(curve, joint, tsb=True)

    def _skin_length_build_curves(self):
        """Skin Build Curves."""
        for curves in (self.straight_curves, self.curves):
            for curve in curves:
                copy_skin(self.skin_proxy_curve, curve)

    def skin_geometry(self):
        """Skin Geometry."""
        pm.skinCluster(self.ribbon_geometry, self.leader_skin_joints, tsb=True)

    def _create_leader_anim_null(
            self, *args, pymonk_type=AttributesEnum.RIBBON_LEADER_ANIM_NULLS,
            **kwargs):
        LOGGER.debug('Creating leader_anim_null...')
        LOGGER.debug(f'args: {args}')
        LOGGER.debug(f'kwargs: {kwargs}')
        LOGGER.debug(f'pymonk_type: {pymonk_type}')
        null = self._create_null(*args, pymonk_type=pymonk_type, **kwargs)
        return null

    def _create_follower_controller(
            self, *args, pymonk_type=AttributesEnum.RIBBON_FOLLOWER_ANIMS,
            **kwargs):
        follower_anim = self._create_anim(
            *args, line_width=PymonkEnum.RIBBON_FOLLOWER_CONTROLLER_WIDTH,
            pymonk_type=pymonk_type, **kwargs)
        pm.connectAttr(self.ribbon_followers_display_attr,
                       follower_anim.lodVisibility)
        return follower_anim

    def _create_leader_controller(
            self, *args, pymonk_type=AttributesEnum.RIBBON_LEADER_ANIMS,
            **kwargs):
        leader_anim = self._create_anim(
            *args, line_width=PymonkEnum.RIBBON_LEADER_CONTROLLER_WIDTH,
            pymonk_type=pymonk_type, **kwargs)
        pm.connectAttr(self.ribbon_leaders_display_attr,
                       leader_anim.lodVisibility)
        return leader_anim

    def _create_anims(self):
        """Create Ribbon Controllers for both follower and leader joints."""
        self.create_anim_grp()
        if not self.anim_grp:
            raise RuntimeError('No anim_grp could be created')

        for attribute_name in (AttributesEnum.RIBBON_LEADERS_DISPLAY,
                               AttributesEnum.RIBBON_FOLLOWERS_DISPLAY):
            self.pymel_limb.add_attr('bool', attribute_name)

        settings = (
            (self.follower_skin_joints,
             ShapePresets.SQUARE, (1,) * 3, 'follower'),
            (self.leader_skin_joints,
             ShapePresets.ROUNDARROW, (1, ) * 3, 'leader')
        )
        follicles = self.follicles
        aim_vector = self.aim_vector
        anim_grp = self.anim_grp

        for joints, shape_type, scale, label in settings:
            sub_anim_grp = self._create_group(f'{label}_anim', parent=anim_grp)
            for i, joint in enumerate(joints):
                increment = i + 1
                matrix = pm.xform(joint, q=True, ws=True, matrix=True)
                kwargs = {'name': f'{label}_{increment}',
                          'parent': sub_anim_grp,
                          'matrix': matrix}
                if label == 'leader':
                    null = self._create_leader_anim_null(**kwargs)
                else:
                    null = self._create_null(**kwargs)
                kwargs.update({'shape_direction': aim_vector,
                               'shape_preset': shape_type,
                               'parent': null,
                               'scale': [_ * joint.radius.get() for _ in scale]
                               })
                if label == 'follower':
                    controller = self._create_follower_controller(**kwargs)
                elif label == 'leader':
                    controller = self._create_leader_controller(**kwargs)
                else:
                    raise NameError(f'Unrecognized label \'{label}\'.')

                # Check controller matrix
                controller_matrix = pm.xform(controller, q=True, ws=True,
                                             matrix=True)
                if not similar_float_lists(controller_matrix, matrix):
                    raise ValueError(f'Expected matrix:\n{matrix}\nfor new '
                                     f'controller {controller}, got:\n'
                                     f'{controller_matrix}')

                ik_color = PymonkEnum.SIDE_TO_COLOR_IK.get(self.side_name)
                set_color(controller, ik_color)
                if label == 'follower':
                    pm.parentConstraint(follicles[i], null, mo=True)
                    constraint_null = self.constraint_nulls[i]
                    pm.parentConstraint(controller, constraint_null)
                    pm.scaleConstraint(controller, constraint_null)

                else:
                    pm.parentConstraint(controller, joint)
                    pm.scaleConstraint(controller, joint)

    def _create_leader_joint(self, *args, **kwargs):
        kwargs['pymonk_type'] = AttributesEnum.RIBBON_LEADER_SKIN_JOINTS
        return super(BaseRibbonRigBuilder, self)._create_joint(*args, **kwargs)

    def _create_follower_joint(self, *args, **kwargs):
        kwargs['pymonk_type'] = AttributesEnum.RIBBON_FOLLOWER_SKIN_JOINTS
        return super(BaseRibbonRigBuilder, self)._create_joint(*args, **kwargs)

    def _create_follower_skin_joints(self, width):
        for i, follicle in enumerate(self.follicles):
            name = f'ribbon_follower_{str(i + 1)}'
            follicle_position = pm.xform(follicle, q=True, ws=True, t=True)
            LOGGER.debug(f'follicle_position: {follicle_position}')
            matrix = position_to_matrix(follicle_position)
            LOGGER.debug(f'matrix: {matrix}')
            constraint_null = self._create_null(name, parent=follicle,
                                                matrix=matrix)
            after_matrix = pm.xform(constraint_null, q=True, ws=True,
                                    matrix=True)
            LOGGER.debug(f'after_matrix: {after_matrix}')
            if not all(compare_list_values(matrix, after_matrix)):
                message = f'Expected matrix 1, got 2: ' \
                          f'\n1: {matrix}' \
                          f'\n2: {after_matrix}.'
                raise RuntimeError(message)

            self.constraint_nulls.append(constraint_null)
            joint = self._create_follower_joint(name, parent=constraint_null,
                                                radius=width, matrix=matrix)
            pm.xform(joint, ws=True, ro=(0, 0, 0))

    def _create_leader_skin_joints(self, width):
        length = self.length
        controls = self.controls
        aim_vector = self.aim_vector

        # Create leader skin joints
        for i in range(controls):
            pm.select(clear=True)
            # pos = [float(n) * -self.length * .5 for n in self.aim_vector]
            pos = [((-length * .5) + (i * (length / (controls - 1)))) * aim
                   for aim in aim_vector]
            # radius = self.extended_skin_joints[i].radius.get()
            LOGGER.info(f'Getting index {i} / {controls}...')
            radius, jnt = self.radii[i]
            joint = self._create_leader_joint(f'ribbon_leader_{str(i + 1)}',
                                              parent=self.system_grp,
                                              radius=radius)
            pm.xform(joint, ws=True, t=pos)
            self.leader_skin_joints.append(joint)

    def _create_joints(self):
        """
        Create follower skin joints (bound to follicles) and then leader
        skin joints.
        """
        width = self.ribbon_width
        self._create_follower_skin_joints(width)
        self._create_leader_skin_joints(width)

    def _attach_ribbon(self):
        joints = [jnt for radius, jnt in self.radii]
        attach_ribbon(joints, self.leader_anim_nulls, self.leader_anims)

    def _tmp_check_display_attributes(self):
        for attribute_name in (AttributesEnum.RIBBON_LEADERS_DISPLAY,
                               AttributesEnum.RIBBON_FOLLOWERS_DISPLAY):
            try:
                if pm.objExists(self.pymel_limb.get_attribute(attribute_name)):
                    raise RuntimeError(f'{self.pymel_limb} should not have any '
                                       f'{attribute_name} attribute at this '
                                       f'point.')
            except MissingPymelLimbAttributeError as e:
                LOGGER.info(str(e))

    def build(self):
        """
        Create a n subdivisions nurbs plane with sticky joints on it.
        """
        self._pre_build()
        self._tmp_check_display_attributes()
        try:
            self._create_tip_joint()
        except ExistingTipJointError as e:
            LOGGER.warning(str(e))

        self._initialize_parameters()

        self._create_system_grp()
        self._create_nurbs_surface_geometry()
        self._create_follicles()
        self._create_joints()

        self._create_skin_proxy_curve()

        if self.use_history:
            self._skin_length_build_curves()
            self._rebuild_straight_curves()
            self._blendshape_curves()
        else:
            self.skin_geometry()

        self._tmp_check_display_attributes()
        self._create_anims()

        length_attr = self._get_length_attr(length_curve)
        self._add_mass_compensation(length_attr)
        self._add_skin_proxy()
        pm.select(self.system_grp, replace=True)
        self._attach_ribbon()

        self._create_or_update_limb_anim_set(
            anim_type_attributes=(AttributesEnum.RIBBON_LEADER_ANIMS,
                                  AttributesEnum.RIBBON_FOLLOWER_ANIMS))
        self._post_build()

    def delete(self):
        pass

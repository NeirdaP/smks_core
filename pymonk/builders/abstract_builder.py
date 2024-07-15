from maya import cmds
import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER, Indent
from smks_core.maya.attributes.duplicate import duplicate_attribute

from smks_core.maya.attributes.lock import lock_attributes
from smks_core.maya.axes import get_axis_from_vector
from smks_core.maya.attributes.attribute_types import XFORM_ATTRIBUTES
from smks_core.maya.constraints.tools.pymel import matrix_constraint
from smks_core.maya.display import set_color
from smks_core.maya.nodes import NodeType
from smks_core.maya.references.api import is_referenced
from smks_core.maya.rigging.create.animation_controllers import (
    create_controller, create_preset_curve, create_sys_controller)
from smks_core.maya.rigging.create.rig_elements import (create_locator,
                                                        create_pole_vector)
from smks_core.maya.rigging.create.transforms import create_joint
from smks_core.maya.shapes import MayaShapes
from smks_core.maya.xforms.constants import IDENTITY

from smks_core.maya.rigging.constants import (DEFAULT_SCALE, DEFAULT_AIM_AXIS,
                                              DEFAULT_TRANSFORM_TYPE,
                                              DEFAULT_FK_CONTROLLER)
from smks_core.maya.rigging.create.shape import create_shape
from smks_core.maya.rigging.elements import RigElements
from smks_core.maya.rigging.shapes.presets.config import ShapePreset

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.limbs.maya_limbs.maya_limb_model_manager import (
    MayaLimbModelManager)
from smks_core.pymonk.limbs.maya_limbs.model.model_attribute import (
    ModelAttribute)
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_decorators\
    import unlock_model

from smks_core.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)

from smks_core.pymonk.exceptions import (MultipleChildrenLimbsError,
                                         NoAllSkinSetError,
                                         ExistingGlobalGroupError,
                                         NodeOperationError,
                                         MissingPymelLimbAttributeError,
                                         PymelLimbMultiAttributeError, )
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_properties import (
    item_limb_property, item_root_limb_property)


class NodeOperations:
    ADD = 'add'
    MULT = 'mult'


class AbstractBuilder(MayaLimbModelManager):
    """
    Common maya items creation methods such as:
    - create_locator
    - create_pole_vector
    Every builder should at least inherit from BaseBuilder if it's
    related to a
    PymelLimb
    """

    def __init__(self, model=None, limb_settings=None):
        super().__init__(model=model, limb_settings=limb_settings)
        self._LIMB_TYPE = self.__class__

        # Get every necessary information from given limb_loc
        # self.auto_follow = self.auto_follow.get()

        mc = self.naming_convention
        self.first_controller_name = mc.get_first_controller_name()
        self.second_controller_name = mc.get_second_controller_name()
        self.third_controller_name = mc.get_third_controller_name()

        self.controller_settings = {
            self.first_controller_name : {'color': 'green'},
            self.second_controller_name: {'shape': 'Arrow4'},
            self.third_controller_name : {'shape': 'Fly'}}
        self.controller_names = [self.first_controller_name,
                                 self.second_controller_name,
                                 self.third_controller_name, 'tip', 'up']

        self.base_position = pm.xform(self.model, q=True, ws=True, t=True)

        # self.aim_vector = self.aim_vector.get()
        # self.up_vector = self.up_vector.get()

        self.abs_aim_vector = [abs(_) for _ in self.aim_vector]
        self.abs_up_vector = [abs(_) for _ in self.up_vector]

        # self.direction = self.direction.get()
        # self.up_direction = self.up_direction.get()
        # self.length = self.length.get()

        # from settings
        if hasattr(limb_settings, 'width'):
            self.width = limb_settings.width
        else:
            self.width = None

        self.name_args = {'core_name': self.label, 'side': self.side}

    # protected elements
    system_grp = item_limb_property(Ae.SYSTEM_GRP, None)
    global_rig_root_grp = item_root_limb_property(Ae.RIG_ROOT_GRP, None)
    global_limbs_grp = item_root_limb_property(Ae.LIMBS_GRP, None)
    # global guide groups
    global_guides_grp = item_root_limb_property(Ae.GUIDES_GRP, None)
    guide_helpers_grp = item_root_limb_property(Ae.GUIDE_HELPERS_GRP, None)
    guide_joints_grp = item_root_limb_property(Ae.GUIDE_JOINTS_GRP, None)
    guide_locks_grp = item_root_limb_property(Ae.GUIDE_LOCKS_GRP, None)
    # global mod groups
    global_msh_grp = item_root_limb_property(Ae.MSH_GRP, None)
    # global rig groups
    global_system_grp = item_root_limb_property(Ae.SYSTEM_GRP, None)
    global_skin_grp = item_root_limb_property(Ae.SKIN_GRP, None)
    global_anim_grp = item_root_limb_property(Ae.ANIM_GRP, None)
    # optional set
    all_skin_set = item_root_limb_property(Ae.ALL_SKIN_SET, None)

    @property
    def builder_type(self):
        return self.__class__.__name__

    @property
    def auto_follow(self):
        return self.get_attribute_value(Ae.AUTO_FOLLOW)

    @property
    def aim_vector(self):
        return self.get_attribute_value(Ae.AIM_VECTOR)

    @property
    def aim_vector_attr(self):
        return self.get_attribute(Ae.AIM_VECTOR)

    @property
    def up_vector(self):
        return self.get_attribute_value(Ae.UP_VECTOR)

    @property
    def naming_args(self):
        naming_args = dict(self.name_args)
        naming_args['naming_convention'] = self.naming_convention
        return naming_args

    # @property
    # def root(self):
    #     return self.pymel_limb.root

    # @property
    # def guides(self):
    #     return self.pymel_limb.get_guides()

    # @property
    # def base_guide(self):
    #     return self.pymel_limbs.get_base_guide()

    # @property
    # def split_guides(self):
    #     try:
    #         return self.pymel_limb.get_split_guides()
    #     except MissingPymelLimbAttributeError as e:
    #         return []

    # @property
    # def guide_joints(self):
    #     return self.pymel_limb.get_connected_elements(
    #         Ae.GUIDE_JOINTS)

    @property
    def base_guide_joint(self):
        return self.get_element(Ae.BASE_GUIDE_JOINT)

    @property
    def split_guide_joints(self):
        return [guide_joint for guide_joint in self.guide_joints if
                guide_joint not in (self.base_guide_joint,)]

    @property
    def fly_controller(self):
        return self.root.fk_anims[2]

    @property
    def last_root_controller(self):
        return self.root.fk_anims[-1]

    @property
    def aim_vector_name(self):
        return get_axis_from_vector(self.aim_vector)

    @property
    def abs_aim_vector_name(self):
        return get_axis_from_vector(self.abs_aim_vector)

    @property
    def up_vector_name(self):
        return get_axis_from_vector(self.up_vector)

    @property
    def abs_up_vector_name(self):
        return get_axis_from_vector(self.abs_up_vector)

    @property
    def child(self):
        children = self.children
        if not children:
            return None
        if len(children) > 1:
            raise MultipleChildrenLimbsError(
                f'{self} has more than one child.')
        return children[0]

    @property
    def parent_skin_joints(self):
        return self.parent.skin_joints

    @property
    def parent_controllers(self):
        return self.parent.anims

    @property
    def shape_direction(self):
        return self.aim_vector

    def _get_name(self, item_type, extra_part=''):
        """
        Return a name base on pymel_limbs's naming_convention, side and
        item_type.
        :param item_type: item type that will define the name suffix
        :type item_type: str
        :param extra_part: optional extra string to add to the end of the name
        :type extra_part: str
        :return: naming_convention ready name
        :rtype: str
        """
        LOGGER.debug(f'self.name_args: {self.name_args}')
        kwargs_extra_part = self.name_args.get('extra_part')
        assert kwargs_extra_part is None, (
            f'Clashing extra_part {extra_part} with already existing '
            f'kwargs_extra_part: {kwargs_extra_part}.')

        kwargs_item_type = self.name_args.get('item_type')
        assert kwargs_item_type is None, (
            f'Clashing item_type {item_type} with already existing '
            f'kwargs_item_type: {kwargs_item_type}.')

        name = self.naming_convention.get_name(item_type=item_type,
                                               extra_part=extra_part,
                                               **self.name_args)
        return name

    def _create_node(self, item_type, extra_part='', parent=None,
                     name_override=None, pymonk_type=Ae.SYSTEM_NODES):
        """
        Creates a transform node with the given name and type.
        :param item_type: type of node to create.
        :type item_type: str
        :param extra_part: optional extra string to add to the node name.
        :type extra_part: str
        :param parent: optional parent transform
        :type parent: pm.nt.Transform
        :param name_override: optional name_override to bypass the
        self.name_args.
        :type name_override: None, str
        :param pymonk_type:
        :type pymonk_type: str
        :return: newly created node.
        :rtype:
        """
        if name_override:
            assert isinstance(name_override, str), (f'Expected a name '
                                                    f'override '
                                                   f'of type str, got: '
                                                   f'{type(name_override)}.')
            node_name = name_override
        else:
            node_name = self._get_name(item_type, extra_part)

        if item_type in MayaShapes.get_all_types() and not node_name.endswith(
                'Shape'):
            node_name = f'{node_name}Shape'

        if pm.objExists(node_name):
            raise NameError(f'A node named {node_name} already exists.')
        transform_type = RigElements.transform_type(item_type)
        if transform_type:
            node = pm.createNode(transform_type, n=node_name, parent=parent)
        else:
            if item_type not in ('arcLengthDimension', 'follicle'):
                parent = None
            node = pm.createNode(item_type, n=node_name, parent=parent)
        self.connect_multi_element(node, pymonk_type)
        return node

    # def _create_transform(self, extra_part='', parent=None,
    #                       pymonk_type=Ae.SYSTEM_NODES):
    #     """
    #     Creates a transform node with the given name and type.
    #     :param extra_part: optional extra string to add to the node
    #     name.
    #     :type extra_part: str
    #     :param parent: optional parent transform
    #     :type parent: pm.nt.Transform
    #     :param pymonk_type: PymelLimb pymonk type attribute name to plug new
    #     transform to.
    #     :type pymonk_type: str
    #     :return: newly created transform.
    #     :rtype: pm.nt.Transform
    #     """
    #     item_type = 'transform'
    #     node_name = self._get_name(item_type, extra_part)
    #     if pm.objExists(node_name):
    #         raise NameError(f'A node named {node_name} already exists.')
    #     node = pm.createNode(item_type, n=node_name, parent=parent)
    #     self.pymel_limbs.connect_multi_element(node, pymonk_type)
    #     return node

    def _initialize_joint_from_maya_limb_model(self, joint):
        if not isinstance(joint, pm.nt.Joint):
            raise TypeError(f'Expected an input joint of type {pm.nt.Joint}, '
                            f'got {type(joint)}')
        for attr_name in ('side', 'type', 'otherType'):
            source_attr = self.get_attribute(attr_name)
            destination_attr = pm.PyNode(f'{joint}.{attr_name}')
            destination_attr.set(source_attr.get())

    def _create_joint(
            self, name, parent=None, radius=1.0, matrix=IDENTITY,
            pymonk_type=Ae.SKIN_JOINTS):
        """
        Create a joint named after self.label and self.side
        :param name: extra string to be added to the name after side and
        limb_name
        :type name: str
        :param parent: optional transform parent (optional)
        :type parent: pm.Transform
        :param matrix: optional matrix so the item is created with a specific
        transformation
        :type matrix: list, tuple
        :param pymonk_type: type of PymelLimb element to be connected
        to. Default is Ae.SKIN_JOINTS (optional)
        :type pymonk_type: str
        :return: joint node
        :rtype: pm.nt.Joint
        """
        joint = create_joint(matrix=matrix, extra_part=name, parent=parent,
                             radius=radius, **self.naming_args)
        try:
            if isinstance(parent, pm.nt.Joint):
                pm.connectAttr(parent.scale, joint.inverseScale)
        except Exception as e:
            LOGGER.debug(str(e))
        self._initialize_joint_from_maya_limb_model(joint)
        self.connect_multi_element(joint, pymonk_type)
        return joint

    def _create_joint_shape(
            self, joint, shape_preset=PymonkEnum.DEFAULT_FK_CONTROLLER,
            color=None):
        """
        Create a nurbsCurve shape and add it as shape to given joint
        :param joint:
        :type joint: pm.nt.Joint
        :return:
        :rtype:
        """
        size = joint.radius.get() * PymonkEnum.CONTROLLER_SCALE_RATIO
        shapes = create_shape(
                shape_type=RigElements.shape_type(RigElements.CONTROLLER),
                transform=joint, shape_preset=shape_preset,
                shape_direction=self.shape_direction, scale=(size,) * 3,
                name=joint, line_width=PymonkEnum.CONTROLLER_WIDTH)
        for shape in shapes:
            set_color(shape, color if color else self.color)
        return shapes

    def _create_controller_shape(
            self, transform, shape_preset=PymonkEnum.DEFAULT_FK_CONTROLLER,
            color=None):
        """
        Create a nurbsCurve shape and add it as shape to given transform
        :param transform:
        :type transform: pm.nt.Transform

        """
        shapes = create_shape(
                shape_type=RigElements.shape_type(RigElements.CONTROLLER),
                transform=transform, shape_preset=shape_preset,
                shape_direction=self.aim_vector, name=transform,
                line_width=PymonkEnum.CONTROLLER_WIDTH)
        for shape in shapes:
            set_color(shape, color if color else self.color)
        return shapes

    def _create_circle_anim(self, name, *args, **kwargs):
        kwargs.update({'shape_preset': ShapePreset.CIRCLE})
        anim = self._create_anim(name, *args, **kwargs)
        circle_node = self._create_node(NodeType.MAKE_NURB_CIRCLE,
                                        extra_part=f'{name}_anim')
        pm.connectAttr(circle_node.outputCurve, anim.getShape().create)
        return anim, circle_node

    def _create_locator(
            self, name, parent=None, matrix=IDENTITY,
            pymonk_type=Ae.SYSTEM_NODES):
        """
        Create a locator named after self.label and self.side
        :param name: extra string to be added to the name after side and
        limb_name
        :type name: str
        :param parent: optional transform parent (optional)
        :type parent: pm.Transform
        :param pymonk_type: type of PymelLimb element to be connected
        to. Default is Ae.SYSTEM_NODES (optional)
        :type pymonk_type: str
        :return: transform node
        :rtype: pm.nt.Transform
        """
        locator = create_locator(extra_part=name, parent=parent, matrix=matrix,
                                 **self.naming_args)
        self.connect_multi_element(locator, pymonk_type)
        return locator

    def _create_pole_vector(
            self, name, parent=None, pymonk_type=Ae.SYSTEM_NODES):
        pole_vector = create_pole_vector(extra_part=name, parent=parent,
                                         **self.naming_args)
        self.connect_multi_element(pole_vector, pymonk_type)
        return pole_vector

    def _create_curve(
            self, name, degree=1, periodic=False, pymonk_type=Ae.SYSTEM_NODES,
            **curve_kwargs):
        """
        Create a nurbs curve and connects it in the pymel_limbs's system_nodes
        :param name: name extra part
        :type name: str
        :param periodic: True for closed curve, False for open curve. Default
        is False.
        :type periodic: bool
        :param curve_kwargs:
        :type curve_kwargs:
        :return:
        :rtype:
        """
        curve_name = self.naming_convention.get_name(
                self.name_args.get('core_name'), RigElements.NURBS_CURVE,
                side=self.name_args.get('side'), extra_part=name)
        nurbs_curve = pm.curve(n=curve_name, d=degree, periodic=periodic,
                               **curve_kwargs)
        self.connect_multi_element(nurbs_curve, pymonk_type)
        return nurbs_curve

    def _create_anim(self, name: str,
                     shape_preset: str=DEFAULT_FK_CONTROLLER,
                     scale: tuple=DEFAULT_SCALE,
                     line_width: float=PymonkEnum.CONTROLLER_WIDTH,
                     parent: Transform=None,
                     parent_controller: Transform=None,
                     matrix: list=IDENTITY,
                     transform_type: str=DEFAULT_TRANSFORM_TYPE,
                     shape_direction: tuple=None,
                     pymonk_type: ModelAttribute=Ae.FK_ANIMS,
                     **kwargs):
        """
        Create a locator named after label and side
        :param name: extra string to be added to the name after side and
        limb_name
        :type name: str
        :param shape_direction:
        :type shape_direction: tuple, list
        :param shape_preset: name of the shape preset ('Circle', 'Cube',
        etc...)
        :type shape_preset: str
        :param line_width: thickness of the nurbs lines
        :type line_width: float
        :param parent: optional transform parent (optional)
        :type parent: pm.nt.Transform
        :param matrix: optional transform matrix
        :type matrix: tuple, list
        :param pymonk_type: optional pymonk item type. Default is fk_anims
        :type pymonk_type: str
        :return: transform node
        :rtype: pm.nt.Transform
        """
        self.naming_args.update(kwargs)
        if shape_direction is None:
            shape_direction = self.aim_vector
        controller = create_controller(extra_part=name,
                                       shape_direction=shape_direction,
                                       shape_preset=shape_preset, scale=scale,
                                       parent=parent, matrix=matrix,
                                       line_width=line_width,
                                       transform_type=transform_type,
                                       **self.naming_args)
        assert isinstance(pymonk_type, ModelAttribute), (
            f'Expected a pymonk_type of type ModelAttribute, '
            f'got: {pymonk_type} of type: {type(pymonk_type)}.')
        self.connect_multi_element(controller, pymonk_type)
        pm.select(clear=True)

        # controller tags
        pm.controller(controller)
        if parent_controller:
            pm.controller(controller, parent_controller, parent=True)
            controller_tags = set(
                pm.listConnections(controller, type='controller'))
            for controller_tag in controller_tags:
                self.connect_multi_element(controller_tag, Ae.SYSTEM_NODES)
        controller.rotateOrder.set(k=False, cb=True, lock=False)
        controller.visibility.set(lock=True)
        return controller

    def _create_sys_controller(
            self, name, shape_direction=DEFAULT_AIM_AXIS,
            shape_preset=DEFAULT_FK_CONTROLLER, scale=DEFAULT_SCALE,
            line_width=PymonkEnum.CONTROLLER_WIDTH, parent=None,
            matrix=IDENTITY, transform_type=DEFAULT_TRANSFORM_TYPE,
            pymonk_type=Ae.FK_ANIMS, **kwargs):
        """
        Create a locator named after label and side
        :param name: extra string to be added to the name after side and
        limb_name
        :type name: str
        :param shape_direction:
        :type shape_direction: tuple, list
        :param shape_preset: name of the shape preset ('Circle', 'Cube',
        etc...)
        :type shape_preset: str
        :param line_width: thickness of the nurbs lines
        :type line_width: float
        :param parent: optional transform parent (optional)
        :type parent: pm.nt.Transform
        :param matrix: optional transform matrix
        :type matrix: tuple, list
        :param pymonk_type: optional pymonk item type. Default is fk_anims
        :type pymonk_type: str
        :return: transform node
        :rtype: pm.nt.Transform
        """
        self.naming_args.update(kwargs)
        controller = create_sys_controller(extra_part=name,
                                           shape_direction=shape_direction,
                                           shape_preset=shape_preset,
                                           scale=scale, parent=parent,
                                           matrix=matrix,
                                           line_width=line_width,
                                           transform_type=transform_type,
                                           **self.naming_args)
        assert isinstance(pymonk_type, ModelAttribute), (
            f'Expected a pymonk_type of type ModelAttribute, '
            f'got: {pymonk_type} of type: {type(pymonk_type)}.')
        self.connect_multi_element(controller, pymonk_type)
        pm.select(clear=True)

        # controller tags
        # pm.controller(controller)
        # if parent_controller:
        #     pm.controller(controller, parent_controller, parent=True)
        #     controller_tags = set(pm.listConnections(controller,
        #                                              type='controller'))
        #     for controller_tag in controller_tags:
        #         self.connect_multi_element(controller_tag, Ae.SYSTEM_NODES)
        controller.rotateOrder.set(k=False, cb=True, lock=False)
        # controller.visibility.set(lock=True)
        return controller

    def _create_preset_curve(
            self, name, shape_direction=DEFAULT_AIM_AXIS,
            shape_preset=DEFAULT_FK_CONTROLLER, parent=None, matrix=IDENTITY,
            pymonk_type=Ae.SYSTEM_NODES, **kwargs):
        """
        Create a locator named after self.label and self.side
        :param name: extra string to be added to the name after side and
        limb_name
        :type name: str
        :param shape_direction:
        :type shape_direction: tuple, list
        :param shape_preset: name of the shape preset ('Circle', 'Cube',
        etc...)
        :type shape_preset: str
        :param parent: optional transform parent (optional)
        :type parent: pm.nt.Transform
        :param matrix: optional transform matrix
        :type matrix: tuple, list
        :param pymonk_type:
        :type pymonk_type:
        :return: transform node
        :rtype: pm.nt.Transform
        """
        self.naming_args.update(kwargs)
        preset_curve = create_preset_curve(extra_part=name,
                                           shape_direction=shape_direction,
                                           shape_preset=shape_preset,
                                           parent=parent, matrix=matrix,
                                           **self.naming_args)
        self.connect_multi_element(preset_curve, pymonk_type)
        pm.select(clear=True)
        return preset_curve

    def _create_global_group(
            self, name, extra_part=None, parent=None,
            pymonk_type=Ae.GLOBAL_GROUPS):
        """
        Create a single group that does not automatically hold the
        limbs name
        :param name: core name of the new group
        :type name: str
        :param extra_part:
        :type extra_part: str
        :param pymonk_type: type of RootPymelLimb element to be connected
        to. Default is Ae.SYSTEM_NODES (optional)
        :type pymonk_type: str
        :return: new group
        :rtype: pm.nt.Transform
        """
        # group_name = self._get_name(name, 'group')
        group_name = self.naming_convention.get_name(core_name=name,
                item_type='group', extra_part=extra_part)
        global_group = None
        try:
            global_group = pm.PyNode(group_name)
            raise ExistingGlobalGroupError(
                f'A node named {group_name} already '
                f'exists: {global_group} '
                f'({type(global_group)}).')
        except pm.MayaNodeError:
            global_group = pm.createNode('transform', n=group_name,
                                         parent=parent)
        except ExistingGlobalGroupError as e:
            LOGGER.warning(str(e))
        except Exception:
            raise
        LOGGER.debug(f'global_group: {global_group}')
        self.root.connect_multi_element(global_group, pymonk_type)
        return global_group

    def _create_group(
            self, name, parent=None, name_override=None,
            pymonk_type=Ae.SYSTEM_NODES):
        """
        Create a group named after self.side and self.label with given
        name as extra_part string.
        :param name: name of the group. This string will be added after the
        side and limb_name, but before group suffix.
        :type name: str
        :param pymonk_type: type of RootPymelLimb element to be connected
        to. Default is Ae.SYSTEM_NODES (optional)
        :type pymonk_type: str
        :param parent: optional parent transform
        :type parent: pm.nt.Transform
        :param name_override: optional name_override to bypass the
        self.name_args.
        :type name_override: None, str
        :return: transform node
        :rtype: pm.nt.Transform
        """
        new_group = self._create_node(item_type='group', extra_part=name,
                                      parent=parent,
                                      name_override=name_override,
                                      pymonk_type=pymonk_type)
        return new_group

    def _create_null(
            self, name, parent=None, matrix=IDENTITY,
            pymonk_type=Ae.SYSTEM_NODES):
        """
        Create a null named after self.side and self.label with given
        name as extra_part string.
        :param name: name of the group. This string will be added after the
        side and limb_name, but before group suffix.
        :type name: str
        :param pymonk_type: type of RootPymelLimb element to be connected
        to. Default is Ae.SYSTEM_NODES (optional)
        :type pymonk_type: str
        :param parent: optional parent transform
        :type parent: pm.nt.Transform
        :return: transform node
        :rtype: pm.nt.Transform
        """
        new_null = self._create_node(item_type='null', extra_part=name,
                                     parent=parent, pymonk_type=pymonk_type)
        pm.xform(new_null, ws=True, matrix=matrix)
        return new_null

    def _create_anim_type_set(
            self, attr_name, pymonk_type=Ae.ANIM_SETS):
        """
        Create a selection set based on given pymonk_type
        :param pymonk_type: PymelLimb multi attribute name
        :type pymonk_type: str
        """
        ind = Indent(0)
        core_name = self.label
        side = self.name_args.get('side')
        name = self.naming_convention.get_name(core_name, NodeType.SET,
                                               side=side, extra_part=attr_name)
        anims = self.get_elements(attr_name)
        anim_set = pm.sets(anims, n=name)
        self.connect_multi_element(anim_set, pymonk_type)
        return anim_set

    def _create_protected_group(self, name, parent=None, lock=False):
        group_name = self.naming_convention.get_name(core_name=name,
                                                     item_type='group',
                                                     extra_part=None)
        protected_grp = pm.createNode(NodeType.TRANSFORM, n=group_name,
                                      parent=parent)
        self.root.connect_multi_element(protected_grp, Ae.PROTECTED_ELEMENTS)
        if lock:
            pm.lockNode(protected_grp, lock=lock)
        return protected_grp

    def _init_global_rig_root_grp(self, core_name='rig_root'):
        rig_root_grp_name = self.naming_convention.get_name(
            core_name=core_name, item_type='group', extra_part=None)
        if not pm.objExists(rig_root_grp_name):
            self.global_rig_root_grp = self._create_protected_group(core_name,
                                                                    parent=None)
        elif pm.objExists(rig_root_grp_name) and not self.global_rig_root_grp:
            self.global_rig_root_grp = pm.PyNode(rig_root_grp_name)
        assert pm.objExists(self.global_rig_root_grp), (
            f'Expected an existing global_rig_root_grp, got: '
            f'{self.global_rig_root_grp}.')
        LOGGER.info(f'self.global_rig_root_grp: {self.global_rig_root_grp}')

    def _init_limbs_grp(self, core_name='limbs'):
        limbs_grp_name = self.naming_convention.get_name(core_name=core_name,
                                                         item_type='group',
                                                         extra_part=None)
        if not pm.objExists(limbs_grp_name):
            self.global_limbs_grp = self._create_protected_group(core_name,
                    parent=self.global_rig_root_grp)
        elif pm.objExists(limbs_grp_name) and not self.global_limbs_grp:
            self.global_limbs_grp = pm.PyNode(limbs_grp_name)
        assert pm.objExists(self.global_limbs_grp), (
            f'Expected an existing limbs_grp,'
            f' got: {self.global_limbs_grp}.')
        LOGGER.info(f'self.global_limbs_grp: {self.global_limbs_grp}')

    @unlock_model
    def parent_model_to_limbs_grp(self):
        """
        Parent root model as a child of limb_grp
        """
        assert self.is_root, (
            f'Invalid call to parent_root_model() method for '
            f'non root limb {self}.')
        LOGGER.info(
            f'Parenting model {self.model} to {self.global_limbs_grp}...')
        pm.parent(self.model, self.global_limbs_grp)
        new_parent = self.model.getParent()
        LOGGER.info(f'{self.model}\'s new_parent: {new_parent}')
        assert new_parent == self.global_limbs_grp, (
            f'Expected {self.global_limbs_grp} to '
            f'be parent, got: {new_parent}.')

    def _init_global_msh_grp(self):
        if not self.global_msh_grp:
            self.global_msh_grp = self._create_global_group('msh',
                    parent=self.global_rig_root_grp,
                    pymonk_type=Ae.GLOBAL_MOD_GRPS)  # pm.lockNode(
            # self.global_msh_grp, lock=True)
        msh_grp = self.global_msh_grp
        rig_root_grp = self.global_rig_root_grp
        if not msh_grp.getParent() == rig_root_grp:
            pm.parent(msh_grp, rig_root_grp)
        LOGGER.info(f'self.global_msh_grp: {self.global_msh_grp}')

    def _init_global_system_grp(self):
        if not self.global_system_grp:
            self.global_system_grp = self._create_global_group('system',
                    parent=self.global_rig_root_grp)
            pm.hide(
                self.global_system_grp)  # pm.lockNode(
            # self.global_system_grp, lock=True)
        LOGGER.info(f'self.global_system_grp: {self.global_system_grp}')

    def _init_global_skin_grp(self):
        if not self.global_skin_grp:
            self.global_skin_grp = self._create_global_group('skin',
                    parent=self.global_system_grp)  # pm.lockNode(
            # self.global_skin_grp, lock=True)

    def _init_global_anim_grp(self):
        if not self.global_anim_grp:
            self.global_anim_grp = self._create_global_group('anim',
                    parent=self.global_rig_root_grp)  # pm.lockNode(
            # self.global_anim_grp, lock=True)

    def _init_attributes(self):
        self.add_attribute(Ae.IK)

    def _init_global_guide_groups(self):
        """
        Create and connect (if not already) msh_grp, anim_grp, system_grp and
        skin_grp to root_limb.
        :return:
        :rtype:
        """
        pass

    def _init_global_mod_groups(self):
        """
        Create and connect (if not already) msh_grp, anim_grp, system_grp and
        skin_grp to root_limb.
        :return:
        :rtype:
        """
        self._init_global_msh_grp()

    def _init_global_rig_groups(self):
        self._init_global_anim_grp()
        self._init_global_system_grp()
        self._init_global_skin_grp()

    def _update_all_skin_set(self, geometries):
        all_skin_set = self.all_skin_set
        LOGGER.info(f'all_skin_set: {all_skin_set}')
        if all_skin_set is None:
            raise NoAllSkinSetError(f'Expected a limb_anim_set, got: '
                                    f'{all_skin_set}')
        pm.sets(all_skin_set, addElement=geometries)

    def _add_geometries_to_skin_set(self, geometries):
        """
        Create all_skin_set or update it's content.
        """
        try:
            self._update_all_skin_set(geometries)
        except (MissingPymelLimbAttributeError, NoAllSkinSetError) as e:
            LOGGER.debug(str(e))
            all_skin_set_name = self.naming_convention.get_name('all_skin',
                                                                'set')
            self.all_skin_set = pm.sets(geometries, n=all_skin_set_name)

    @staticmethod
    def _connect_attr(source_attr, destination_attr):
        """
        Perform a maya connectAttr function even though the destination
        attribute's lock state is True
        :param source_attr:
        :param destination_attr:
        :return: None
        """
        lock = destination_attr.get(lock=True)
        if lock:
            LOGGER.info(f'Unlocking destination_attr: {destination_attr} for '
                        'connection...')
            destination_attr.set(lock=False)
        pm.connectAttr(source_attr, destination_attr)
        if lock:
            LOGGER.info(f'Re-locking destination_attr: {destination_attr}.')
            destination_attr.set(lock=lock)

    @staticmethod
    def _get_operation_name(operation):
        if operation.startswith('+'):
            return NodeOperations.ADD
        elif operation.startswith('*'):
            return NodeOperations.MULT
        else:
            raise NodeOperationError(f'Expected + or * operation, got '
                                     f'{operation}.')

    @staticmethod
    def _get_operation_value(operation):
        offset_string = operation[1:]
        LOGGER.info(f'offset_string: {offset_string}')
        return float(offset_string) if offset_string else None

    @staticmethod
    def _lock_item_xforms(item):
        xform_attrs = list(XFORM_ATTRIBUTES)
        xform_attrs.append('v')
        lock_attributes([f'{item}.{a}' for a in xform_attrs], lock=True)

    @staticmethod
    def _unlock_item_xforms(item):
        xform_attrs = list(XFORM_ATTRIBUTES)
        xform_attrs.append('v')
        lock_attributes([f'{item}.{a}' for a in xform_attrs], lock=False)

    @staticmethod
    def _parent_transforms(child, parent, unlock=False):
        """
        Parent Maya transforms nodes.
        Set unlock to True to unlock the child before parenting nodes.
        :param child: (pm.nt.Transform, pm.nt.Joint)
        :param parent: (pm.nt.Transform, pm.nt.Joint)
        :param unlock: (bool)
        """
        LOGGER.info(f'child: {child}')
        lock = pm.lockNode(child, q=True, lock=True)[0]
        assert isinstance(lock, bool), f'Expected a boolean value, got: {lock}'
        if lock and unlock:
            pm.lockNode(child, lock=False)
        pm.parent(child, parent)
        if lock:
            LOGGER.info(f'lock: {lock}')
            pm.lockNode(child, lock=lock)

    def _matrix_constraint(self, *args, **kwargs):
        node_tuples = matrix_constraint(*args, **kwargs)
        for node_tuple in node_tuples:
            for node in node_tuple:
                self.connect_multi_element(node, Ae.SYSTEM_NODES)

    def _add_two_attributes(self, attribute1, attribute2, extra_part):
        """
        Create an addDoubleLinear node and connects the two given attributes as
        inputs, then returns the output result attribute.
        :param attribute1: first attribute to multiply
        :type attribute1: pm.Attribute
        :param attribute2: second attribute to multiply
        :type attribute2: pm.Attribute
        :param extra_part: name string to identify the node
        :type extra_part: str
        :return: addDoubleLinear output attribute
        :rtype: pm.Attribute
        """
        add = self._create_node('addDoubleLinear', extra_part)
        pm.connectAttr(attribute1, add.input1)
        pm.connectAttr(attribute2, add.input2)
        return add.output

    def _operate_two_attributes(
            self, attribute1, attribute2, extra_part, operation='+'):
        """
        Create a multDoubleLinear node and connects the two given attributes as
        inputs, then returns the output result attribute.
        :param attribute1: first attribute to multiply
        :type attribute1: pm.Attribute
        :param attribute2: second attribute to multiply
        :type attribute2: pm.Attribute
        :param extra_part: name string to identify the node
        :type extra_part: str
        :param operation:
        :type operation: str
        :return: multDoubleLinear output attribute
        :rtype: pm.Attribute
        """
        operation_name = self._get_operation_name(operation)
        operation_value = self._get_operation_value(operation)

        node_type = f'{operation_name}DoubleLinear'
        operator_node = self._create_node(node_type, extra_part)
        pm.connectAttr(attribute1, operator_node.input1)
        if operation_value:
            offset_operator_node = self._create_node(node_type,
                                                     f'{extra_part}_offset')
            pm.connectAttr(attribute2, offset_operator_node.input1)
            LOGGER.info('Setting offset_value...')
            offset_operator_node.input2.set(float(operation_value))
            pm.connectAttr(offset_operator_node.output, operator_node.input2)
        else:
            pm.connectAttr(attribute2, operator_node.input2)
        return operator_node.output

    def _get_first_anim_parent(self):
        """
        Return the best suitable parent for base controller
        :return: best suitable parent for base controller
        :rtype: pm.nt.Transform
        """
        if self.is_root:
            return self.global_anim_grp

        parent = self.parent
        if not parent.anims:
            return self.global_anim_grp
        else:
            best_fk_parent = parent.best_fk_anim_parent
            if best_fk_parent:
                return best_fk_parent
        return self.fly_controller

    def _get_negated_attr(self, attr_to_negate):
        """
        Return an attribute which value is equal to: -1 * attr_to_negate.
        :param attr_to_negate: numeric attribute which value you wish to value
        negated.
        :type attr_to_negate: pm.Attribute
        :return: new node output attribute which value is equal to -1 * given
        attr_to_negate
        :rtype: pm.Attribute
        """
        negate_mdl = self._create_node('multDoubleLinear',
                                       extra_part=f'{attr_to_negate}_negate')
        pm.connectAttr(attr_to_negate, negate_mdl.input1)
        negate_mdl.input2.set(-1)
        return negate_mdl.output

    def _unparent_connected_child_pymel_limbs(self, connected_elements):
        connected_node = connected_elements[-1]
        children = pm.listRelatives(connected_node)
        for child in children:
            if pm.hasAttr(child, Ae.LIMB_PART_TYPE):
                connections = pm.listConnections(
                        f'{child}.{Ae.LIMB_PART_TYPE}', s=True)
                if connections:
                    child_limb = connections[0]
                    if child_limb != self:
                        pm.parent(child, w=True)

    def delete_attr(self, attribute_name):
        """
        delete given attribute
        :param attribute_name: attribute name
        :type attribute_name: str
        """
        # attribute = pm.PyNode(f'{self.model}.{attribute_name}')
        attribute = self.get_full_attribute_name(attribute_name)
        # system_grp = self.root.get_element(Ae.SYSTEM_GRP)
        system_grp = self.get_element_name(Ae.SYSTEM_GRP)
        if cmds.objExists(attribute):
            # connected_elements = self.get_elements(attribute_name)
            connected_elements = self.get_elements_name(attribute_name)
            if connected_elements:
                self._unparent_connected_child_pymel_limbs(connected_elements)

            indices = cmds.getAttr(attribute, mi=True)
            if indices:
                for i, index in enumerate(indices):
                    connections = cmds.listConnections(f'{attribute}[{i}]')
                    if connections:
                        connected_nodes = cmds.listConnections(connections)
                        if isinstance(connected_nodes, (list, tuple)):
                            if system_grp in connected_nodes:
                                connected_nodes.pop(
                                        connected_nodes.index(system_grp))
                                cmds.delete(connected_nodes)
                            elif connected_nodes == system_grp:
                                continue
            # model_attr = self.get_attribute(attribute_name)
            # model_attr.set(lock=False)
            # self.model.deleteAttr(attribute_name)
            cmds.setAttr(attribute, lock=False)
            cmds.deleteAttr(attribute)

    @unlock_model
    def delete_simple_attr(self, attribute_name: str):
        """
        reset an attribute from a limbs loc. Deletes all the connections and
        reset the list
        Args:
            attribute_name:
        """
        self.delete_attr(attribute_name)

    def _delete_attribute(self, attribute_name):
        """
        Delete a pymel attribute.
        Args:
            attribute_name:

        Returns:

        """
        attr = self.get_full_attribute_name(attribute_name)
        if not cmds.objExists(attr):
            return
        is_multi = cmds.addAttr(attr, q=True, multi=True)
        if attribute_name in Ae.DELETABLE_ATTRIBUTES:
            self.delete_simple_attr(attribute_name)
        if not is_multi:
            raise PymelLimbMultiAttributeError(
                    f'Only attributes of type multi should be deleted. '
                    f'{attribute_name} should be skipped.')

    def delete_limb_elements(self, attribute_name):
        """
        Delete limbs elements connected to an attribute with given
        attribute_name
        :param attribute_name: name of the attribute to delete connections from
        :type attribute_name: str
        :raises:
            PymelLimbMultiAttributeError: if the attribute is not multi.
        """
        LOGGER.info(f'Deleting limb_elements from attribute_name: '
                    f'{attribute_name}')
        attr = self.get_full_attribute_name(attribute_name)
        LOGGER.info(f'attr: {attr}')

        # elements = self.get_elements(attribute_name)
        elements_names = self.get_elements_name(attribute_name)
        LOGGER.info(f'elements_names: {elements_names}')

        LOGGER.info(f'Delete the attribute {attribute_name}.')
        self._delete_attribute(attribute_name)

        if not elements_names:
            return 0
        elements_amount = len(elements_names)
        for element in elements_names:
            relatives = cmds.listRelatives(element, children=True,
                                           fullPath=True)
            if relatives:
                for relative in relatives:
                    if is_referenced(relative):
                        try:
                            cmds.parent(relative, world=True)
                        except Exception as e:
                            LOGGER.warning(str(e))
        cmds.delete(elements_names)
        self.reset_multi_attr(attribute_name)
        return elements_amount

    def connect_multi_element(self, element, attribute_model,
                              element_plug_attribute_name=Ae.LIMB_PART_TYPE):
        if attribute_model != Ae.PROTECTED_ELEMENTS:
            if element_plug_attribute_name == Ae.LIMB_PART_TYPE:
                assert attribute_model in self._valid_attributes, (
                    f'Connecting elements to the multi attribute: '
                    f'{attribute_model} might compromise the limb\'s unbuild '
                    f'function. Please add {attribute_model} to the '
                    f'self._valid_attributes property first.')
        self._connect_element(element, attribute_model,
                              element_plug_attribute_name, multi=True)

    def delete(self):
        for attribute_name in self._DELETE_ATTRIBUTES:
            try:
                # elements = self.get_elements(attribute_name)
                self.delete_limb_elements(attribute_name)
            except (MissingPymelLimbAttributeError,
                    PymelLimbMultiAttributeError) as e:
                continue

    def set_limbs_mode(self):
        self.hide_items(self.global_guides_grp, self.global_system_grp,
                         self.global_anim_grp)
        self.show_items(self.global_limbs_grp)

    def _check_root_model_parent(self, sign=''):
        root_model_parent = self.root.model.getParent()
        assert root_model_parent == self.global_limbs_grp, (
            f'{sign}Expected {self.global_limbs_grp} to be '
            f'{self.root.model}\'s '
            f'parent, got: {root_model_parent}.')  # LOGGER.info(
        # f'self.root_model.parent: {root_model_parent}.')

    def _offset_item_along_axis(
            self, item, local_axis, offset_value, offset_blend_attr=None):
        """
        offset given item along its local axis
        Args:
            item:
            local_axis:
            offset_value:
            offset_blend_attr:

        Returns:

        """

        # up_axis = get_closest_axis(self.model, ignore_axis=self.aim_vector,
        #                            target_world_axis=self.up_vector)

        offset = [a * offset_value for a in local_axis]
        pm.move(*offset, item, objectSpace=True, relative=True)
        if offset_blend_attr:
            blend_md = self._create_node(NodeType.MULTIPLY_DIVIDE,
                                         extra_part=f'{item}_offset_blend')
            blend_md.input1.set(offset)
            pm.connectAttr(offset_blend_attr, blend_md.input2X)
            pm.connectAttr(offset_blend_attr, blend_md.input2Y)
            pm.connectAttr(offset_blend_attr, blend_md.input2Z)

    @staticmethod
    def _hide_item(item):
        if not item:
            LOGGER.warning(f'{item} does not exist.')
            return
        item.v.set(False)

    @staticmethod
    def _show_item(item):
        if not item:
            LOGGER.warning(f'{item} does not exist.')
            return
        item.v.set(True)

    @classmethod
    def hide_items(cls, *items):
        for item in items:
            cls._hide_item(item)

    @classmethod
    def show_items(cls, *items):
        for item in items:
            cls._show_item(item)

    def _get_dv(self, operation):
        if operation.startswith('+'):
            return 0
        elif operation.startswith('*'):
            factor = self._get_operation_value(operation)
            if factor:
                return 1 / factor
            return 1
        else:
            raise NodeOperationError(f'Expected + or * as an operator, got '
                                     f'{operation[0]}')

    @staticmethod
    def _get_has_min_value(operation):
        if operation.startswith('+'):
            return False
        elif operation.startswith('*'):
            return True
        else:
            raise NodeOperationError(f'Expected + or * as an operator, got '
                                     f'{operation[0]}')

    def _add_clone_attrs(self, pymel_limb_attr, operation='+'):
        """
        Duplicate given pymel_limb_attr both onto self.anim_offset_grp and
        self.system_grp.
        original pymel_limb_attr and anim_offset_attr's values are then
        connected to an addDoubleLinear node to sum up their values and then
        connected into the system_grp_attr
        :param pymel_limb_attr: PymelLimb attribute to clone and connect.
        :type pymel_limb_attr: pm.Attribute
        :param operation: add or mult depending on the desired operation.
        :type operation: str
        :return: system_grp_attr
        :rtype: pm.Attribute
        """
        ind = Indent(0)
        LOGGER.info(f'{ind.nt(1)}pymel_limb_attr: {pymel_limb_attr}')
        ln = pymel_limb_attr.attrName()

        dv = self._get_dv(operation)
        kwargs_override = {
            'hasMinValue': self._get_has_min_value(operation),
            'hasMaxValue': False, 'dv': dv}

        anim_offset_attr = duplicate_attribute(pymel_limb_attr,
                                               self.anim_offset_grp, prefix='',
                                               kwargs_override=kwargs_override)
        anim_offset_attr.set(dv)
        system_grp_attr = duplicate_attribute(pymel_limb_attr, self.system_grp,
                                              prefix='')
        LOGGER.info(f'{ind.nt(1)}anim_offset_attr: {anim_offset_attr}')
        LOGGER.info(f'{ind.nt(1)}system_grp_attr: {system_grp_attr}')

        output_attr = self._operate_two_attributes(pymel_limb_attr,
                                                   anim_offset_attr, ln,
                                                   operation=operation)
        pm.connectAttr(output_attr, system_grp_attr)
        return system_grp_attr

    def _remap_attr(self, input_attr, in_min, in_max, out_min, out_max):
        rv = self._create_node(NodeType.REMAP_VALUE)
        input_attr.connect(rv.inputValue)
        rv.inputMin.set(in_min)
        rv.inputMax.set(in_max)
        rv.outputMin.set(out_min)
        rv.outputMax.set(out_max)
        return rv.outValue

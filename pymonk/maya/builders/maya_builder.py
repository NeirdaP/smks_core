from typing import Union, List, Optional, Tuple

import pymel.core as pm
from pymel.core import Attribute, PyNode
from pymel.core.nodetypes import Transform, ObjectSet, Joint, Shape

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.enums import RiggingNodeType
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.attributes.set.pymel import hide_item
from smks_core.pymonk.builder import Builder
from smks_core.pymonk.maya.limb_hierarchy_tools import (get_children_limbs,
                                                        get_parent_limb)
from smks_core.pymonk.maya.limb_tools import (get_limb_followers,
                                              get_limb_leader, get_mirror_limb)
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_naming_manager import (
    MayaLimbNamingManager)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)

from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.maya_limbs.maya_limb_hierarchy_tools import (
    recursively_get_root_limb)
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb

from smks_core.python.math_tools import get_axis_from_vector
from smks_core.maya.constraints.tools.pymel import matrix_constraint
from smks_core.maya.display import set_color
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.nodes.create.dag import (create_controller,
                                             create_sys_controller,
                                             create_preset_curve, create_shape)
from smks_core.maya.create.pole_vector import create_pole_vector
from smks_core.maya.create.locator import create_locator
from smks_core.maya.nodes.xforms.pymel import create_joint
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.maya.nodes.xforms.constants import MAYA_IDENTITY

from smks_core.maya.rigging.constants import (DEFAULT_SCALE, DEFAULT_AIM_AXIS,
                                              DEFAULT_TRANSFORM_TYPE,
                                              DEFAULT_FK_CONTROLLER)
from smks_core.maya.nodes.create.elements import RigElement
from smks_core.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.python.math_enums import Operation

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.maya.limb_attributes import LimbAttribute

from smks_core.pymonk.exceptions.builders import (NoAllSkinSetError,
                                                  ExistingGlobalGroupError)
from smks_core.pymonk.exceptions import PymonkException
from smks_core.pymonk.exceptions.limbs.limb import MultipleChildrenLimbsError
from smks_core.pymonk.exceptions.limb_models import (
    MissingLimbModelAttributeError)

from smks_core.python.object_types import check_type


class MayaBuilder(Builder):
    """
    Common maya items creation methods such as:
    - create_locator
    - create_pole_vector
    Every builder should at least inherit from BaseBuilder if it's
    related to a
    PymelLimb
    """

    @staticmethod
    def get_best_fk_anim_parent(limb) -> Transform:
        """
        Returns:
            children_anim_anchor null if any, or the last fk controller.
        """
        children_anim_anchor = limb.children_anim_anchor
        if children_anim_anchor:
            return children_anim_anchor
        return limb.fk_anims[-1]

    @staticmethod
    def _limb_is_valid_for_mirror(limb: MayaLimb,
                                  from_side: PymonkEnum.LEFT) -> bool:
        LOGGER.info(f'from_side: {from_side}')
        valid = limb.is_sided and limb.side == from_side
        if not valid:
            LOGGER.info(f'Limb {limb} is not valid for mirror.')
        return valid

    def __init__(self, limb: MayaLimb):
        super().__init__(limb)
        check_type(limb, MayaLimb)
        self.allowed_elements.update({LimbAttribute.PROTECTED_ELEMENTS,
                                      LimbAttribute.SYSTEM_NODES,
                                      LimbAttribute.FOLLOWERS,
                                      LimbAttribute.SKIN_JOINTS,
                                      LimbAttribute.FK_ANIMS})
        self._parent = None
        self._root = None

        self._limbs_grp = None
        self._rig_root_grp = None

        # Get every necessary information from given limb_loc
        # self.auto_follow = self.auto_follow.get()

        if not self.limb:
            raise RuntimeError(f'Expected self.limb, got: {self.limb}')

        nc = self.convention
        self.first_controller_name = nc.get_first_controller_name()
        self.second_controller_name = nc.get_second_controller_name()
        self.third_controller_name = nc.get_third_controller_name()

        self.controller_settings = {
            self.first_controller_name : {'color': 'green'},
            self.second_controller_name: {'shape': 'Arrow4'},
            self.third_controller_name : {'shape': 'Fly'}}
        self.controller_names = [self.first_controller_name,
                                 self.second_controller_name,
                                 self.third_controller_name, 'tip', 'up']

        self.base_position = pm.xform(self.limb.model, q=True, ws=True, t=True)

        # from settings
        limb_settings = limb.settings
        if hasattr(limb_settings, 'width'):
            self.width = limb_settings.width
        else:
            self.width = None

        self.naming.core_name = self.unique_label
        self.naming.side = self.side

    @property
    def limb(self) -> MayaLimb:
        return self._limb

    @property
    def model(self) -> MayaLimbModel:
        return self.limb.model

    #       ___  __  ___  __   __   __
    # \  / |__  /  `  |  /  \ |__) /__`
    #  \/  |___ \__,  |  \__/ |  \ .__/
    @property
    def up_vector(self):
        return self.limb.up_vector

    @property
    def up_vector_name(self):
        return get_axis_from_vector(self.limb.up_vector)

    @property
    def abs_up_vector_name(self):
        return get_axis_from_vector(self.limb.abs_up_vector)

    @property
    def aim_vector(self):
        return self.limb.aim_vector

    @property
    def aim_vector_name(self):
        return self.limb.aim_vector_name

    @property
    def abs_aim_vector_name(self):
        return self.limb.abs_aim_vector_name

    @property
    def sections(self):
        return self.limb.sections

    @property
    def unique_label(self):
        return self.limb.unique_label

    @property
    def shape_direction(self):
        return self.limb.aim_vector

    @property
    def rig_root_grp(self):
        if self._rig_root_grp is None:
            self._rig_root_grp = self.root.rig_root_grp
        return self._rig_root_grp

    @property
    def limbs_grp(self) -> Transform:
        if self._limbs_grp is None:
            self._limbs_grp = self.root.limbs_grp
        return self._limbs_grp

    @property
    def root_system_grp(self):
        return self.root.system_grp

    @property
    def root_msh_grp(self):
        return self.root.msh_grp

    @property
    def limb_system_grp(self):
        return self.limb.system_grp

    @property
    def limb_msh_grp(self):
        return self.limb.msh_grp

    #         ___  __        __   __
    # |__| | |__  |__)  /\  |__) /  ` |__| \ /
    # |  | | |___ |  \ /~~\ |  \ \__, |  |  |
    @property
    def parent(self) -> MayaLimb:
        if self._parent is None:
            # self._parent = recursively_get_root_limb(self.limb)
            self._parent = get_parent_limb(self.limb)
        return self._parent

    @property
    def root(self) -> MayaRootLimb:
        if self._root is None:
            self._root = recursively_get_root_limb(self.limb)
        return self._root

    @property
    def child(self):
        # children = self.limb.children
        children = get_children_limbs(self.limb)
        if not children:
            return None
        if len(children) > 1:
            raise MultipleChildrenLimbsError(
                    f'{self} has more than one child.')
        return children[0]

    @property
    def leader(self):
        return get_limb_leader(self.limb)

    @property
    def followers(self):
        return get_limb_followers(self.limb)

    @property
    def mirror_limb(self):
        return get_mirror_limb(self.root, self.limb)

    @property
    def display_anim(self) -> Transform:
        """Return position_anim"""
        return self.root.fk_anims[0]

    @property
    def tip_guide(self):
        return self.limb.tip_guide

    @property
    def radius(self):
        return self.limb.radius

    @property
    def system_msh(self):
        return self.limb.system_msh

    @property
    def naming(self) -> MayaLimbNamingManager:
        if self._naming is None:
            self._naming = MayaLimbNamingManager(self.limb)
        return self._naming

    @property
    def anim_offset_grp(self):
        return self.limb.anim_offset_grp

    @property
    def all_skin_set(self):
        return self.limb.all_skin_set

    @all_skin_set.setter
    def all_skin_set(self, all_skin_set: ObjectSet):
        self.connect_single(all_skin_set, LimbAttribute.ALL_SKIN_SET)

    def get_name(self, item_type: Union[MayaNodeType, str],
                 core_name: str=None, side: str=None,
                 extra_part: str=None) -> str:
        """
        Args:
            core_name
            item_type: item type that will define the name suffix
            side
            extra_part: optional extra string to add to the end of the name

        Returns:
            Name based on limb's naming_convention, side and item_type.
        """
        if core_name is None:
            core_name = self.naming.core_name

        if side is None:
            side = self.naming.side

        if extra_part is None:
            extra_part = self.naming.extra_part

        name = self.convention.get_name(core_name, item_type, side=side,
                                        extra_part=extra_part)
        return name

    def connect_multi(self, element, attribute_model, plug_name=None):
        check_type(attribute_model, CustomAttribute)
        if not attribute_model in self.allowed_elements:
            raise AttributeError(f'{attribute_model} is not in '
                                 f'allowed_elements: {self.allowed_elements}.')
        return self.limb.elements.connect.multi(element, attribute_model,
                                                plug_name)

    def connect_single(self, element, attribute_model, plug_name=None):
        if plug_name is None:
            plug_name = LimbAttribute.LIMB_PART_LABEL
        return self.limb.elements.connect.single(element, attribute_model,
                                                 plug_name)

    def _create_node(
            self, item_type: str, extra_part: str=None, parent: Transform=None,
            name_override: str=None,
            pymonk_type: CustomAttribute=None) -> PyNode:
        """
        Creates a transform node with the given name and type.
        Args:
            item_type: type of node to create.
            extra_part: extra string to add to the node name (optional).
            parent: parent transform (optional).
            name_override: name_override to bypass the name_args (optional).
            pymonk_type: Pymonk CustomAttribute to connect the node to.

        Returns:
            Newly created node.
        """
        if pymonk_type is None:
            pymonk_type = LimbAttribute.SYSTEM_NODES
        if name_override:
            assert isinstance(name_override, str), (f'Expected a name '
                                                    f'override '
                                                   f'of type str, got: '
                                                   f'{type(name_override)}.')
            node_name = name_override
        else:
            node_name = self.get_name(item_type, extra_part=extra_part)

        if item_type in MayaShape.get_all_types() and not node_name.endswith(
                'Shape'):
            node_name = f'{node_name}Shape'

        if pm.objExists(node_name):
            raise NameError(f'A node named {node_name} already exists.')
        transform_type = RigElement.transform_type(item_type)
        if transform_type:
            node = pm.createNode(transform_type, n=node_name, parent=parent)
        else:
            if item_type not in ('arcLengthDimension', 'follicle'):
                parent = None
            node = pm.createNode(item_type, n=node_name, parent=parent)
        self.connect_multi(node, pymonk_type)
        return node

    def _initialize_joint_from_maya_limb_model(self, joint):
        check_type(joint, Joint, 'joint')
        for attr_name in ('side', 'type', 'otherType'):
            source_attr = self.limb.attribute.get(attr_name)
            destination_attr = pm.PyNode(f'{joint}.{attr_name}')
            destination_attr.set(source_attr.get())

    def _create_joint(
            self,
            name: str,
            parent: Transform=None,
            radius: float=1.0,
            matrix: List[float]=MAYA_IDENTITY,
            pymonk_type: CustomAttribute=LimbAttribute.SKIN_JOINTS) -> Joint:
        """
        Create a joint named after label and side.
        Args:
            name: extra string to be added to the name after side and limb_name
            parent: transform parent (optional)
            radius: joint radius (optional)
            matrix: transformation matrix to apply to the created joint
            (optional).
            pymonk_type: type of PymelLimb element to be connected to.
            Default is Ae.SKIN_JOINTS (optional)

        Returns:
            Newly created joint node.
        """
        joint = create_joint(core_name=self.naming.core_name, matrix=matrix,
                             naming_convention=self.convention,
                             side=self.naming.side,
                             extra_part=name,
                             parent=parent,
                             radius=radius)
        try:
            if isinstance(parent, Joint):
                pm.connectAttr(parent.scale, joint.inverseScale)
        except Exception as e:
            LOGGER.debug(str(e))
        self._initialize_joint_from_maya_limb_model(joint)
        self.connect_multi(joint, pymonk_type)
        return joint

    def _create_joint_shape(self, joint: Joint, shape_preset: ShapePreset=None,
                            color=None) -> List[Shape]:
        """
        Create a nurbsCurve shape and add it as shape to given joint
        Args:
            joint:
            shape_preset:
            color:

        Returns:
            List of shape(s).

        """
        if shape_preset is None:
            shape_preset = PymonkEnum.DEFAULT_FK_CONTROLLER

        size = joint.radius.get() * PymonkEnum.CONTROLLER_SCALE_RATIO
        shapes = create_shape(
                shape_type=RigElement.shape_type(RigElement.CONTROLLER),
                transform=joint,
                shape_preset=shape_preset,
                shape_direction=self.shape_direction, scale=(size,) * 3,
                name=joint, line_width=PymonkEnum.CONTROLLER_WIDTH)
        for shape in shapes:
            set_color(shape, color if color else self.limb.color)
        return shapes

    def _create_controller_shape(self, transform: Transform,
                                 shape_preset: ShapePreset=None,
                                 color=None) -> List[Shape]:
        """
        Create a nurbsCurve shape and add it as shape to given transform
        Args:
            transform:
            shape_preset:
            color:

        Returns:
            List of shapes.
        """
        if shape_preset is None:
            shape_preset = PymonkEnum.DEFAULT_FK_CONTROLLER

        shapes = create_shape(
                shape_type=RigElement.shape_type(RigElement.CONTROLLER),
                transform=transform, shape_preset=shape_preset,
                shape_direction=self.limb.aim_vector, name=transform,
                line_width=PymonkEnum.CONTROLLER_WIDTH)
        for shape in shapes:
            set_color(shape, color if color else self.limb.color)
        return shapes

    def _create_circle_anim(
            self, name: str, scale: tuple=DEFAULT_SCALE,
            line_width: float=None, parent: Transform=None,
            parent_controller: Transform=None, matrix: List[float]=None,
            transform_type: str=DEFAULT_TRANSFORM_TYPE,
            shape_direction: Tuple[int, int, int]=None,
            pymonk_type: CustomAttribute=LimbAttribute.FK_ANIMS):
        anim = self._create_anim(name, shape_preset=ShapePreset.CIRCLE,
                                 scale=scale, line_width=line_width,
                                 parent=parent,
                                 parent_controller=parent_controller,
                                 matrix=matrix,
                                 transform_type=transform_type,
                                 shape_direction=shape_direction,
                                 pymonk_type=pymonk_type)
        circle_node = self._create_node(MayaNodeType.MAKE_NURB_CIRCLE,
                                        extra_part=f'{name}_anim')
        pm.connectAttr(circle_node.outputCurve, anim.getShape().create)
        return anim, circle_node

    def _create_locator(self, name: str, parent: Optional[Transform]=None,
                        matrix: Optional[List[float]]=None,
                        pymonk_type: CustomAttribute=None) -> Transform:
        """
        Create a locator named after label and side
        Args:
            name: extra string to be added to the name after side and limb_name
            parent: optional transform parent (optional)
            matrix: optional transformation matrix to apply to the new
            transform node after creation.
            pymonk_type: type of PymelLimb element to be connected
        to. Default is Ae.SYSTEM_NODES (optional)

        Returns:
            Newly created locator transform node.
        """
        if pymonk_type is None:
            pymonk_type = LimbAttribute.SYSTEM_NODES

        locator = create_locator(core_name=self.naming.core_name,
                                 extra_part=name,
                                 parent=parent,
                                 matrix=matrix,
                                 naming_convention=self.convention)
        self.connect_multi(locator, pymonk_type)
        return locator

    def _create_pole_vector(self, name, parent=None,
                            pymonk_type=None) -> Transform:
        if pymonk_type is None:
            pymonk_type = LimbAttribute.SYSTEM_NODES
        pole_vector = create_pole_vector(core_name=self.naming.core_name,
                                         extra_part=name, parent=parent,
                                         naming_convention=self.convention)
        self.connect_multi(pole_vector, pymonk_type)
        return pole_vector

    def _create_curve(self, name: str, degree: int=1, periodic: bool=False,
                      pymonk_type: CustomAttribute=LimbAttribute.SYSTEM_NODES,
                      **curve_kwargs) -> Transform:
        """
        Create a nurbs curve and connects it in the pymel_limbs's system_nodes
        Args:
            name: name extra part
            degree: curve degree (1 for linear, 2 for quadratic, 3 for cubic)
            periodic: True for closed curve, False for open curve. Default
        is False.
            pymonk_type:
            **curve_kwargs:

        Returns:
            Newly created curve transform.
        """
        curve_name = self.limb.naming_convention.get_name(
                self.naming.core_name, RigElement.NURBS_CURVE,
                side=self.naming.side, extra_part=name)
        nurbs_curve = pm.curve(n=curve_name, d=degree, periodic=periodic,
                               **curve_kwargs)
        self.connect_multi(nurbs_curve, pymonk_type)
        return nurbs_curve

    def _get_core_name_or_override(self, kwargs: dict) -> str:
        """
        Args:
            kwargs: keyword arguments

        Returns:
            kwargs['core_name'] if not None, else self.naming.core_name.
        """
        core_name_override = kwargs.get('core_name')
        if core_name_override is not None:
            return core_name_override
        return self.naming.core_name

    def _get_side_or_override(self, kwargs: dict) -> str:
        """
        Args:
            kwargs: keyword arguments

        Returns:
            kwargs['side'] if not None, else self.naming.side.
        """
        side_override = kwargs.get('side')
        if side_override is not None:
            return side_override
        return self.naming.side

    def _create_anim(self, name: str,
                     shape_preset: str=DEFAULT_FK_CONTROLLER,
                     scale: tuple=DEFAULT_SCALE,
                     line_width: float=None,
                     parent: Transform=None,
                     parent_controller: Transform=None,
                     matrix: List[float]=None,
                     transform_type: str=DEFAULT_TRANSFORM_TYPE,
                     shape_direction: Tuple[int, int, int]=None,
                     pymonk_type: CustomAttribute=LimbAttribute.FK_ANIMS,
                     **kwargs) -> Transform:
        """
        Create a locator named after label and side
        Args:
            name: extra string to be added to the name after side and limb_name
            shape_preset: name of the shape preset ('Circle', 'Cube', etc...)
            scale:
            line_width: thickness of the nurbs lines
            parent: optional transform parent (optional)
            parent_controller:
            matrix: optional transform matrix
            transform_type:
            shape_direction:
            pymonk_type: optional pymonk item type. Default is fk_anims
            **kwargs:

        Returns:
            transform node
        """
        core_name = self._get_core_name_or_override(kwargs)
        side = self._get_side_or_override(kwargs)

        if line_width is None:
            line_width = PymonkEnum.CONTROLLER_WIDTH

        if matrix is None:
            matrix = MAYA_IDENTITY

        if shape_direction is None:
            shape_direction = self.limb.aim_vector
        controller = create_controller(core_name=core_name,
                                       side=side,
                                       extra_part=name,
                                       shape_direction=shape_direction,
                                       shape_preset=shape_preset, scale=scale,
                                       parent=parent, matrix=matrix,
                                       line_width=line_width,
                                       transform_type=transform_type,
                                       naming_convention=self.convention)
        self.connect_multi(controller, pymonk_type)
        pm.select(clear=True)

        # controller tags
        pm.controller(controller)
        if parent_controller:
            pm.controller(controller, parent_controller, parent=True)
            controller_tags = set(
                pm.listConnections(controller, type='controller'))
            for controller_tag in controller_tags:
                self.connect_multi(controller_tag,
                                                 LimbAttribute.SYSTEM_NODES)
        kwargs = {'k': False, 'cb': True, 'lock': False}
        controller.rotateOrder.set(**kwargs)
        controller.visibility.set(**kwargs)
        return controller

    def _create_sys_controller(
            self, name: str,
            shape_direction: Union[Tuple[int], List[int]]=DEFAULT_AIM_AXIS,
            shape_preset: str=DEFAULT_FK_CONTROLLER,
            scale: Tuple[float, float, float]=DEFAULT_SCALE,
            line_width: float=PymonkEnum.CONTROLLER_WIDTH,
            parent: Optional[Transform]=None,
            matrix: Optional[List[float]]=MAYA_IDENTITY,
            transform_type=DEFAULT_TRANSFORM_TYPE,
            pymonk_type: CustomAttribute=LimbAttribute.FK_ANIMS) -> Transform:
        """
        Create a locator named after label and side.
        Args:
            name: extra string to be added to the name after side and limb_name
            shape_direction:
            shape_preset: name of the shape preset ('Circle', 'Cube', etc...)
            scale:
            line_width: thickness of the nurbs lines
            parent: transform parent node (optional)
            matrix: transformation matrix (optional)
            transform_type:
            pymonk_type: optional pymonk item type. Default is fk_anims.

        Returns:
            transform node
        """
        controller = create_sys_controller(extra_part=name,
                                           shape_direction=shape_direction,
                                           shape_preset=shape_preset,
                                           scale=scale, parent=parent,
                                           matrix=matrix,
                                           line_width=line_width,
                                           transform_type=transform_type)
        assert isinstance(pymonk_type, CustomAttribute), (
            f'Expected a pymonk_type of type ModelAttribute, '
            f'got: {pymonk_type} of type: {type(pymonk_type)}.')
        self.connect_multi(controller, pymonk_type)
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
            self, name: str,
            shape_direction: Union[tuple, list]=DEFAULT_AIM_AXIS,
            shape_preset: ShapePreset=DEFAULT_FK_CONTROLLER,
            scale=DEFAULT_SCALE,
            parent: Transform=None,
            matrix: List[float]=MAYA_IDENTITY,
            pymonk_type=LimbAttribute.SYSTEM_NODES) -> Transform:
        """
        Create a locator named after label and side attributes.
        Args:
            name: extra string to be added to the name after side and limb_name
            shape_direction:
            shape_preset: name of the shape preset ('Circle', 'Cube', etc...)
            parent: transform parent (optional)
            matrix: transform matrix (optional)
            pymonk_type:

        Returns:
            Transform node
        """
        preset_curve = create_preset_curve(extra_part=name,
                                           shape_direction=shape_direction,
                                           shape_preset=shape_preset,
                                           scale=scale,
                                           parent=parent, matrix=matrix)
        self.connect_multi(preset_curve, pymonk_type)
        pm.select(clear=True)
        return preset_curve

    def _create_group(self, name: str, parent: Transform=None,
                      name_override: str=None,
                      pymonk_type: CustomAttribute=None) -> Transform:
        """
        Create a group named after side and label with given name as
        extra_part string.
        Args:
            name: name of the group. This string will be added after the side
            and limb_name, but before group suffix.
            parent: optional parent transform
            name_override: optional name_override to bypass the self.name_args.
            pymonk_type: type of RootPymelLimb element to be connected to.
            Default is Ae.SYSTEM_NODES (optional)

        Returns:
            Newly created group transform.
        """
        if pymonk_type is None:
            pymonk_type = LimbAttribute.SYSTEM_NODES

        new_group = self._create_node(item_type='group', extra_part=name,
                                      parent=parent,
                                      name_override=name_override,
                                      pymonk_type=pymonk_type)
        return new_group

    def _create_null(self, name: str, parent: Transform=None,
                     matrix: List[float]=MAYA_IDENTITY,
                     pymonk_type: CustomAttribute=None) -> Transform:
        """
        Create a null named after side and label with given
        name as extra_part string.
        Args:
            name: name of the group. This string will be added after the
        side and limb_name, but before group suffix.
            parent: optional parent transform
            matrix: matrix list
            pymonk_type: type of RootPymelLimb element to be connected
        to. Default is Ae.SYSTEM_NODES (optional)

        Returns:
            Newly created null transform.
        """
        if pymonk_type is None:
            pymonk_type = LimbAttribute.SYSTEM_NODES

        new_null = self._create_node(item_type='null', extra_part=name,
                                     parent=parent, pymonk_type=pymonk_type)
        pm.xform(new_null, ws=True, matrix=matrix)
        return new_null

    def _create_anim_type_set(self, attr_name: str,
                              pymonk_type: CustomAttribute=None) -> ObjectSet:
        """
        Create a selection set based on given pymonk_type
        Args:
            attr_name:
            pymonk_type: PymelLimb multi attribute name

        Returns:
            Newly created objectSet.
        """
        if pymonk_type is None:
           pymonk_type = LimbAttribute.ANIM_SETS

        core_name = self.unique_label
        side = self.naming.side
        name = self.get_name(MayaNodeType.SET, core_name=core_name, side=side,
                             extra_part=attr_name)
        anims = self.limb.elements.get_multi(attr_name)
        anim_set = pm.sets(anims, n=name)
        self.connect_multi(anim_set, pymonk_type)
        return anim_set

    def _create_protected_group(self, name, parent=None, lock=False):
        group_name = self.get_name(RiggingNodeType.GROUP, core_name=name)
        protected_grp = pm.createNode(MayaNodeType.TRANSFORM,
                                      n=group_name, parent=parent)
        self.connect_multi(protected_grp, LimbAttribute.PROTECTED_ELEMENTS)
        if lock:
            pm.lockNode(protected_grp, lock=lock)
        return protected_grp

    def _init_rig_root_grp(self, core_name='rig_root'):
        if not self.rig_root_grp:
            rig_root_grp = self._create_protected_group(core_name, parent=None)
            self.connect_single(rig_root_grp, LimbAttribute.RIG_ROOT_GRP)
        rig_root_grp = self.rig_root_grp

        rig_root_grp_name = self.get_name(RiggingNodeType.GROUP,
                                          core_name=core_name, extra_part=None)
        if not pm.objExists(rig_root_grp_name):
            raise PymonkException(f'Expected a rig_root_grp, name: '
                                  f'{rig_root_grp_name}, got: {rig_root_grp}.')
        if pm.objExists(rig_root_grp_name) and not rig_root_grp:
            LOGGER.info(f'objExists rig_root_grp_name {rig_root_grp_name} and '
                        f'not rig_root_grp: {rig_root_grp}.')
            rig_root_grp = pm.PyNode(rig_root_grp_name)
            self.connect_single(rig_root_grp, LimbAttribute.RIG_ROOT_GRP)
        assert pm.objExists(rig_root_grp), (f'Expected an existing '
                                            f'global_rig_root_grp, got: '
                                            f'{rig_root_grp}.')
        LOGGER.info(f'rig_root_grp: {rig_root_grp}')

    def _init_global_msh_grp(self):
        rig_root_grp = self.root.rig_root_grp
        msh_grp = self.root.msh_grp
        if not msh_grp:
            msh_grp = self._create_global_group('msh', parent=rig_root_grp,
                    pymonk_type=LimbAttribute.GLOBAL_MOD_GRPS)
            self.connect_single(msh_grp, LimbAttribute.MSH_GRP)
        msh_grp = self.root.msh_grp
        rig_root_grp = self.root.rig_root_grp
        if not msh_grp.getParent() == rig_root_grp:
            pm.parent(msh_grp, rig_root_grp)

    def _init_limbs_grp(self, core_name='limbs'):
        limbs_grp_name = self.limb.naming_convention.get_name(
                core_name=core_name, item_type='group', extra_part=None)
        if not pm.objExists(limbs_grp_name):
            limbs_grp = self._create_protected_group(
                    core_name, parent=self.root.rig_root_grp)
            self.connect_single(limbs_grp, LimbAttribute.LIMBS_GRP)
        elif pm.objExists(limbs_grp_name) and not self.root.limbs_grp:
            # self.limb.limbs_grp = pm.PyNode(limbs_grp_name)
            self.connect_single(limbs_grp_name, LimbAttribute.LIMBS_GRP)
        limbs_grp = self.root.limbs_grp
        assert pm.objExists(limbs_grp), (f'Expected an existing limbs_grp, '
                                         f'got: {limbs_grp}.')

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

    def _initialize_limb_system_grp(self):
        """
        Initializes the limb system group for the current instance.

        This method checks if the `system_grp` attribute is already set. If
        not, it creates a new group with a name derived from the instance
        label, and associates it with the global system group.

        Parameters:
        - None

        Returns:
        - None

        Raises:
        - MissingPymelLimbAttributeError: If there is an issue with Pymel limb
        attributes.

        Note:
        - If the `system_grp` attribute is already set, no action is taken.
        - If a `MissingPymelLimbAttributeError` is caught, a warning is logged,
          and a new system group is created without specifying a parent.
        """
        # limb_system_grp_name = f'{self.unique_label}_system'
        if not self.limb_system_grp:
            system_grp = self._create_group('system',
                                            parent=self.root_system_grp,
                                            # name_override=limb_system_grp_name
                                            )
            self.connect_single(system_grp, LimbAttribute.SYSTEM_GRP)
        if not self.limb_system_grp:
            raise RuntimeError(f'Expected a system_grp, got: '
                               f'{self.limb_system_grp}')

    def _init_global_skin_grp(self):
        if not self.root.skin_grp:
            skin_grp = self._create_global_group('skin',
                                                 parent=self.root.system_grp)
            self.connect_single(skin_grp, LimbAttribute.SKIN_GRP)

    def _init_global_anim_grp(self):
        if not self.root.anim_grp:
            anim_grp = self._create_global_group('anim',
                                                 parent=self.root.rig_root_grp)
            self.connect_single(anim_grp, LimbAttribute.ANIM_GRP)

    def _init_attributes(self):
        self.limb.attribute.add(LimbAttribute.IK)

    def _update_all_skin_set(self, geometries):
        all_skin_set = self.all_skin_set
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
        except (MissingLimbModelAttributeError, NoAllSkinSetError) as e:
            LOGGER.debug(str(e))
            all_skin_set_name = self.get_name(MayaNodeType.OBJECT_SET,
                                              core_name='all_skin',
                                              side=PymonkEnum.CENTER)
            self.all_skin_set = pm.sets(geometries, n=all_skin_set_name)

    def _matrix_constraint(self, *args, **kwargs):
        node_tuples = matrix_constraint(*args, **kwargs)
        for node_tuple in node_tuples:
            for node in node_tuple:
                self.connect_multi(node, LimbAttribute.SYSTEM_NODES)

    def _add_two_attributes(self, attribute1: Attribute, attribute2: Attribute,
                            extra_part: str) -> Attribute:
        """
        Create an addDoubleLinear node and connects the two given attributes as
        inputs, then returns the output result attribute.
        Args:
            attribute1: first attribute to multiply
            attribute2: second attribute to multiply
            extra_part: name string to identify the node

        Returns:
            addDoubleLinear output attribute
        """
        add = self._create_node(MayaNodeType.ADD_DOUBLE_LINEAR, extra_part)
        pm.connectAttr(attribute1, add.input1)
        pm.connectAttr(attribute2, add.input2)
        return add.output

    def _operate_two_attributes(
            self, attribute1: Attribute, attribute2: Attribute,
            extra_part: str,
            operation: Operation=Operation.ADD,
            operation_value=None) -> Attribute:
        """
        Create a multDoubleLinear node and connects the two given attributes as
        inputs, then returns the output result attribute.
        Args:
            attribute1: first attribute to operate
            attribute2: second attribute to operate
            extra_part: name string to identify the node
            operation:

        Returns:
            Result attribute.
        """
        # operation_value = get_operation_value(operation)

        node_type = f'{operation.value}DoubleLinear'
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

    def _get_first_anim_parent(self) -> Transform:
        """
        Returns:
            best suitable parent for base controller
        """
        if self.limb.is_root:
            return self.root.anim_grp

        parent = self.parent
        if not parent.anims:
            return self.root.anim_grp
        else:
            best_fk_parent = self.get_best_fk_anim_parent(parent)
            if best_fk_parent:
                return best_fk_parent
        return self.root.fly_controller

    def _get_negated_attr(self, attr_to_negate: Attribute) -> Attribute:
        """
        Return an attribute which value is equal to: -1 * attr_to_negate.
        Args:
            attr_to_negate: numeric attribute which value you wish to value
            negated.

        Returns:
            new node output attribute which value is equal to -1 * given
            attr_to_negate
        """
        # attr_name = attr_to_negate.attrName()
        negate_mdl = self._create_node(MayaNodeType.MULT_DOUBLE_LINEAR,
                                       extra_part=f'negated_{attr_to_negate}')
        negate_mdl.input1.set(-1)
        pm.connectAttr(attr_to_negate, negate_mdl.input2)
        return negate_mdl.output

    def delete(self):
        """
        Delete all the builder's parts, using the declared delete_attributes.
        """
        for attribute_name in self.allowed_elements:
            self.limb.elements.delete(attribute_name)

    def _check_root_model_parent(self, sign=''):
        """TODO - make this a pytest instead"""
        root_limb = recursively_get_root_limb(self.limb)
        root_model_parent = root_limb.model.getParent()
        assert root_model_parent == root_limb.limbs_grp, (
            f'{sign}Expected {self.limbs_grp} to be {self.root.model}\'s '
            f'parent, got: {root_model_parent}.')

    def _offset_item_along_axis(self, item, local_axis, offset_value,
                                offset_blend_attr=None):
        """
        offset given item along its local axis
        Args:
            item:
            local_axis:
            offset_value:
            offset_blend_attr:

        Returns:

        """

        # up_axis = get_closest_axis(self.models, ignore_axis=self.aim_vector,
        #                            target_world_axis=self.up_vector)

        offset = [a * offset_value for a in local_axis]
        pm.move(*offset, item, objectSpace=True, relative=True)
        if offset_blend_attr:
            blend_md = self._create_node(MayaNodeType.MULTIPLY_DIVIDE,
                                         extra_part=f'{item}_offset_blend')
            blend_md.input1.set(offset)
            pm.connectAttr(offset_blend_attr, blend_md.input2X)
            pm.connectAttr(offset_blend_attr, blend_md.input2Y)
            pm.connectAttr(offset_blend_attr, blend_md.input2Z)

    def _remap_attr(self, input_attr: Attribute, in_min: float, in_max: float,
                    out_min: float, out_max: float,
                    extra_part=None) -> Attribute:
        if extra_part is None:
            extra_part = ''
        rv = self._create_node(MayaNodeType.REMAP_VALUE, extra_part=extra_part)
        input_attr.connect(rv.inputValue)
        rv.inputMin.set(in_min)
        rv.inputMax.set(in_max)
        rv.outputMin.set(out_min)
        rv.outputMax.set(out_max)
        return rv.outValue

    def _create_global_group(
            self, name: str, extra_part: str=None, parent: Transform=None,
            pymonk_type: CustomAttribute=None) -> Transform:
        """
        Create a single group that does not automatically hold the limbs name.
        Args:
            name: core name of the new group
            extra_part:
            parent:
            pymonk_type: type of RootPymelLimb element to be connected to.
            Default is Ae.SYSTEM_NODES (optional)

        Returns:
            Newly created group transform.

        """
        if pymonk_type is None:
            pymonk_type = LimbAttribute.GLOBAL_GROUPS

        group_name = self.limb.naming_convention.get_name(core_name=name,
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
        self.root.elements.connect.multi(global_group, pymonk_type)
        return global_group

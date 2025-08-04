from typing import Union, List, Optional, Tuple

from maya import cmds
import pymel.core as pm
from pymel.core import Attribute, PyNode
from pymel.core.nodetypes import (Transform, Joint, Shape, MakeNurbCircle,
                                  ObjectSet)

from smks_core.src.colors.data_formats import Color
from smks_core.src.logging.singletons import LOGGER

from smks_core.src.python.maths.scalars.operations.enums import Operation
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.object_types import check_type

from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.maya.nodes.attributes.set.pymel import (
    hide_item, set_transform_rotate_order)
from smks_core.src.maya.nodes.enums import MayaNode
from smks_core.src.maya.nodes.utils import check_maya_node_name_is_available
from smks_core.src.maya.nodes.rigging.tools import (get_shape_type,
                                                    get_transform_type)
from smks_core.src.maya.nodes.xforms.cmds import get_world_position
from smks_core.src.maya.nodes.xforms.enums import MayaXform, RotateOrder
from smks_core.src.maya.nodes.dg.operation_nodes import (
    get_node_type_from_operation)
from smks_core.src.maya.nodes.constraints.tools.pymel import matrix_constraint
from smks_core.src.maya.nodes.dag.shapes.colors.utils import (set_color,
                                                              set_anim_color)
from smks_core.src.maya.nodes.rigging.enums import RigDagType, RigDgType
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.create import (create_controller,
                                             create_sys_controller,
                                             create_preset_curve, create_shape,
                                             dag_node)
from smks_core.src.maya.create.pole_vector import create_pole_vector
from smks_core.src.maya.create.locator import create_locator
from smks_core.src.maya.nodes.xforms.pymel import create_joint
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.xforms.constants import (
    MAYA_IDENTITY, DEFAULT_ALWAYS_DRAW_ON_TOP_STATE)

from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset

from smks_core.src.maya.rigging.constants import (DEFAULT_SCALE,
                                                  DEFAULT_AIM_AXIS,
                                                  DEFAULT_TRANSFORM_TYPE,
                                                  DEFAULT_FK_CONTROLLER)

from smks_core.src.pymonk.core.maya.builders.maya_limb_cached_properties\
    import MayaLimbCachedProperties
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.get import (
    get_best_fk_anim_parent)

from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb_hierarchy_tools\
    import recursively_get_root_limb
from smks_core.src.pymonk.core.maya.limbs.attributes.root_limb_attributes\
    import RootLimbAttribute

from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)

from smks_core.src.pymonk.core.exceptions.builders import (
    NoAllSkinSetError, ExistingGlobalGroupError, SegmentsError)
from smks_core.src.pymonk.core.exceptions import PymonkException
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)


class MayaBuilder(MayaLimbCachedProperties):
    """
    Common maya items creation methods such as:
    - create_locator
    - create_pole_vector
    Every builder should at least inherit from BaseBuilder if it's
    related to a
    PymelLimb
    """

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

        self._aim_vector = None
        self._aim_axis_name = None
        self._abs_aim_axis_name = None

        self._up_vector = None
        self._up_axis_name = None
        self._abs_up_axis_name = None

        # Get every necessary information from given limb_loc
        # self.auto_follow = self.auto_follow.get()

        if not self.limb:
            raise RuntimeError(f'Expected self.limb, got: {self.limb}')

        nc = self.convention
        self.first_controller_name = nc.get_first_controller_name()
        self.second_controller_name = nc.get_second_controller_name()
        self.third_controller_name = nc.get_third_controller_name()

        self.controller_names = [self.first_controller_name,
                                 self.second_controller_name,
                                 self.third_controller_name, 'tip', 'up']

        self.base_position = get_world_position(str(self.limb.model))

        # from settings
        limb_settings = limb.settings
        if hasattr(limb_settings, 'width'):
            self.width = limb_settings.width
        else:
            self.width = None

        self.naming.core_name = self.unique_label
        self.naming.side = self.side

    # region Properties
    @property
    def all_skin_set(self):
        return self.root.all_skin_set

    @all_skin_set.setter
    def all_skin_set(self, all_skin_set: ObjectSet):
        self.root.connect_single(all_skin_set, LimbAttribute.ALL_SKIN_SET)

    @property
    def left_handed(self):
        return self.limb.left_handed

    @property
    def is_valid_left_handed(self):
        """Return True is limb is both lef_handed and Right sided."""
        return self.limb.is_valid_left_handed

    @property
    def lod1_attr(self):
        return self.root.lod1_attr

    @property
    def lod2_attr(self):
        return self.root.lod2_attr

    @property
    def lod3_attr(self):
        return self.root.lod3_attr
    # endregion

    # region Public Methods
    def get_name(self, item_type: Union[MayaNode, MayaDgType, RigDagType],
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

    def connect_multi(self, element, attribute_model,
                      plug_name=LimbAttribute.LIMB_PART_TYPE):
        check_type(attribute_model, CustomAttribute)
        if not attribute_model in self.allowed_elements:
            raise AttributeError(f'{attribute_model} is not in '
                                 f'allowed_elements: {self.allowed_elements}.')
        return self.limb.elements.connect.multi(element, attribute_model,
                                                plug_name)

    def connect_single(self, element, attribute_model,
                       plug_name=LimbAttribute.LIMB_PART_LABEL):
        return self.limb.elements.connect.single(element, attribute_model,
                                                 plug_name)

    def delete(self):
        """
        Delete all the builder's parts, using the declared delete_attributes.
        """
        for attribute_name in self.allowed_elements:
            self.limb.elements.delete(attribute_name)
    # endregion

    # region Private Method
    def _get_node_name(self, item_type: MayaDgType,
                       extra_part: str=None) -> str:
        node_name = self.get_name(item_type, extra_part=extra_part)
        if item_type in MayaShapeType and not node_name.endswith('Shape'):
            node_name = f'{node_name}Shape'
        return node_name

    def _create_node(
            self,
            item_type: Union[MayaDgType, MayaShapeType, RigDagType, RigDgType],
            extra_part: str=None,
            parent: Transform=None,
            name_override: str=None,
            rotate_order: RotateOrder=RotateOrder.XYZ,
            pymonk_type: CustomAttribute=LimbAttribute.SYSTEM_NODES) -> PyNode:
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
        if name_override:
            check_type(name_override, str, 'name_override')
            node_name = name_override
        else:
            node_name = self._get_node_name(item_type, extra_part=extra_part)

        check_maya_node_name_is_available(node_name)

        if isinstance(item_type, RigDagType):
            transform_type = get_transform_type(item_type)
            if not transform_type:
                raise RuntimeError(f'Expected a transform_type, got: '
                                   f'{transform_type}.')
            node = pm.createNode(transform_type.value, n=node_name,
                                 parent=parent)
            set_transform_rotate_order(node, rotate_order)

        else:
            if item_type not in (MayaDgType.ARC_LENGTH_DIMENSION,
                                 MayaShapeType.FOLLICLE):
                parent = None
            node = pm.createNode(item_type.value, n=node_name, parent=parent)
            # node = dg_node(node_name, item_type, parent=parent)
        self.connect_multi(node, pymonk_type)
        return node

    def _initialize_joint_from_maya_limb_model(self, joint):
        check_type(joint, pm.nt.Joint, 'joint')
        for attr_name in ('side', 'type', 'otherType'):
            source_attr = self.limb.attribute.get(attr_name)
            destination_attr = pm.PyNode(f'{joint}.{attr_name}')
            destination_attr.set(source_attr.get())

    def _create_joint(
            self,
            extra_part: str,
            parent: pm.nt.Transform=None,
            radius: float=1.0,
            matrix: List[float]=MAYA_IDENTITY,
            rotate_order: RotateOrder=RotateOrder.XZY,
            pymonk_type: CustomAttribute=LimbAttribute.SKIN_JOINTS,
            inverse_scale: bool=True) -> Joint:
        """
        Create a joint named after label and side.
        Args:
            extra_part: extra string to be added to the name after side and
            limb_name.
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
                             extra_part=extra_part,
                             parent=parent,
                             radius=radius,
                             rotate_order=rotate_order,
                             inverse_scale=inverse_scale)
        self._initialize_joint_from_maya_limb_model(joint)
        self.connect_multi(joint, pymonk_type)
        return joint

    def _create_joint_shape(
            self, joint: Joint,
            shape_preset: ShapePreset=PymonkEnum.DEFAULT_FK_CONTROLLER,
            color: Color=None) -> List[Shape]:
        """
        Create a nurbsCurve shape and add it as shape to given joint
        Args:
            joint:
            shape_preset:
            color:

        Returns:
            List of shape(s).

        """
        size = joint.radius.get() * PymonkEnum.CONTROLLER_SCALE_RATIO
        shapes = create_shape(
                shape_type=get_shape_type(RigDagType.CONTROLLER),
                transform=joint,
                shape_preset=shape_preset,
                shape_direction=self.shape_direction, scale=(size,) * 3,
                name=joint, line_width=PymonkEnum.CONTROLLER_WIDTH)
        for shape in shapes:
            set_color(f'{shape}', color if color else self.limb.color)
        return shapes

    def _create_controller_shape(
            self, transform: Transform,
            shape_preset: ShapePreset=PymonkEnum.DEFAULT_FK_CONTROLLER,
            color: Color=None) -> List[Shape]:
        """
        Create a nurbsCurve shape and add it as shape to given transform
        Args:
            transform:
            shape_preset: optional shape preset
            color: Optional color override

        Returns:
            List of shapes.
        """
        aim_vector = self.limb.aim_vector
        limb_color = self.limb.color

        shapes = create_shape(shape_type=get_shape_type(RigDagType.CONTROLLER),
                              transform=transform,
                              shape_preset=shape_preset,
                              shape_direction=aim_vector,
                              name=transform,
                              always_on_top=PymonkEnum.ALWAYS_DRAW_ON_TOP,
                              line_width=PymonkEnum.CONTROLLER_WIDTH)
        for shape in shapes:
            set_color(f'{shape}', color if color else limb_color)
        return shapes

    def _create_circle_anim(
            self,
            extra_part: str,
            scale: tuple=DEFAULT_SCALE,
            color: Tuple[float, float, float]=None,
            line_width: float=PymonkEnum.CONTROLLER_WIDTH,
            parent: Transform=None,
            parent_controller: Transform=None,
            matrix: List[float]=None,
            transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE,
            shape_direction: Tuple[int, int, int]=None,
            rotate_order: RotateOrder=RotateOrder.XYZ,
            pymonk_type: CustomAttribute=LimbAttribute.FK_ANIMS) \
            -> Tuple[Transform, MakeNurbCircle]:
        anim = self._create_anim(extra_part, shape_preset=ShapePreset.CIRCLE,
                                 scale=scale, line_width=line_width,
                                 color=color,
                                 parent=parent,
                                 parent_anim=parent_controller,
                                 matrix=matrix,
                                 transform_type=transform_type,
                                 shape_direction=shape_direction,
                                 rotate_order=rotate_order,
                                 pymonk_type=pymonk_type)
        circle_node = self._create_node(MayaDgType.MAKE_NURB_CIRCLE,
                                        extra_part=f'{extra_part}_anim')
        pm.connectAttr(circle_node.outputCurve, anim.getShape().create)
        pm.setAttr(circle_node.normal, shape_direction)
        return anim, circle_node

    def _create_locator(
            self,
            extra_part: str=None,
            parent: Optional[Transform]=None,
            matrix: Optional[List[float]]=None,
            pymonk_type: CustomAttribute=LimbAttribute.SYSTEM_NODES) \
            -> Transform:
        """
        Create a locator named after label and side
        Args:
            extra_part: extra string to be added to the name after side and
            limb_name.
            parent: optional transform parent (optional)
            matrix: optional transformation matrix to apply to the new
            transform node after creation.
            pymonk_type: type of PymelLimb element to be connected to.
            Default is Ae.SYSTEM_NODES (optional)

        Returns:
            Newly created locator transform node.
        """
        LOGGER.info(f'extra_part: {extra_part}')
        LOGGER.info(f'parent: {parent}')
        LOGGER.info(f'matrix: {matrix}')

        locator = create_locator(core_name=self.naming.core_name,
                                 extra_part=extra_part,
                                 parent=parent,
                                 matrix=matrix,
                                 side=self.naming.side,
                                 naming_convention=self.convention)
        LOGGER.info(f'locator: {locator}')
        LOGGER.info(f'pymonk_type: {pymonk_type}')
        self.connect_multi(locator, pymonk_type)
        return locator

    def _create_pole_vector(
            self, name, parent=None,
            pymonk_type=LimbAttribute.SYSTEM_NODES) -> Transform:
        LOGGER.info('Creating pole vector')
        LOGGER.info(f'self.naming.core_name: {self.naming.core_name}')
        LOGGER.info(f'extra_part: {name}')
        LOGGER.info(f'self.convention: {self.convention}')
        pole_vector = create_pole_vector(core_name=self.naming.core_name,
                                         extra_part=name,
                                         parent=parent,
                                         side=self.naming.side,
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
                self.naming.core_name, RigDagType.NURBS_CURVE,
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

    def _add_controller_tag(self, controller, parent_controller=None):
        pm.controller(controller)
        if parent_controller:
            pm.controller(controller, parent_controller, parent=True)
            controller_tags = set(
                    pm.listConnections(controller, type='controller'))
            for controller_tag in controller_tags:
                self.connect_multi(controller_tag, LimbAttribute.SYSTEM_NODES)

    def _connect_level_of_detail(self, anim, level_of_detail: int):
        if level_of_detail == 1:
            lod_attr = self.lod1_attr
        elif level_of_detail == 2:
            lod_attr = self.lod2_attr
        elif level_of_detail == 3:
            lod_attr = self.lod3_attr
        else:
            raise ValueError(f'Expected lod value, got: {level_of_detail}')
        for shape in anim.getShapes():
            lod_attr.connect(shape.lodVisibility)

    def _create_anim(self, extra_part: str,
                     shape_preset: ShapePreset=DEFAULT_FK_CONTROLLER,
                     scale: tuple=DEFAULT_SCALE,
                     color: Color=None,
                     line_width: float=PymonkEnum.CONTROLLER_WIDTH,
                     parent: Transform=None,
                     parent_anim: Transform=None,
                     matrix: List[float]=MAYA_IDENTITY,
                     transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE,
                     shape_direction: Tuple[int, int, int]=None,
                     pymonk_type: CustomAttribute=LimbAttribute.FK_ANIMS,
                     level_of_detail: int=1,
                     rotate_order: RotateOrder=RotateOrder.XYZ,
                     always_on_top: bool = DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
                     **kwargs) -> Transform:
        """
        Create a locator named after label and side
        Args:
            extra_part: extra string to be added to the name after side and
            limb_name.
            shape_preset: name of the shape preset ('Circle', 'Cube', etc...)
            scale:
            line_width: thickness of the nurbs lines
            parent: optional transform parent (optional)
            parent_anim:
            matrix: optional transform matrix. Defaults to MAYA_IDENTITY.
            transform_type:
            shape_direction:
            pymonk_type: optional pymonk item type. Default is fk_anims
            **kwargs:

        Returns:
            transform node
        """
        core_name = self._get_core_name_or_override(kwargs)
        side = self._get_side_or_override(kwargs)

        if shape_direction is None:
            shape_direction = self.limb.aim_vector
        anim = create_controller(core_name=core_name,
                                 side=side,
                                 extra_part=extra_part,
                                 shape_direction=shape_direction,
                                 shape_preset=shape_preset,
                                 scale=scale,
                                 parent=parent,
                                 matrix=matrix,
                                 line_width=line_width,
                                 rotate_order=rotate_order,
                                 transform_type=transform_type,
                                 naming_convention=self.convention,
                                 always_on_top=always_on_top)
        self.connect_multi(anim, pymonk_type)

        pm.select(clear=True)

        # controller tags
        self._add_controller_tag(anim, parent_anim)

        if color:
            set_anim_color(f'{anim}', color)

        kwargs = {'k': False, 'cb': True, 'lock': False}
        anim.rotateOrder.set(**kwargs)
        anim.visibility.set(**kwargs)

        if level_of_detail:
            self._connect_level_of_detail(anim, level_of_detail)

        return anim

    def _create_sys_controller(
            self, extra_part: str,
            shape_direction: Union[Tuple[int], List[int]]=DEFAULT_AIM_AXIS,
            shape_preset: ShapePreset=DEFAULT_FK_CONTROLLER,
            scale: Tuple[float, float, float]=DEFAULT_SCALE,
            line_width: float=PymonkEnum.CONTROLLER_WIDTH,
            parent: Optional[Transform]=None,
            matrix: Optional[List[float]]=MAYA_IDENTITY,
            transform_type=DEFAULT_TRANSFORM_TYPE,
            rotate_order: RotateOrder=RotateOrder.XYZ,
            pymonk_type: CustomAttribute=LimbAttribute.FK_ANIMS) -> Transform:
        """
        Create a locator named after label and side.
        Args:
            extra_part: extra string to be added to the name after side and
            limb_name.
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
        controller = create_sys_controller(core_name=self.naming.core_name,
                                           extra_part=extra_part,
                                           shape_direction=shape_direction,
                                           shape_preset=shape_preset,
                                           scale=scale, parent=parent,
                                           matrix=matrix,
                                           line_width=line_width,
                                           rotate_order=rotate_order,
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
            self, extra_part: str,
            shape_direction: Union[tuple, list]=DEFAULT_AIM_AXIS,
            shape_preset: ShapePreset=DEFAULT_FK_CONTROLLER,
            scale=DEFAULT_SCALE,
            parent: Transform=None,
            matrix: List[float]=MAYA_IDENTITY,
            pymonk_type=LimbAttribute.SYSTEM_NODES) -> Transform:
        """
        Create a locator named after label and side attributes.
        Args:
            extra_part: extra string to be added to the name after side and
            limb_name.
            shape_direction:
            shape_preset: name of the shape preset ('Circle', 'Cube', etc...)
            parent: transform parent (optional)
            matrix: transform matrix (optional)
            pymonk_type:

        Returns:
            Transform node
        """
        preset_curve = create_preset_curve(core_name=self.naming.core_name,
                                           side=self.naming.side,
                                           extra_part=extra_part,
                                           shape_direction=shape_direction,
                                           shape_preset=shape_preset,
                                           scale=scale,
                                           parent=parent, matrix=matrix)
        self.connect_multi(preset_curve, pymonk_type)
        pm.select(clear=True)
        return preset_curve

    def _create_group(
            self, extra_part: str, parent: Transform=None,
            name_override: str=None,
            pymonk_type: CustomAttribute=LimbAttribute.SYSTEM_NODES) \
            -> Transform:
        """
        Create a group named after side and label with given name as
        extra_part string.
        Args:
            extra_part: name of the group. This string will be added after the
            side and limb_name, but before group suffix.
            parent: optional parent transform
            name_override: optional name_override to bypass the self.name_args.
            pymonk_type: type of RootPymelLimb element to be connected to.
            Default is LimbAttribute.SYSTEM_NODES (optional).

        Returns:
            Newly created group transform.
        """
        LOGGER.info(f'pymonk_type: {pymonk_type}')
        new_group = self._create_node(item_type=RigDagType.GROUP,
                                      extra_part=extra_part,
                                      parent=parent,
                                      name_override=name_override,
                                      pymonk_type=pymonk_type)
        return new_group

    def _create_left_handed_group(
            self, extra_part: str, parent: Transform=None,
            name_override: str=None,
            pymonk_type: CustomAttribute=LimbAttribute.SYSTEM_NODES) \
            -> Transform:
        LOGGER.info(f'pymonk_type: {pymonk_type}')
        new_group = self._create_group(
                extra_part=f'{extra_part}_left_handed_scale', parent=None,
                name_override=name_override, pymonk_type=pymonk_type)

        cmds.setAttr(f'{new_group}.sx', -1)  # to do after parenting children?
        cmds.parent(str(new_group), str(parent))

        return new_group

    def _create_null(
            self, extra_part: str, parent: Transform=None,
            matrix: List[float]=MAYA_IDENTITY,
            rotate_order: RotateOrder=RotateOrder.XYZ,
            pymonk_type: CustomAttribute=LimbAttribute.SYSTEM_NODES) \
            -> Transform:
        """
        Create a null named after side and label with given
        name as extra_part string.
        Args:
            extra_part: name of the group. This string will be added after the
        side and limb_name, but before group suffix.
            parent: optional parent transform
            matrix: matrix list
            pymonk_type: type of RootPymelLimb element to be connected
        to. Default is Ae.SYSTEM_NODES (optional)

        Returns:
            Newly created null transform.
        """
        new_null = self._create_node(item_type=RigDagType.NULL,
                                     extra_part=extra_part,
                                     parent=parent,
                                     rotate_order=rotate_order,
                                     pymonk_type=pymonk_type)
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
        name = self.get_name(MayaDgType.SET, core_name=core_name, side=side,
                             extra_part=attr_name)
        anims = self.limb.elements.get_multi(attr_name)
        anim_set = pm.sets(anims, n=name)
        self.connect_multi(anim_set, pymonk_type)
        return anim_set

    def _create_protected_group(self, core_name, parent=None, lock=False):
        group_name = self.get_name(RigDagType.GROUP, core_name=core_name)
        protected_grp = dag_node(group_name,
                                 transform_type=MayaXform.TRANSFORM,
                                 parent=parent)
        LOGGER.info(f'protected_grp: {protected_grp}')
        LOGGER.info(f'pm.objectType(protected_grp): '
                    f'{pm.objectType(protected_grp)}')
        assert pm.objectType(protected_grp) == MayaXform.TRANSFORM.value
        self.connect_multi(protected_grp, LimbAttribute.PROTECTED_ELEMENTS)
        if lock:
            pm.lockNode(protected_grp, lock=lock)
        return protected_grp

    def _init_rig_root_grp(self, core_name='rig_root'):
        if not self.rig_root_grp:
            rig_root_grp = self._create_protected_group(core_name, parent=None)
            self.connect_single(rig_root_grp, RootLimbAttribute.RIG_ROOT_GRP)
        rig_root_grp = self.rig_root_grp

        rig_root_grp_name = self.get_name(RigDagType.GROUP,
                                          core_name=core_name, extra_part=None)
        if not pm.objExists(rig_root_grp_name):
            raise PymonkException(f'Expected a rig_root_grp, name: '
                                  f'{rig_root_grp_name}, got: {rig_root_grp}.')
        if pm.objExists(rig_root_grp_name) and not rig_root_grp:
            LOGGER.info(f'objExists rig_root_grp_name {rig_root_grp_name} and '
                        f'not rig_root_grp: {rig_root_grp}.')
            rig_root_grp = pm.PyNode(rig_root_grp_name)
            self.connect_single(rig_root_grp, RootLimbAttribute.RIG_ROOT_GRP)
        assert pm.objExists(rig_root_grp), (f'Expected an existing '
                                            f'global_rig_root_grp, got: '
                                            f'{rig_root_grp}.')

    def _init_global_msh_grp(self):
        rig_root_grp = self.root.rig_root_grp
        msh_grp = self.root.msh_grp
        if not msh_grp:
            msh_grp = self._create_global_group('msh', parent=rig_root_grp,
                    pymonk_type=RootLimbAttribute.GLOBAL_MOD_GRPS)
            self.connect_single(msh_grp, LimbAttribute.MSH_GRP)
        msh_grp = self.root.msh_grp
        rig_root_grp = self.root.rig_root_grp
        if not msh_grp.getParent() == rig_root_grp:
            pm.parent(msh_grp, rig_root_grp)

    def _init_limbs_grp(self, core_name='limbs'):
        limbs_grp_name = self.get_name(core_name=core_name,
                                       item_type=RigDagType.GROUP,
                                       extra_part=None)
        if not pm.objExists(limbs_grp_name):
            limbs_grp = self._create_protected_group(
                    core_name, parent=self.root.rig_root_grp)
            self.connect_single(limbs_grp, RootLimbAttribute.LIMBS_GRP)
        elif pm.objExists(limbs_grp_name) and not self.root.limbs_grp:
            # self.limb.limbs_grp = pm.PyNode(limbs_grp_name)
            self.connect_single(limbs_grp_name, RootLimbAttribute.LIMBS_GRP)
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
                                            parent=self.root_system_grp)
            self.connect_single(system_grp, LimbAttribute.SYSTEM_GRP)
        if not self.limb_system_grp:
            raise RuntimeError(f'Expected a system_grp, got: '
                               f'{self.limb_system_grp}')

    def _init_global_skin_grp(self):
        if not self.root.skin_grp:
            skin_grp = self._create_global_group('skin',
                                                 parent=self.root.system_grp)
            self.connect_single(skin_grp, LimbAttribute.SKIN_GRP)

    def _init_global_remote_skin_grp(self):
        if not self.root.remote_skin_grp:
            remote_skin_grp = self._create_global_group(
                    'remote_skin', parent=self.root.skin_grp)
            self.connect_single(remote_skin_grp, LimbAttribute.REMOTE_SKIN_GRP)

    def _init_global_blend_skin_grp(self):
        if not self.root.blend_skin_grp:
            blend_skin_grp = self._create_global_group(
                    'blend_skin', parent=self.root.skin_grp)
            self.connect_single(blend_skin_grp, LimbAttribute.BLEND_SKIN_GRP)

    def _init_global_anim_grp(self):
        if not self.root.anim_grp:
            anim_grp = self._create_global_group('anim',
                                                 parent=self.root.rig_root_grp)
            self.connect_single(anim_grp, LimbAttribute.ANIM_GRP)

    def _lock_fk_axes(self):
        """
        Lock aim and up axes rotations. Mostly used with Ik Limbs.
        Returns:

        """
        fk_anims = self.limb.fk_anims
        amount = len(fk_anims)
        if not amount == 2:
            raise SegmentsError(f'Expected 2 fk_anims from limb: {self.limb}, '
                                f'got: {amount}.')
        fk_anim = fk_anims[1]  # knee or elbow
        LOGGER.info('Locking fk_axes...')
        for axis in (self.limb.abs_aim_axis_name,
                     self.limb.abs_up_axis_name):
            attribute = f'{fk_anim}.r{axis}'
            LOGGER.info(f'attribute: {attribute}')
            cmds.setAttr(attribute, lock=True)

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
            all_skin_set_name = self.get_name(MayaDgType.OBJECT_SET,
                                              core_name='all_skin',
                                              side=SideName.CENTER)
            if not pm.objExists(all_skin_set_name):
                # initialize all_skin_set
                self.all_skin_set = pm.sets(geometries, n=all_skin_set_name)
            else:
                LOGGER.info('all_skin_set was not linked to root. '
                            'Connecting it.')
                self.all_skin_set = pm.PyNode(all_skin_set_name)
                pm.sets(self.all_skin_set, addElement=geometries)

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
        add = self._create_node(MayaDgType.ADD_DOUBLE_LINEAR, extra_part)
        pm.connectAttr(attribute1, add.input1)
        pm.connectAttr(attribute2, add.input2)
        return add.output

    def _operate_two_attributes(self, attribute1: Attribute,
                                attribute2: Attribute, extra_part: str,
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
        node_type = get_node_type_from_operation(operation)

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
            best_fk_parent = get_best_fk_anim_parent(parent)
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
        negate_mdl = self._create_node(MayaDgType.MULT_DOUBLE_LINEAR,
                                       extra_part=f'negated_{attr_to_negate}')
        negate_mdl.input1.set(-1)
        pm.connectAttr(attr_to_negate, negate_mdl.input2)
        return negate_mdl.output

    def _check_root_model_parent(self, sign=''):
        """TODO - make this a pytest instead"""
        root_limb = recursively_get_root_limb(self.limb)
        root_model_parent = root_limb.model.getParent()
        assert root_model_parent == root_limb.limbs_grp, (
            f'{sign}Expected {self.limbs_grp} to be {self.root.model}\'s '
            f'parent, got: {root_model_parent}.')

    def _offset_item_along_axis(self, item, local_axis: Vector3, offset_value,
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

        # offset = [a * offset_value for a in local_axis]
        offset = local_axis.scale(offset_value)
        pm.move(*offset, item, objectSpace=True, relative=True)
        if offset_blend_attr:
            blend_md = self._create_node(MayaDgType.MULTIPLY_DIVIDE,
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
        rv = self._create_node(MayaDgType.REMAP_VALUE, extra_part=extra_part)
        input_attr.connect(rv.inputValue)
        rv.inputMin.set(in_min)
        rv.inputMax.set(in_max)
        rv.outputMin.set(out_min)
        rv.outputMax.set(out_max)
        return rv.outValue

    def _create_global_group(
            self, core_name: str, extra_part: str=None, parent: Transform=None,
            pymonk_type: CustomAttribute=RootLimbAttribute.GLOBAL_GROUPS) \
            -> Transform:
        """
        Create a single group that does not automatically hold the limbs name.
        Args:
            core_name: core name of the new group
            extra_part:
            parent:
            pymonk_type: type of RootPymelLimb element to be connected to.
            Default is Ae.SYSTEM_NODES (optional)

        Returns:
            Newly created group transform.

        """
        group_name = self.get_name(core_name=core_name,
                                   item_type=RigDagType.GROUP,
                                   extra_part=extra_part)
        global_group = None
        try:
            global_group = pm.PyNode(group_name)
            raise ExistingGlobalGroupError(
                f'A node named {group_name} already '
                f'exists: {global_group} '
                f'({type(global_group)}).')
        except pm.MayaNodeError:
            # global_group = pm.createNode('transform', n=group_name,
            #                              parent=parent)
            global_group = dag_node(group_name,
                                    transform_type=MayaXform.TRANSFORM,
                                    parent=parent)
        except ExistingGlobalGroupError as e:
            LOGGER.warning(str(e))
        except Exception:
            raise
        LOGGER.debug(f'global_group: {global_group}')
        self.root.elements.connect.multi(global_group, pymonk_type)
        return global_group
    # endregion

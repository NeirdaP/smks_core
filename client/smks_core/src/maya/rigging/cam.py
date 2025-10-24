# Pymel
import pymel.core as pm
from maya import cmds
from pymel.core.nodetypes import Transform

# Core - Logging
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.colors.utils import get_rgb_code_from_name
from smks_core.src.maya.create.locator import create_locator
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.utils import check_convention

# Core - Maya - Nodes
from smks_core.src.maya.nodes.attributes.attribute_types import (SeparatorAttr,
                                                                 DoubleAttr,
                                                                 BoolAttr)
from smks_core.src.maya.nodes.attributes.connections import break_connections
from smks_core.src.maya.nodes.attributes.constants import XFORM_ATTRIBUTES
from smks_core.src.maya.nodes.attributes.lock import lock_attributes
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute
from smks_core.src.maya.nodes.create import dag_node, create_controller
from smks_core.src.maya.nodes.dag.hierarchy import add_null
from smks_core.src.maya.nodes.dag.object_sets import add_items_to_object_set
from smks_core.src.maya.nodes.dag.shapes.colors.utils import set_color
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.nodes.xforms.cmds import TRANSFORM_TYPES

# Core - Maya - Rigging
from smks_core.src.maya.rigging.constants import DEFAULT_TRANSFORM_TYPE
from smks_core.src.maya.rigging.constraint_switches import (
    add_constraint_switch)


class CamRigger:
    """
    Rig a given camera (or create a new one) with controllers and optional
    aim function
    """
    def __init__(self, selection_set_name: str=None, cam=None,
                 scale=15, aim_system=False,
                 naming_convention=DEFAULT_NAMING_CONVENTION):

        self._selection_set_name = selection_set_name
        check_convention(naming_convention)
        self.naming_convention = DEFAULT_NAMING_CONVENTION

        self.transform_type = DEFAULT_TRANSFORM_TYPE
        self.default_cam_name = self.naming_convention.get_name(
            core_name='', item_type=MayaShapeType.CAMERA, side=None)
        self.scale_ratio = scale
        self.scale = (self.scale_ratio,) * 3

        self.aim_system = aim_system
        LOGGER.info('aim_system: {}'.format(aim_system))
        LOGGER.info('self.aim_system: {}'.format(self.aim_system))

        self._cam = cam
        LOGGER.debug('self.cam: {}'.format(self.cam))

        self._position_anim = None
        self._offset_anim = None
        self._pan_anim = None
        self._tilt_anim = None
        self._swing_anim = None
        self._focus_anim = None
        self._aim_anim = None
        self._up_anim = None
        self._position_null = None
        self._distance_tool = None
        self._distance_tool_shape = None
        self._center_loc = None
        self._focus_loc = None
        self._focus_null = None
        self._aim_null = None
        self._up_null = None
        self._aim_display_null = None
        self._constraint_null = None

        self.rig_cam()

    # region Properties
    @property
    def selection_set_name(self):
        return self._selection_set_name

    @property
    def position_anim(self) -> Transform:
        return self._position_anim

    @property
    def position_anim_name(self) -> str:
        return str(self._position_anim)

    @property
    def offset_anim(self):
        return self._offset_anim

    @property
    def pan_anim(self):
        return self._pan_anim

    @property
    def tilt_anim(self):
        return self._tilt_anim

    @property
    def swing_anim(self):
        return self._swing_anim

    @property
    def focus_anim(self):
        return self._focus_anim

    @property
    def aim_anim(self):
        return self._aim_anim

    @property
    def up_anim(self):
        return self._up_anim

    @property
    def position_null(self):
        return self._position_null

    @property
    def distance_tool(self):
        return self._distance_tool

    @property
    def distance_tool_shape(self):
        return self._distance_tool_shape

    @property
    def center_loc(self):
        return self._center_loc

    @property
    def focus_loc(self):
        return self._focus_loc

    @property
    def focus_null(self):
        return self._focus_null

    @property
    def aim_null(self):
        return self._aim_null

    @property
    def up_null(self):
        return self._up_null

    @property
    def aim_display_null(self):
        return self._aim_display_null

    @property
    def constraint_null(self):
        return self._constraint_null

    @property
    def cam(self):
        if not self._cam:
            self.create_cam()
        else:
            self.check_cam()

        return self._cam

    @cam.setter
    def cam(self, cam):
        self._cam = cam

    @property
    def cam_shape(self):
        return self.get_item_shape(self.cam)

    @property
    def focus_loc_shape(self):
        return self.get_item_shape(self.focus_loc)

    @property
    def focus_point(self):
        return [a * b for a, b in zip(self.scale, (0, 0, -4))]

    @property
    def up_point(self):
        return [a * b for a, b in zip(self.scale, (0, 4, 0))]
    # endregion

    # region Static Methods
    @staticmethod
    def get_item_shape(item):
        shapes = pm.listRelatives(item, shapes=True)
        if not shapes:
            raise RuntimeError(f'item {item} has no shape.')
        if not len(shapes) == 1:
            raise RuntimeError(f'item {item} has more than one shape '
                               f'({len(shapes)}).')
        return shapes[0]

    @staticmethod
    def parent_dict(input_dict):
        for parent, children in input_dict.items():
            pm.parent(children, parent)
    # endregion

    # region Public Methods
    def check_cam(self):
        """Check if given cam exists and is valid."""

        # Check cam input
        cam_shapes = []
        if not self._cam:
            raise RuntimeError('No self.cam provided.')
        else:
            # Check if cam exists
            LOGGER.debug(f"Checking given cam: '{self._cam}'...")
            if not pm.objExists(self._cam):
                raise RuntimeError(f'Given cam "{self._cam}" does not exist!')
            else:
                cam_type = pm.objectType(self._cam)
                LOGGER.debug(f'cam_type: {cam_type}')
                if cam_type in TRANSFORM_TYPES:
                    LOGGER.debug(f'{SPACE}cam_type is one of the '
                                 f'TRANSFORM_TYPES')
                    cam_shapes = pm.listRelatives(self._cam, shapes=True)
                    if not cam_shapes:
                        raise RuntimeError('Given cam have no shape!')

                elif cam_type == 'camera':
                    LOGGER.warning(f"{SPACE}Given cam happens to be a "
                                   f"'cameraShape'.")
                    cam_shapes.append(str(self._cam))
                    self._cam = pm.listRelatives(self._cam, parent=True)[0]
                    LOGGER.warning(f"{SPACE * 2}Using it's transform "
                                   f"'{self._cam}' instead.")
                else:
                    raise RuntimeError(f'Unsupported camera type: {cam_type}')

        LOGGER.debug(f"{SPACE}Given cam '{self._cam}' is valid.")

    def clear_cam_inputs(self):
        for attr in [self.cam + '.' + at for at in XFORM_ATTRIBUTES]:
            break_connections(attr)

    def create_cam(self):
        LOGGER.debug('{}Creating new cam...'.format(SPACE))
        self.cam = dag_node(transform_type=self.transform_type,
                            shape_type=MayaShapeType.CAMERA,
                            name=self.default_cam_name)
        pm.setAttr(self.cam_shape.locatorScale, self.scale_ratio)

    def add_aim(self):
        settings = (('aim', ShapePreset.CIRCLE, 'green', 1),
                    ('up', ShapePreset.FOCUS, 'red', .3))
        anims = []
        for name, preset, color_name, scale_factor in settings:
            LOGGER.debug('{}- name'.format(SPACE))
            anim_scale = [_ * scale_factor for _ in self.scale]
            anim = create_controller(
                    core_name=name,
                    naming_convention=DEFAULT_NAMING_CONVENTION,
                    scale=anim_scale,
                    shape_direction=(0, 0, 1),
                    shape_preset=preset,
                    transform_type=self.transform_type)
            anim_name = str(anim)
            color = get_rgb_code_from_name(color_name)
            set_color(anim_name, color)
            anims.append(anim)
        self._aim_anim = anims[0]
        self._up_anim = anims[1]
        pm.xform(self.aim_anim, ws=True, t=self.focus_point)
        # pm.parent(self.aim_anim, w=True)
        # self.insert_parent(self.focus_anim, self.aim_anim)

        # self.offset_anim = None
        LOGGER.debug('offset_anim: {}'.format(self.offset_anim))
        # Aim Null
        LOGGER.debug('Adding null to aim_anim...')
        self._aim_null = add_null(self.aim_anim)
        LOGGER.debug('Parenting aim_null to offset_anim...')
        # self.aim_null = pm.parent(self.aim_null, self.offset_anim)[0]
        # pm.setAttr('.'.join([self.aim_null, 'tz']), -5)

        # Up Null
        LOGGER.debug('Adding null to up_anim...')
        self._up_null = add_null(self.up_anim)
        # LOGGER.debug('Parenting up_null to offset_anim...')
        # self.up_null = pm.parent(self.up_null, self.offset_anim)[0]
        # pm.setAttr('.'.join([self.up_null, 'ty']), 5)
        pm.xform(self.up_null, ws=True, t=self.up_point)
        # self.up_point

        self._aim_display_null = add_null(self.aim_null, extra_part='display')
        LOGGER.info(f'self.aim_display_null: {self.aim_display_null}')
        # self.up_null = pm.parent(self.up_null, self.aim_display_null)[0]

        # Display
        # add_attr(
        #     self.position_anim, attr_type='separator', ln='aim_feature')
        # aim_display_attr = add_attr(
        #     self.position_anim, 'bool', 'aim', dv=0)
        # pm.connectAttr(
        #     aim_display_attr, '.'.join([self.aim_display_null, 'v']))

        LOGGER.debug('{}self.cam: {}'.format(SPACE, self.cam))

        self._constraint_null = add_null(self.pan_anim)

        aim_constraints = pm.aimConstraint(
            self.aim_anim,
            self.constraint_null,
            aimVector=(0, 0, -1),
            upVector=(0, 1, 0),
            worldUpType='object',
            worldUpObject=self.up_anim,
            mo=False)

        pm.parentConstraint(self.aim_anim, self.focus_null)

        LOGGER.debug('aim_constraints: {}'.format(aim_constraints))
        aim_constraint = aim_constraints[0]
        LOGGER.debug('aim_constraint: {}'.format(aim_constraint))

        for anim, null in (
                (self.aim_anim, self.aim_null), (self.up_anim, self.up_null)):
            add_constraint_switch(
                constraint_types=['parent'],
                leader_items=[
                    'World', self.position_anim, self.offset_anim],
                constrained_items=[null],
                control_object=anim,
                default_leader_index=2,
                maintain_offset=True)

        # hierarchy = {
        #     self.aim_display_null: [self.up_null, self.aim_null],
        #     # self.offset_anim: [self.up_null, ],
        #     # self.aim_anim: [self.focus_anim, ],
        # }
        LOGGER.info('self.aim_display_null: {}'.format(self.aim_display_null))
        LOGGER.info('self.up_null: {}'.format(self.up_null))
        LOGGER.info('self.aim_null: {}'.format(self.aim_null))
        pm.parent(self.up_null, self.aim_null, self.aim_display_null)
        # self.parent_dict(hierarchy)

    def add_focus(self):
        pm.xform(self.focus_anim, ws=True, t=self.focus_point)

        focus_system_grp = pm.createNode('transform',
                                         name='focus_distance_system_grp')
        # focus_system_grp = pm.parent(focus_system_grp, self.cam)[0]
        pm.setAttr('{}.v'.format(focus_system_grp), False)

        locators = []
        for point in ('center', 'focus'):
            # locator = create_items.create_locator(name=point + '_loc')
            locator = create_locator(core_name=point,
                                     naming_convention=self.naming_convention,
                                     parent=self.cam)
            # pm.parent(locator, self.cam)
            locators.append(locator)
        self._center_loc, self._focus_loc = locators
        # pm.setAttr('{}.visibility'.format(self.focus_loc), False)
        self.focus_loc.visibility.set(False)
        pm.parent(self.focus_loc, self.focus_anim, r=True)
        self._focus_null = add_null(self.focus_anim)

        # pm.setAttr('{}.localScaleZ'.format(self.focus_loc_shape), 0)
        self.focus_loc_shape.localScaleZ.set(0)

        self._distance_tool_shape = pm.distanceDimension(
            sp=(0, 0, 0), ep=self.focus_point)
        self._distance_tool = pm.listRelatives(
            self.distance_tool_shape, p=True)[0]
        LOGGER.debug('distance_tool: {}'.format(self.distance_tool))
        LOGGER.debug(
            'distance_tool_shape: {}'.format(self.distance_tool_shape))

        for attr in ('focusDistance', 'centerOfInterest'):
            pm.connectAttr(
                self.distance_tool_shape.distance,
                self.cam_shape + '.' + attr, f=True)

        for attr in ('focalLength', 'fStop'):
            cam_attr = pm.PyNode(f'{self.cam_shape}.{attr}')
            # new_attr = add_attr(self.offset_anim, 'double', attr,
            #                     dv=cam_attr.get())

            new_attr = add_model_attribute(self.position_anim_name,
                                           DoubleAttr(attr,
                                                      keyable=True,
                                                      dv=cam_attr.get()))
            pm.connectAttr(new_attr, cam_attr)

        # self.center_loc, self.distance_tool = pm.parent(
        #     self.center_loc, self.distance_tool, focus_system_grp)
        hierarchy = {
            focus_system_grp: [self.center_loc, self.distance_tool],
            self.cam: [focus_system_grp, ],
        }
        self.parent_dict(hierarchy)

    def add_display_attrs(self):
        position_anim = self.position_anim_name
        if not cmds.objExists(position_anim):
            raise ValueError(f'Expected a position_anim, got: {position_anim}')
        # add_attr(self.position_anim, 'separator', 'display_ctrls')
        add_model_attribute(position_anim, SeparatorAttr('display_ctrls',
                                                         channel_box=True))
        settings = [('camera', self.cam), ('focus', self.focus_anim)]
        if self.aim_system:
            settings.append(['aim', self.aim_display_null])

        for n, target in settings:
            # new_attr = add_attr(self.position_anim, 'bool', n, dv=1)
            new_attr = add_model_attribute(position_anim,
                                           BoolAttr(n, keyable=True, dv=1))
            pm.connectAttr(new_attr, target.visibility)

    def lock_attrs(self):
        """
        Lock every transform attr of the specified items, except for specified
        exception attr.
        """
        LOGGER.debug(f'self.pan_anim: {self.pan_anim}')
        LOGGER.debug(f'self.tilt_anim: {self.tilt_anim}')
        LOGGER.debug(f'self.cam: {self.cam}')
        LOGGER.debug(f'self.center_loc: {self.center_loc}')
        LOGGER.debug(f'self.focus_loc: {self.focus_loc}')
        exceptions = {self.pan_anim: 'ry',
                      self.tilt_anim: 'rx',
                      self.swing_anim: 'rz',
                      self.focus_anim: 'tz',
                      self.cam: '',
                      self.center_loc: '',
                      self.focus_loc: ''}

        for item, exception_attr in exceptions.items():
            xform_attrs = list(XFORM_ATTRIBUTES)
            xform_attrs.append('v')
            if exception_attr:
                xform_attrs.remove(exception_attr)
            lock_attributes([f'{item}.{a}' for a in xform_attrs])

    def rig_cam(self, cam_constraint=False):
        if not self.cam:
            raise RuntimeError('No Camera given.')
        if not pm.objExists(self.cam):
            raise RuntimeError('Given cam does not exist.')

        # Create Controller
        LOGGER.debug('{}Creating new controllers...'.format(SPACE))
        anims = []
        settings = (
            ('position', ShapePreset.SQUARE, 'green', 1),
            ('offset', ShapePreset.CIRCLE, 'yellow', 1),
            ('pan', ShapePreset.PAN, 'blue', 1),
            ('tilt', ShapePreset.TILT, 'red', 1),
            ('swing', ShapePreset.CIRCLE, 'yellow', .4),
            ('focus', ShapePreset.FOCUS, 'yellow', 1),
            # ('aim', 'Circle', 'green', 1),
            # ('up', 'Focus', 'red', .3)
        )
        parent = pm.listRelatives(self.cam, parent=True)
        for name, preset, color_name, scale_factor in settings:
            LOGGER.debug(f'{SPACE}- name')
            anim_scale = [_ * scale_factor for _ in self.scale]
            anim = create_controller(
                core_name=name,
                naming_convention=DEFAULT_NAMING_CONVENTION,
                scale=anim_scale,
                shape_direction=(0, 0, 1),
                shape_preset=preset,
                transform_type=self.transform_type)

            anim_name = str(anim)
            color = get_rgb_code_from_name(color_name)
            set_color(anim_name, color)
            if anims:
                LOGGER.debug(f'{SPACE * 2}Parenting {anim} to {anims[-1]}...')
                anim = pm.parent(anim, anims[-1])[0]
            anims.append(anim)
        self._position_anim = anims[0]
        self._offset_anim = anims[1]
        self._pan_anim = anims[2]
        self._tilt_anim = anims[3]
        self._swing_anim = anims[4]
        self._focus_anim = anims[5]

        for anim in (self.position_anim, self.offset_anim):
            anim.rotateOrder.set(2)

        # Hierarchy
        LOGGER.debug('Adding null to position_anim...')
        self._position_null = add_null(self.position_anim)

        # Applying cam matrix to position_null
        matrix = pm.xform(self.cam, q=True, ws=True, matrix=True)
        pm.xform(self.position_null, ws=True, matrix=matrix)

        # Remove anim
        self.clear_cam_inputs()

        # Re-parent if cam had one
        if parent:
            pm.parent(self.position_null, parent)

        if cam_constraint:
            pm.parentConstraint(self.swing_anim, self.cam)
        else:
            self.cam = pm.parent(self.cam, self.swing_anim)[0]

        self.add_focus()
        if self.aim_system:
            LOGGER.info('Adding Aim System...')
            self.add_aim()
        self.add_display_attrs()
        self.lock_attrs()
        if self.selection_set_name:
            add_items_to_object_set([str(self.cam)], self.selection_set_name)
        LOGGER.info('Rig Cam Done.')

        return self.position_anim
    # endregion


@undoable
def rig_cams(selection_set_name: str, cams=None, aim_system=False):
    pm.select(clear=True)
    if cams:
        for cam in cams:
            CamRigger(selection_set_name, cam, aim_system=aim_system)
    else:
        CamRigger(selection_set_name, aim_system=aim_system)

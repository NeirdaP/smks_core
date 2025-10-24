"""Shaders Module."""

# Standard Libraries
import os
from enum import Enum

# Maya
from maya import cmds

# Pymel
import pymel.core as pm

# Core
from smks_core.src.exceptions import ReferencedShadingError, SupaException

# Core - Logging
from smks_core.src.smks_utils.logging.utils import get_
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.nodes.attributes.connections import get_connections
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.ui.messages import mPrint
from smks_core.src.maya.pymel.virtual_instances.get import get_pm_types

# Core - Python
from smks_core.src.smks_utils.python.lists import extract_digits
from smks_core.src.smks_utils.python.object_types import check_type


class ShaderType(Enum):
    ANISOTROPIC = 'anisotropic'
    LAMBERT = 'lambert'
    BLINN = 'blinn'
    PHONG = 'phong'
    PHONG_E = 'phongE'
    SURFACE_SHADER = 'surfaceShader'
    LAYERED_SHADER = 'layeredShader'
    RAMP_SHADER = 'rampShader'


SHADER_TYPES = (ShaderType.LAMBERT.value,
                ShaderType.BLINN.value,
                ShaderType.PHONG.value)

PM_SHADER_TYPES = get_pm_types(SHADER_TYPES)

"""
>>> shdr, sg = createSurfaceShader( 'blinn' )
>>> shdr
nt.Blinn(u'blinn1')
>>> sg
nt.ShadingEngine(u'blinn1SG')
>>> s,h = polySphere()
>>> s
nt.Transform(u'pSphere1')
>>> sets( sg, forceElement=s ) # add the sphere
"""


def get_shading_group(shader: str=None):
    """Get the corresponding shadingGroup from a shader's name."""
    if not shader:
        LOGGER.warning(f'shader: {shader}')
        raise RuntimeError('Please provide an existing shader name.')
    if cmds.objExists(shader):
        connected_shading_engines = cmds.listConnections(shader, d=True,
                                                         et=True,
                                                         t='shadingEngine')
        if connected_shading_engines:
            if len(connected_shading_engines) != 1:
                for sg in connected_shading_engines:
                    if sg == 'initialShadingGroup':
                        LOGGER.info('Returning initialShadingGroup...')
                        return sg
                raise RuntimeError(f'{len(connected_shading_engines)} '
                                   f'connected_shading_engines have been '
                                   f'found!')
            else:
                return connected_shading_engines[0]
    raise SupaException(f'Unable to get any shading_group from: {shader}.')

def _check_shader(shader):
    """
    Args:
        shader:

    Raises:
        NameError: if shader does not exist
        TypeError: if shader is not of a shader type
    """
    if not cmds.objExists(shader):
        raise NameError(f"No item named '{shader}' exists.")
    if cmds.objectType(shader) not in SHADER_TYPES:
        raise TypeError(f"Expected a shader ({SHADER_TYPES}), got: "
                        f"'{type(shader)}'.")


def _check_shapes(shapes: list[str]):
    """
    Prevent the assignation of a dead referenced shader
    Args:
        shapes: list of shape names

    Raises:
        ReferencedShadingError: if any shape is connected to a reference node.
    """
    for shape in shapes:
        for connection in get_connections(f'{shape}.instObjGroups'):
            LOGGER.info(f'{get_(1)}- {connection} ('
                        f'{cmds.objectType(connection)})')
            if cmds.objectType(connection) == 'reference':
                mPrint(shape)
                raise ReferencedShadingError(
                        f'shape "{shape}" is connected to a referenced '
                        f'shader that seem to no longer exist.\nPlease remove '
                        f'"failed connectAttr" reference edits concerning '
                        f'that shape from the Reference Editor.',
                        reference=connection, shape=shape)


def assign_shader_to_items(shapes: list[str], shader: str):
    """
    Assign the shader to the given shapes.

    arguments:
        objList: list of objects or faces
        shader: Name of the shader to assigne on every object.
    """
    _check_shapes(shapes)
    _check_shader(shader)
    shading_group = get_shading_group(shader)
    if shading_group:
        cmds.sets(shapes, edit=True, forceElement=shading_group)


def unassign_shader(shape, shader=None):
    """
    Un-assign shader
    Args:
        shape:
        shader:

    """
    if not shader:
        shader = get_assigned_shaders(shape)
        LOGGER.info('shader: {}'.format(shader))
    if not shader:
        raise RuntimeError(
            'No shader seems to be assigned to shape:\n{}{}'.format(
                SPACE, shape))
    shading_group = get_shading_group(shader)
    LOGGER.info('shading_group: {}'.format(shading_group))

    shape = str(shape)
    shading_group = str(shading_group)
    LOGGER.info('unassigning shape from shading_group...'.format())
    LOGGER.info('{}shape: {}({})'.format(SPACE, shading_group, type(shape)))
    LOGGER.info('{}shading group: {} ({})'.format(
        SPACE, shading_group, type(shading_group)))
    LOGGER.info("maya.cmds.sets('{}', rm='{}')".format(
        str(shape), str(shading_group)))
    cmds.sets(shape, rm=str(shading_group))


def create_shader(
        shader_type: ShaderType=ShaderType.LAMBERT,
        shader_name: str=None,
        use_existing=False) \
        -> tuple[pm.nt.ShadingDependNode, pm.nt.ShadingEngine]:
    """
    Create a new shader and return a list containing:
        [shader's name, shading engine's name]
    """
    check_type(shader_type, ShaderType, 'shader_type')
    check_type(shader_name, str, 'shader_name')
    check_type(use_existing, bool, 'use_existing')

    if not shader_name:
        shader_name = shader_type.value
    shading_engine_name = f'{shader_name}SG'

    if not use_existing:
        for item_type, name in {
                'shader': shader_name,
                'shading_engine': shading_engine_name}.items():
            if pm.objExists(name):
                raise NameError(f"An object named '{name}' already exists. "
                                f"Aborting {item_type} Creation.")
    if pm.objExists(shader_name):
        shading_node = pm.PyNode(shader_name)
        shading_engine = get_shading_group(shader_name)
    else:
        shader_name = shader_name
        shading_engine = f'{shader_name}SG'
        shading_node = pm.shadingNode(shader_type.value, asShader=True,
                                      name=shader_name)
        shading_engine = pm.sets(renderable=True, noSurfaceShader=True,
                                 empty=True, name=shading_engine)

        # Apply connections
        # pm.connectAttr(
        #     '.'.join([shading_node, 'outColor']),
        #     '.'.join([shading_engine, 'surfaceShader']),
        #     f=True)
        pm.connectAttr(shading_node.outColor, shading_engine.surfaceShader)
    return shading_node, shading_engine


def set_color(shader, color):
    # setAttr "guide_lambert.color" -type double3 1 1 0 ;
    cmds.setAttr('.'.join([shader, 'color']), *color)


def set_incandescence(shader, color):
    # setAttr "guide_lambert.color" -type double3 1 1 0 ;
    cmds.setAttr('.'.join([shader, 'incandescence']), *color)


def create_new_lambert(base_name):
    """Create a new lambert shader."""
    return create_shader(shader_type=ShaderType.LAMBERT,
                         shader_name=base_name,
                         use_existing=False)


def assign_shader(meshes: list[str],
                  shader_type: ShaderType,
                  shader_name: str,
                  use_existing: bool=False):
    """
    Assign a lambert shader to given meshes.
    """
    shading_node, shading_engine = create_shader(shader_type,
                                                 shader_name=shader_name,
                                                 use_existing=use_existing)
    if not shading_node:
        raise RuntimeError(f'Expected shading_node, got : {shading_node}.')

    if not shading_engine:
        raise RuntimeError(f'Expected shading_engine, got : {shading_engine}.')

    if type(meshes) not in (tuple, list):
        meshes = [meshes]
    assign_shader_to_items(meshes, f'{shading_node}')
    pm.sets(shading_engine, forceElement=meshes)

    return shading_node


def assign_lambert(meshes: list[str], shader_name: str, use_existing=False):
    """Assign a lambert shader to given meshes."""
    [check_type(_, str) for _ in meshes]
    return assign_shader(meshes, ShaderType.LAMBERT, shader_name,
                         use_existing=use_existing)


def connect_file_to_shader(asset_name: str, shader: str,
                           texture_file_path: str, maps_amount: int):
    """Connect a file to a shader's color attribute."""
    if not shader:
        raise RuntimeError('Please provide a shader.')

    # check if shader exists
    if not cmds.objExists(shader):
        raise RuntimeError(f"Given shader '{shader}' doesn't exist. Aborting "
                           f"file connection.")

    # check if texture file exists

    if not os.path.isfile(texture_file_path):
        raise RuntimeError(
                f"{get_(2)}Given texture_file could not be found at: '"
                f"{texture_file_path}'. Aborting file connection.")

    file = cmds.shadingNode('file', asTexture=True, name=f"{asset_name}_file")
    place_2d_texture = cmds.shadingNode(MayaDgType.PLACED_2D_TEXTURE,
                                        asUtility=True,
                                        name=f"{asset_name}_place2dTexture")
    attributes = ['coverage', 'translateFrame', 'rotateFrame', 'mirrorU',
                  'mirrorV', 'stagger', 'wrapU', 'wrapV', 'repeatUV', 'offset',
                  'rotateUV', 'noiseUV', 'vertexUvOne', 'vertexUvTwo',
                  'vertexUvThree', 'vertexCameraOne', 'uv', 'uvFilterSize']

    for attr in attributes:
        # Connect a lot of attributes between file and placed2dTexture
        cmds.connectAttr(f'{place_2d_texture}.{attr}', f'{file}.{attr}',
                         f=True)

    # Connect outAlpha (?!) to Diffuse
    # cmds.connectAttr(file+'.outAlpha', shader+'.diffuse', force=True)

    # Connect outColor (?!) to Color
    cmds.connectAttr(f'{file}.outColor', f'{shader}.color', force=True)

    # enter texture_file_path into fileTextureName
    cmds.setAttr(f'{file}.fileTextureName', texture_file_path, type="string")

    if maps_amount > 1:
        # sets the UV tiling mode to 3 UDIM (Mari)
        cmds.setAttr(f'{file}.uvTilingMode', 3)


def remove_all_shaders():
    """Remove All Shaders."""
    # Remove Anim Curves

    cmds.select(clear=True)

    shading_items = cmds.ls(typ=(ShaderType.LAMBERT,
                                 ShaderType.BLINN,
                                 ShaderType.PHONG,
                                 ShaderType.PHONG_E,
                                 ShaderType.SURFACE_SHADER,
                                 ShaderType.LAYERED_SHADER,
                                 ShaderType.RAMP_SHADER,
                                 ShaderType.ANISOTROPIC,
                                 "envFog",
                                 "lightFog",
                                 "shadingEngine",
                                 "place2dTexture",
                                 "file"))

    if len(shading_items):
        shading_clean = []

        for item in shading_items:
            if not item.endswith('_eye_geo_cgfxShaderSG'):
                shading_clean.append(item)

        for item in shading_clean:
            shading_item = str(item)

            if cmds.objExists(shading_item):
                try:
                    # delete curve
                    cmds.delete(shading_item)
                except Exception:
                    pass


def get_shader_connections(shape):
    """Return given shape's shader connections."""
    shape = pm.PyNode(shape)
    check_type(shape, pm.nt.Shape, 'shape')

    connections = pm.listConnections(shape,
                                     type=MayaDgType.SHADING_ENGINE, p=True,
                                     c=True)
    src_attrs = []
    dest_attrs = []
    ghost_shapes = []
    if not connections:
        message = 'No connections found on shape: {}'.format(shape)
        # raise RuntimeError(message)
        LOGGER.warning(message)
        ghost_shapes.append(shape)
    LOGGER.info('connections:')
    for src, dest in connections:
        LOGGER.info('{}- {} -> {}'.format(SPACE, src, dest))
        LOGGER.info('{}src.node(): {} (type: {})'.format(
            SPACE * 2, src.node(), src.node().type()))
        LOGGER.info('{}shape: {} (type: {})'.format(
            SPACE * 2, shape, shape.type()))
        LOGGER.info('{}shape is src.node(): {}'.format(
            SPACE * 2, shape is src.node()))
        LOGGER.info('{}dest.node(): {} (type: {})'.format(
            SPACE * 2, dest.node(), type(dest.node())))

        if str(src.node()) == str(shape):
            LOGGER.info('{}Adding src.node() {} to src_attrs...'.format(
                SPACE * 3, src.node()))
            src_attrs.append(src.node())
        if type(dest.node()) is pm.nt.ShadingEngine:
            LOGGER.info('{}Adding dest.node() {} to dest_attrs...'.format(
                SPACE * 3, dest.node()))
            dest_attrs.append(dest.node())

    shader_connections = []
    for src, dest in zip(src_attrs, dest_attrs):
        LOGGER.info('{} -> {}'.format(src, dest))
        shader_connections.append([src, dest])
    return shader_connections


def get_assigned_shaders(shape):
    shaders = []
    for src, dest in get_shader_connections(shape):
        connections = pm.listConnections(dest, p=False, c=True)
        for sub_src, sub_dest in connections:
            if type(sub_src) in PM_SHADER_TYPES:
                shaders.append(sub_src)

            if type(sub_dest) in PM_SHADER_TYPES:
                shaders.append(sub_dest)
    return shaders


def get_new_dest_attr(dest_attr, indent=0):
    """Return a well computed dest_attribute with proper unused index."""
    dest_attr_parts = dest_attr.split('.')
    raw_dest_attr = dest_attr.split('[')[0]
    new_parts = []
    for i, part in enumerate(dest_attr_parts):
        new_part = str(part)
        if i:
            digits = extract_digits(part)
            if digits:
                amnt = len(digits)
                if amnt > 1:
                    # raise RuntimeError(
                    #     'More than one digit has been found in part: {}'
                    #     .format(part))
                    LOGGER.warning('More than one digit has been found in part: '
                                   '{part}')
                digit = digits[0]

                new_digit = len(cmds.listAttr(raw_dest_attr, multi=True))

                sub_parts = part.split('[')
                new_part = '['.join(
                    [_.replace(str(digit), str(new_digit)) for _ in sub_parts])
        new_parts.append(new_part)
    new_dest_attr = '.'.join(new_parts)
    return new_dest_attr


def restore_shaders(items):
    """Re Apply shaders from intermediate shapes to non intermediate shapes."""
    for item in items:
        LOGGER.info('{}- item: {}'.format(SPACE, item))
        # all_shapes = cmds.listRelatives(item, shapes=True)
        all_shapes = item.getShapes()
        # no_intermediate_shapes = pm.listRelatives(
        #     item, shapes=True, noIntermediate=True)
        no_intermediate_shapes = item.getShapes(noIntermediate=True)

        intermediate_shapes = []
        for shape in all_shapes:
            if shape not in no_intermediate_shapes:
                intermediate_shapes.append(shape)

        connection_dict = {}
        LOGGER.info('{}intermediate_shapes:'.format(SPACE))
        for shape in intermediate_shapes:
            LOGGER.info('{}- {}'.format(SPACE * 2, shape))
            shader_connections = get_shader_connections(shape)
            if shader_connections:
                LOGGER.info('{}Found {} shader_connections'.format(
                    SPACE * 3, len(shader_connections)))
                connection_dict[shape] = shader_connections

        LOGGER.info(
            '{}found {} shading plugs'.format(SPACE, len(connection_dict)))
        for shape, connection in connection_dict.items():
            LOGGER.info('{}- {}'.format(SPACE * 2, shape))
            LOGGER.info('{}{}'.format(SPACE * 3, connection))

        LOGGER.info('{}no_intermediate_shapes:'.format(SPACE))
        for shape in no_intermediate_shapes:
            LOGGER.info('{}- {}'.format(SPACE * 2, shape))

            LOGGER.info('{}Connecting shader...'.format(SPACE * 3))
            # lost_shading_engine = None
            for interm_shape, connections in connection_dict.items():
                LOGGER.info('{}interm_shape: {}'.format(
                    SPACE * 4, interm_shape))
                LOGGER.info('{}connections:'.format(SPACE * 4))
                for src_attr, dest_attr in connections:
                    LOGGER.info(
                        '{}- {} -> {}'.format(SPACE, src_attr, dest_attr))
                    LOGGER.info(
                        '{}src_attr: {}'.format(SPACE * 4, src_attr))
                    src_attr_parts = str(src_attr).split('.')
                    src_attr_parts[0] = str(shape)
                    new_src_attr = '.'.join(src_attr_parts)
                    LOGGER.info('{}new_src_attr: {}'.format(
                        SPACE * 5, new_src_attr))
                    new_src_attr = pm.PyNode(new_src_attr)
                    LOGGER.info('{}new_src_attr: {} ({})'.format(
                        SPACE * 5, new_src_attr, type(new_src_attr)))

                    LOGGER.info('{}dest_attr: {}'.format(
                        SPACE * 4, dest_attr))
                    new_dest_attr = get_new_dest_attr(dest_attr, indent=5)
                    LOGGER.info('{}new_dest_attr: {}'.format(
                        SPACE * 5, new_dest_attr))

                    new_dest_attr = pm.PyNode(new_dest_attr)
                    LOGGER.info('{}new_dest_attr: {} ({})'.format(
                        SPACE * 5, new_dest_attr, type(new_dest_attr)))

                    LOGGER.info('{}Connecting {} -> {}...'.format(
                        SPACE * 4, new_src_attr, new_dest_attr))

                    # pm.connectAttr(new_src_attr, new_dest_attr, f=True)
                    shader = pm.ls(pm.listConnections(new_dest_attr,
                                                      d=False, s=True),
                                   materials=True)
                    if shader:
                        assign_shader_to_items([new_src_attr],
                                               shader[0])

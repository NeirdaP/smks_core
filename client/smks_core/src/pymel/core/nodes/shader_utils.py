from __future__ import annotations

# Pymel
from pymel import core as pm

# Core - Utils
from smks_core.src.smks_utils.python import check_type
from smks_core.src.smks_utils.logging import LOGGER, SPACE

# Core - Maya
from smks_core.src.maya.core.nodes.attributes.utils import get_new_dest_attr
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.dg.enums import ShaderType
from smks_core.src.maya.core.nodes.dg.shader_utils import (
    assign_shader_to_items, get_shading_group)

# core - Pymel
from smks_core.src.pymel.core.built_shader import BuiltShader

# Local Imports
from .constants import PM_SHADER_TYPES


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


def restore_shaders(items):
    """Re Apply shaders from intermediate shapes to non intermediate shapes."""
    for item in items:
        LOGGER.info(f'{SPACE}- item: {item}')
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
                    new_dest_attr = get_new_dest_attr(dest_attr)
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


def create_shader(shader_type: ShaderType = ShaderType.LAMBERT,
                  shading_node: str=None, use_existing=False,
                  dry: bool=False) -> BuiltShader:
    """
    Create a new shader and return a list containing:
        [shader's name, shading engine's name]
    """
    check_type(shader_type, ShaderType, 'shader_type')
    check_type(shading_node, str, 'shading_node')
    check_type(use_existing, bool, 'use_existing')

    if not shading_node:
        shading_node = shader_type.value

    shading_engine = f'{shading_node}SG'

    if not dry:
        if not use_existing:
            for item_type, name in {
                    'shader': shading_node,
                    'shading_engine': shading_engine}.items():
                if pm.objExists(name):
                    raise NameError(f"An object named '{name}' already exists."
                                    f" Aborting {item_type} Creation.")
        if pm.objExists(shading_node):
            shading_node = pm.PyNode(shading_node)
            shading_engine = get_shading_group(str(shading_node))
        else:
            shading_node = pm.shadingNode(shader_type.value, asShader=True,
                                          name=shading_node)
            shading_engine = pm.sets(renderable=True, noSurfaceShader=True,
                                     empty=True, name=shading_engine)
            pm.connectAttr(shading_node.outColor, shading_engine.surfaceShader)

    return BuiltShader(shading_node=shading_node,
                       shading_engine=shading_engine)


def create_new_lambert(base_name, dry: bool=False):
    """Create a new lambert shader."""
    return create_shader(shader_type=ShaderType.LAMBERT,
                         shading_node=base_name,
                         use_existing=False,
                         dry=dry)

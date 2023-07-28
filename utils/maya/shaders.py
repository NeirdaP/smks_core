"""Shaders Module."""
import os
from smks_core.logging import LOGGER, SPACE
import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.python import list_tools
from . import exceptions, scene
from smks_core.utils.maya.pymel_tools import get_pm_types


SHADER_TYPES = ('lambert', 'blinn', 'phong')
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


def get_shading_group(shader=None):
    """Get the corresponding shadingGroup from a shader's name."""
    if not shader:
        LOGGER.warning('shader: {}'.format(shader))
        raise RuntimeError('Please provide an existing shader name.')
    if pm.objExists(shader):
        connected_shading_engines = pm.listConnections(
            shader, d=True, et=True, t='shadingEngine')
        if connected_shading_engines:
            if len(connected_shading_engines) != 1:
                for sg in connected_shading_engines:
                    if sg.name() == 'initialShadingGroup':
                        shading_group = sg
                if not shading_group:
                    raise RuntimeError(
                        '{} connected_shading_engines have been found!'.format(
                            len(connected_shading_engines)))
            else:
                shading_group = connected_shading_engines[0]
            LOGGER.debug('Returning shading_group: {}'.format(shading_group))
            LOGGER.debug('{}type: {}'.format(SPACE, type(shading_group)))
            return shading_group


def assignObjectListToShader(objList=None, shader=None):
    """
    Assign the shader to the object list.

    arguments:
        objList: list of objects or faces
        shader: Name of the shader to assigne on every object.
    """
    # assign selection to the shader
    if not pm.objExists(shader):
        raise NameError("No item named '{}' exists.".format(shader))
    if type(shader) not in PM_SHADER_TYPES:
        raise TypeError(
            "Expected a an item of type shader ({}), got '{}'.".format(
            PM_SHADER_TYPES, type(shader))
        )

    shaderSG = get_shading_group(shader)
    LOGGER.debug('shaderSG: {}'.format(shaderSG))
    LOGGER.debug('objList: {}'.format(objList))
    if not objList:
        LOGGER.debug('{}No objects to assign shader to'.format(SPACE * 2))

    if shaderSG:
        for shape in objList:
            for connection in pm.listConnections(
                    '{}.instObjGroups'.format(shape)):
                LOGGER.info('{}- {} ({})'.format(
                    SPACE, connection, connection.type()))
                if connection.type() == 'reference':
                    LOGGER.debug('{}connection is of type: {}'.format(
                        SPACE * 2, connection.type()))
                    scene.mPrint(shape)
                    raise exceptions.ReferencedShadingError(
                        'shape "{}" is connected to a referenced shader that '
                        'seem to no longer exist.\nPlease remove "failed '
                        'connectAttr" reference edits concerning that shape '
                        'from the Reference Editor.'
                        .format(shape),
                        reference=connection,
                        shape=shape,
                        shader=shaderSG)

        # pm.sets(objList, e=True, forceElement=shaderSG)
        pm.sets(shaderSG, forceElement=objList)
    else:
        LOGGER.debug(
            '{}The provided shader didn\'t return any shaderSG'.format(
                SPACE * 3))


def unassign_shader(shape, shader=None):
    """
    Unassign shader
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
    mc.sets(shape, rm=str(shading_group))


def create_shader(shader_type='lambert', shader_name=None, use_existing=False):
    """
    Create a new shader and return a list containing:
        [shader's name, shading engine's name]
    """
    if not shader_name:
        shader_name = str(shader_type)
    shading_engine_name = str('{}SG'.format(shader_name))

    if not use_existing:
        for item_type, name in {
                'shader': shader_name,
                'shading_engine': shading_engine_name}.items():
            if pm.objExists(name):
                raise NameError(
                    "An object nammed '{}' already exists. Aborting {} "
                    "Creation.".format(name, item_type))
    if pm.objExists(shader_name):
        shading_node = pm.PyNode(shader_name)
        shading_engine = get_shading_group(shading_node)
        LOGGER.debug("{}Using existing shading_node: '{}'.".format(
            SPACE * 3, shading_node))
        LOGGER.debug("{}Using existing shading_engine: '{}'.".format(
            SPACE * 3, shading_engine))
    else:
        shader_name = (shader_name)
        shading_engine = ('{}SG'.format(shader_name))
        LOGGER.debug("{}Creating shader named: '{}'...".format(
            SPACE * 3, shader_name))

        shading_node = pm.shadingNode(
            shader_type, asShader=True, name=shader_name)

        shading_engine = pm.sets(
            renderable=True, noSurfaceShader=True, empty=True,
            name=shading_engine)

        # Apply connections
        # pm.connectAttr(
        #     '.'.join([shading_node, 'outColor']),
        #     '.'.join([shading_engine, 'surfaceShader']),
        #     f=True)
        pm.connectAttr(shading_node.outColor, shading_engine.surfaceShader)

        LOGGER.debug("{}Created shading_node: '{}'.".format(
            SPACE * 3, shading_node))
        LOGGER.debug("{}Created shading_engine: '{}'.".format(
            SPACE * 3, shading_engine))

    LOGGER.debug('shader_name: {}'.format(shader_name))
    LOGGER.debug('shading_engine: {}'.format(shading_engine))

    return [shading_node, shading_engine]


def set_color(shader, color):
    # setAttr "guide_lambert.color" -type double3 1 1 0 ;
    mc.setAttr('.'.join([shader, 'color']), *color)


def set_incandescence(shader, color):
    # setAttr "guide_lambert.color" -type double3 1 1 0 ;
    mc.setAttr('.'.join([shader, 'incandescence']), *color)


def create_new_lambert(base_name):
    """Create a new lambert shader."""
    return create_shader(shader_type='lambert', shader_name=base_name)


def assign_shader(meshes, shader_type, shader_base_name, use_existing=False):
    """
    Assign a lamber shader to given meshes.
    """
    LOGGER.debug('assigning shader...')
    LOGGER.debug('{}meshes: {}'.format(SPACE, meshes))
    LOGGER.debug('{}shader_type: {}'.format(SPACE, shader_type))
    LOGGER.debug('{}shader_base_name: {}'.format(SPACE, shader_base_name))
    shading_node, shading_engine = create_shader(
        shader_type, shader_base_name, use_existing)
    if not shading_node:
        raise RuntimeError("shading_node: '{}' doesn't exist...".format(
            shading_node))

    if not shading_engine:
        raise RuntimeError("shading_engine: '{}' doesn't exist...".format(
            shading_engine))

    if type(meshes) not in (tuple, list):
        LOGGER.debug(
            "Expected a 'meshes' argument of type 'tuple' or 'list', got '{}'."
            " Converting it to a tuple.".format(type(meshes)))
        meshes = [meshes]
    assignObjectListToShader(meshes, shading_node)
    pm.sets(shading_engine, forceElement=meshes)

    return shading_node


def assign_lambert(meshes, shader_base_name, use_existing=False):
    """Assign a lambert shader to given meshes."""
    shader = assign_shader(meshes, 'lambert', shader_base_name,
                           use_existing=use_existing)
    LOGGER.debug(f'shader ({type(shader)}): {shader}')
    return shader


def connect_file_to_shader(asset_name, shader, texture_file_path, maps_amount):
    """Connect a file to a shader's color attribute."""
    if not shader:
        raise RuntimeError('Please provide a shader.')

    # check if shader exists
    LOGGER.debug(
        f"{SPACE}Checking if shader '{shader}' exists...")
    if not mc.objExists(shader):
        raise RuntimeError(f"Given shader '{shader}' doesn't exist. Aborting "
                           f"file connection.")
    LOGGER.debug(f"{SPACE}Given shader '{shader}' exists.")

    # check if texture file exists
    LOGGER.debug(f"{SPACE}Checking if texture_file '{texture_file_path}' "
                 f"exists...")

    if not os.path.isfile(texture_file_path):
        raise RuntimeError(
            "{}Given texture_file could not be found at: '{}'. "
            "Aborting file connection.".format(SPACE * 2, texture_file_path))

    LOGGER.debug(f"{SPACE}Given texture_file exists.")

    file_name = asset_name + "_file"
    file = mc.shadingNode('file', asTexture=True, name=file_name)

    place2dTexture_name = asset_name + "_place2dTexture"
    place2dTexture = mc.shadingNode(
        'place2dTexture', asUtility=True, name=place2dTexture_name)

    attributeToConnect = [
        'coverage', 'translateFrame', 'rotateFrame', 'mirrorU', 'mirrorV',
        'stagger', 'wrapU', 'wrapV', 'repeatUV', 'offset', 'rotateUV',
        'noiseUV', 'vertexUvOne', 'vertexUvTwo', 'vertexUvThree',
        'vertexCameraOne', 'uv', 'uvFilterSize']

    for attr in attributeToConnect:
        LOGGER.debug(
            "{}Connecting '%s.%s' --> '%s'."
            .format(SPACE * 2, place2dTexture, attr, file))

        # Connect a lot of attributes between file and placed2dTexture
        mc.connectAttr(
            '.'.join((place2dTexture, '.', attr)),
            '.'.join((file, '.', attr)), f=True)

    # Connect outAlpha (?!) to Diffuse
    # mc.connectAttr(file+'.outAlpha', shader+'.diffuse', force=True)

    # Connect outColor (?!) to Color
    mc.connectAttr(file + '.outColor', shader + '.color', force=True)

    # enter texture_file_path into fileTextureName
    mc.setAttr(
        file + '.fileTextureName', texture_file_path, type="string")

    LOGGER.debug('{}maps_amount: {}'.format(SPACE, maps_amount))
    if maps_amount > 1:
        # sets the UV tiling mode to 3 UDIM (Mari)
        mc.setAttr(file + '.uvTilingMode', 3)


def remove_all_shaders():
    """Remove All Shaders."""
    # Remove Anim Curves
    LOGGER.debug('{}Removing Shaders...'.format(SPACE))

    mc.select(clear=True)
    LOGGER.debug(
        '{}Looking for every shading_item in the scene...'.format(SPACE))

    # list anim_curves (only time typed curves to avoid drivenKey removal)
    shading_items = mc.ls(
        typ=(
            "anisotropic", "lambert", "blinn", "phong", "phongE",
            "surfaceShader", "layeredShader", "envFog", "rampShader",
            "lightFog", "shadingEngine", "place2dTexture", "file"))

    if len(shading_items):
        LOGGER.debug('{}shading_items:'.format(SPACE * 2))
        shading_clean = []

        for item in shading_items:
            if item.endswith('_eye_geo_cgfxShaderSG'):
                LOGGER.debug('{}Remove {} from list'.format(SPACE * 4, item))
            else:
                LOGGER.debug('{}'.format(SPACE * 4, item))
                shading_clean.append(item)

        for item in shading_clean:
            shading_item = str(item)
            LOGGER.debug("{}Deleting: '{}'...".format(
                SPACE * 3, shading_item))

            if mc.objExists(shading_item):
                try:
                    # delete curve
                    mc.delete(shading_item)
                    if not mc.objExists(shading_item):
                        LOGGER.debug('{}Done.'.format(SPACE * 6))
                    else:
                        LOGGER.debug(
                            '{}Cannot delete: {}.'
                            .format(SPACE * 6, shading_item))
                except Exception:
                    LOGGER.debug('{}Error occured.'.format(SPACE * 5))
            else:
                LOGGER.debug("{}Doesn't exist.".format(SPACE * 4))

    LOGGER.debug('{}Shaders Removed.'.format(SPACE))


def get_shader_connections(shape):
    """Return given shape's shader connections."""
    shape = pm.PyNode(shape)
    if not isinstance(shape, pm.nt.Shape):
        raise RuntimeError('Expected {}, got {}'.format(
            pm.nt.Shape, type(shape)))

    connections = pm.listConnections(
        shape, type='shadingEngine', p=True, c=True)
    src_attrs = []
    dest_attrs = []
    ghost_shapes = []
    if not connections:
        message = 'No connections found on shape: {}'.format(shape)
        # raise RuntimeError(message)
        LOGGER.warning(message)
        LOGGER.debug('adding shape {} to ghost shapes...'.format(shape))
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
        LOGGER.debug('{}dest: {}'.format(SPACE, dest))
        LOGGER.debug("pm.listConnections('{}', p=True, c=True)".format(dest))
        connections = pm.listConnections(dest, p=False, c=True)
        LOGGER.debug('{}connections: {}'.format(SPACE * 2, connections))
        for sub_src, sub_dest in connections:
            LOGGER.debug('{}PM_SHADER_TYPES:'.format(SPACE * 3))
            for t in PM_SHADER_TYPES:
                LOGGER.debug('{}- {}'.format(SPACE * 4, t))
            LOGGER.debug(
                '{}Looking for type(sub_src) {} in PM_SHADER_TYPES...'
                .format(SPACE * 3, type(sub_src)))
            if type(sub_src) in PM_SHADER_TYPES:
                LOGGER.debug('{}sub_src is a shader: {}'.format(
                    SPACE * 4, sub_src))
                shaders.append(sub_src)
            LOGGER.debug(
                '{}Looking for type(sub_dest) {} in PM_SHADER_TYPES...'
                .format(SPACE * 3, type(sub_dest)))
            if type(sub_dest) in PM_SHADER_TYPES:
                LOGGER.debug('{}sub_dest is a shader: {}'.format(
                    SPACE * 4, sub_dest))
                shaders.append(sub_dest)
    return shaders


def get_new_dest_attr(dest_attr, indent=0):
    """Return a well computed dest_attribute with proper unused index."""
    LOGGER.debug(
        '{}[INPUT]: dest_attr: {}'.format(SPACE * (0 + indent), dest_attr))

    dest_attr_parts = dest_attr.split('.')
    raw_dest_attr = dest_attr.split('[')[0]
    new_parts = []
    for i, part in enumerate(dest_attr_parts):
        new_part = str(part)
        if i:
            LOGGER.debug('{}- {}'.format(SPACE * (1 + indent), part))
            LOGGER.debug(
                '{}Extracting digits...'.format(SPACE * (2 + indent)))
            digits = list_tools.extract_digits(part)
            if digits:
                amnt = len(digits)
                LOGGER.debug(
                    '{}Part has {} digit{}: {}'.format(
                        SPACE * (4 + indent), amnt, 's' * (1 - amnt), digits))
                if amnt > 1:
                    # raise RuntimeError(
                    #     'More than one digit has been found in part: {}'
                    #     .format(part))
                    LOGGER.warning(
                        'More than one digit has been found in part: {}'
                        .format(part))
                digit = digits[0]
                LOGGER.debug(
                    '{}digit: {}'.format(SPACE * (5 + indent), digit))

                new_digit = len(mc.listAttr(
                    raw_dest_attr, multi=True))
                LOGGER.debug(
                    '{}new_digit: {}'.format(SPACE * (5 + indent), new_digit))

                sub_parts = part.split('[')
                new_part = '['.join(
                    [_.replace(str(digit), str(new_digit)) for _ in sub_parts])
                LOGGER.debug(
                    '{}new_part: {}'.format(SPACE * (6 + indent), new_part))
        new_parts.append(new_part)

    LOGGER.debug('{}new_parts'.format(SPACE * (0 + indent)))
    for part in new_parts:
        LOGGER.debug('{}- {}'.format(SPACE * (1 + indent), part))

    new_dest_attr = '.'.join(new_parts)

    LOGGER.debug('{}[OUTPUT]: new_dest_attr: {}'.format(
        SPACE * (0 + indent), new_dest_attr))
    return new_dest_attr


def restore_shaders(items):
    """Re Apply shaders from intermediate shapes to non intermediate shapes."""
    for item in items:
        LOGGER.info('{}- item: {}'.format(SPACE, item))
        # all_shapes = mc.listRelatives(item, shapes=True)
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
                    shader = pm.ls(
                        pm.listConnections(new_dest_attr, d=False, s=True),
                        materials=True
                    )
                    if shader:
                        assignObjectListToShader(
                            objList=[new_src_attr], shader=shader[0]
                        )

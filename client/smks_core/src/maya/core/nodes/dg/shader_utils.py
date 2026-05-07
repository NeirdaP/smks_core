import os
from dataclasses import dataclass

from maya import cmds

from smks_core.src.exceptions import SupaException
from smks_core.src.maya.core.nodes.attributes.connection_utils import (
    dependencies_of, connect_attributes)
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.dg.constants import SHADER_TYPES
from smks_core.src.maya.core.nodes.dg.enums import ShaderType
from smks_core.src.maya.core.nodes.utils import _check_shapes
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER, get_
from smks_core.src.smks_utils.python import check_type


@dataclass
class BuiltShader:
    """Result of create_guide, usable in both live and dry mode."""
    shading_node: str  # string name
    shading_engine: str = None

    @property
    def shading_node_name(self) -> str:
        return str(self.shading_node)

    @property
    def shading_engine_name(self) -> str:
        return str(self.shading_engine)

    @property
    def all_names(self) -> list[str]:
        """Flat list of all node names (useful for dry-mode validation)."""
        return [self.shading_node_name, self.shading_engine_name]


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
                if cmds.objExists(name):
                    raise NameError(f"An object named '{name}' already exists."
                                    f" Aborting {item_type} Creation.")
        if cmds.objExists(shading_node):
            shading_engine = get_shading_group(shading_node)
        else:
            shading_node = cmds.shadingNode(shader_type.value, asShader=True,
                                          name=shading_node)
            shading_engine = cmds.sets(renderable=True, noSurfaceShader=True,
                                       empty=True, name=shading_engine)
            connect_attributes(f"{shading_node}.outColor",
                               f"{shading_engine}.surfaceShader")

    return BuiltShader(shading_node=shading_node,
                       shading_engine=shading_engine)


def clean_shaders_from_anim_scene():

    # list every shadingGroups
    LOGGER.debug(
        "{}Listing every surfacing group from the currentScene...".format(
            SPACE))
    shadingGroups = maya.cmds.ls(type="shadingEngine")

    prefix = 'anim_'

    if shadingGroups:
        LOGGER.debug("{}Found shadingGroups:".format(SPACE * 2))
        for shadingGroup in shadingGroups:
            LOGGER.debug(3, debug, shadingGroup)

        # Removing every shader in the current scene
        currentScene_shadingGroups = []
        default_items = ('initialParticleSE', 'initialShadingGroup')

        LOGGER.debug('')
        LOGGER.debug(
            "{}Filtering shadingGroups to keep only current Scene surfacing "
            "groups...".format(SPACE * 2))
        for shadingGroup in shadingGroups:
            if len(shadingGroup.split(':')) > 1:
                LOGGER.debug(
                    "{}Namespace detected on '{}': Ignored."
                    .format(SPACE * 4, shadingGroup))
            elif shadingGroup in default_items:
                LOGGER.debug(
                    "{}Shading Group '{}' is a default item: Ignored."
                    .format(SPACE * 4, shadingGroup))
            elif shadingGroup.startswith(prefix):
                LOGGER.debug(
                    "{}Shading Group '{}' is an exception: Ignored."
                    .format(SPACE * 4, shadingGroup))
            else:
                LOGGER.debug(
                    "{}no Namespace on '{}'".format(SPACE * 4, shadingGroup)
                )
                currentScene_shadingGroups.append(shadingGroup)

        if currentScene_shadingGroups:
            LOGGER.debug('')
            LOGGER.debug(
                "{}currentScene_shadingGroups: {}"
                .format(SPACE * 3, currentScene_shadingGroups)
            )
            for shadingGroup in shadingGroups:
                LOGGER.debug(4, debug, shadingGroup)

            LOGGER.debug('')
            LOGGER.debug(
                "{}Found some shadingGroups in current scene. Removing them..."
                .format(SPACE * 3))
            for currentScene_shadingGroup in currentScene_shadingGroups:
                # get associated shader
                shader = maya.cmds.listConnections(
                    '{}.surfaceShader'
                    .format(currentScene_shadingGroup, s=True, p=False)
                )
                maya.cmds.delete(shader)
                maya.cmds.delete(currentScene_shadingGroup)

            # list every reference in the scene
            LOGGER.debug(
                "{}Getting every reference from the scene...".format(
                    SPACE * 3))
            references = maya.cmds.ls(type="reference")

            if references:
                shared_reference_node = 'sharedReferenceNode'
                if shared_reference_node in references:
                    LOGGER.debug(
                        "{}Removing  '{}' from the references..."
                        .format(SPACE * 5, shared_reference_node)
                    )
                    references.remove(shared_reference_node)

            if references:
                LOGGER.debug(
                    "Found '{}' references:".format(SPACE * 4, len(references))
                )

                LOGGER.debug('')
                LOGGER.debug(
                    "{}Looking for 'disconnectAttr' edit commands "
                    "on each reference...".format(SPACE * 6))
                i = 1
                for reference in references:
                    LOGGER.debug('')
                    LOGGER.debug(
                        "{}Treating Reference ({}/{}): '{}'..."
                        .format(SPACE * 7, i, len(references), reference))

                    disconnectAttr_edit_commands = maya.cmds.referenceQuery(
                        reference,
                        editCommand='disconnectAttr',
                        en=True,
                        fld=True,
                        scs=True)
                    if len(disconnectAttr_edit_commands):
                        LOGGER.debug(
                            "{}Found '{}' disconnectAttr_edit_command(s) on "
                            "reference '{}': ".format(
                                SPACE * 8, len(disconnectAttr_edit_commands),
                                reference))
                        for disc_edit_cmd in disconnectAttr_edit_commands:
                            LOGGER.debug('{}'.format(SPACE * 9, disc_edit_cmd))

                        LOGGER.debug(
                            "{}Checking the reference's load state...".format(
                                SPACE * 8))
                        load_state = maya.cmds.referenceQuery(
                            reference, isLoaded=True)
                        LOGGER.debug(
                            "{}Load State: {}".format(SPACE * 8, load_state))

                        filename = maya.cmds.referenceQuery(
                            reference, filename=True)
                        LOGGER.debug(
                            "filename: {}".format(SPACE * 8, filename))

                        if load_state:
                            LOGGER.debug(
                                "{}Reference is currently loaded. Unloading it"
                                "...".format(SPACE * 9))

                            # unload the reference
                            maya.cmds.file(unloadReference=reference)

                        LOGGER.debug(
                            "{}Removing every 'disconnectAttr' reference edits"
                            " from the reference...".format(SPACE * 8))

                        # Removing every 'disconnectAttr' reference edits
                        maya.cmds.referenceEdit(
                            reference, editCommand='disconnectAttr',
                            removeEdits=True, fld=True, scs=True)

                        if load_state:
                            # re-load the reference
                            LOGGER.debug(
                                "{}Reference was previously loaded. "
                                "Reloading it...".format(SPACE * 9))
                            maya.cmds.file(loadReference=reference)
                    else:
                        LOGGER.debug(
                            "{}No disconnectAttr_edit_commands were found on "
                            "reference '{}'. Skipped. ".format(
                                SPACE * 8, reference))
                    i += 1
            else:
                LOGGER.debug(
                    "{}No reference found in the scene.".format(SPACE * 4))
        else:
            LOGGER.debug(
                "{}No surfacing groups were found in current scene.".format(
                    SPACE * 4))

    LOGGER.debug("{}clean_shaders_from_anim_scene done.".format(SPACE))

    maya.cmds.headsUpMessage(
        'Shaders has been removed and cleaned from current scene.')
    return True


def get_shaders_from_objects(maya_objects, get_dependencies=False):
    if not maya_objects:
        maya_objects = cmds.ls(selection=True)

    shaders = set(cmds.ls(maya_objects, materials=True) or [])
    objects = maya_objects + (cmds.listRelatives(maya_objects, allDescendents=True, path=True) or [])
    for shape in objects:
        shading = cmds.listConnections(shape, type='shadingEngine')
        if shading:
            connections = cmds.ls(cmds.listConnections(shading, d=False, s=True), materials=True)
            if connections:
                shaders.update(connections)
    if get_dependencies:
        shaders.update(dependencies_of(shaders))
    return list(shaders)


def get_shaders_assignations(maya_objects=None):
    if not maya_objects:
        maya_objects = cmds.ls(selection=True)

    shaders = set(cmds.ls(maya_objects, materials=True) or [])
    result = dict()
    objects = maya_objects + (cmds.listRelatives(maya_objects, allDescendents=True, path=True) or [])
    for shape in objects:
        shading = cmds.listConnections(shape, type='shadingEngine')
        if shading:
            connections = cmds.ls(cmds.listConnections(shading, d=False, s=True), materials=True)
            if connections:
                shaders.update(connections)
    for shader in shaders:
        if shader not in result:
            result[shader] = get_assigned_to_shader(shader)
    return result, dependencies_of(shaders)


ASSIGNATIONS_ATTRIBUTE = '_smks_assignations'


def get_shading_engines_assignations(maya_objects=None):
    if not maya_objects:
        maya_objects = cmds.ls(selection=True)

    shadings = set()
    result = dict()
    objects = maya_objects + (cmds.listRelatives(maya_objects, allDescendents=True, path=True) or [])
    for shape in objects:
        shading = cmds.listConnections(shape, type='shadingEngine')
        if shading:
            shadings.update(shading)
    for shading in shadings:
        if shading in result:
            continue
        shaders = cmds.ls(cmds.listConnections(shading, d=False, s=True), materials=True)
        for shader in shaders:
            result[shading] = get_assigned_to_shader(shader)
    return result


def reassign_shading_engines(assignations):
    for shading_group, meshs in list(assignations.items()):
        all_namespace_msh = []
        for msh in meshs:
            all_namespace_msh.append('|'.join('::' + part for part in msh.split('|')[1:]))
        assign_shading_group(shading_group, cmds.ls(all_namespace_msh))


def get_assigned_to_shader(shader):
    shading_engine = get_shading_group_from_shader(shader)
    objects = cmds.sets(shading_engine, q=True)
    return objects or []


def bake_assignations(shaders, attribute=ASSIGNATIONS_ATTRIBUTE):
    for shader in cmds.ls(shaders, materials=True):
        try:
            cmds.addAttr(shader, ln=attribute, dt="string")
        except RuntimeError:
            pass
        assigned = get_assigned_to_shader(shader)
        cmds.setAttr(shader + '.' + attribute, ';'.join((a[1:] for a in assigned)), type="string")


def assign_shader(shader, objects):
    errors = []
    for object in objects:
        object_shd_group = cmds.listConnections(object, type='shadingEngine')
        if not object_shd_group:
            object_shd_group = cmds.sets(name='%sSG' % shader, empty=True, renderable=True,
                                         noSurfaceShader=True)
        if isinstance(object_shd_group, (list, tuple)):
            object_shd_group = object_shd_group[0]
        try:
            shapes = cmds.listRelatives(object, shapes=True, fullPath=True)
            if shapes:
                for shape in shapes:
                    cmds.sets(shape, e=True, forceElement=object_shd_group)
            cmds.sets(cmds.ls(object, geometry=True), e=True, forceElement=object_shd_group)
        except ValueError as e:
            errors.append("Error when assign matertials: %r" % str(e))
        try:
            cmds.connectAttr('%s.outColor' % shader, '%s.surfaceShader' % object_shd_group)
        except RuntimeError as e:
            print(e)
        try:
            cmds.connectAttr('%s.displacement' % shader, '%s.displacementShader' % object_shd_group)
        except RuntimeError:
            pass

    if errors:
        raise ValueError('\n'.join(errors))


def assign_shading_group(shading_group, objects):
    errors = []
    for object in objects:
        try:
            shapes = cmds.listRelatives(object, shapes=True, fullPath=True)
            if shapes:
                for shape in shapes:
                    cmds.sets(shape, e=True, forceElement=shading_group)
            cmds.sets(object, e=True, forceElement=shading_group)
        except ValueError as e:
            errors.append("Error when assign matertials: %r" % str(e))

    if errors:
        raise ValueError('\n'.join(errors))


def assign_from_baked_assignations(shaders, attribute=ASSIGNATIONS_ATTRIBUTE):
    if not shaders:
        shaders = cmds.ls(materials=True)
    else:
        shaders = cmds.ls(shaders, materials=True)
    for shader in shaders:
        try:
            objects = cmds.getAttr(shader + '.' + attribute)
        except ValueError:
            continue
        if objects:
            assign_shader(shader, objects.split(';'))


def get_shaders_from_shading_node(shading_node):
    connections = [shading_node]
    all_shaders = list()

    while connections:
        shading_groupes = cmds.ls(connections, type="shadingEngine")
        if shading_groupes:
            shaders = cmds.ls(cmds.listConnections(shading_groupes, d=False, s=True), materials=True)
            all_shaders += shaders
        connections = cmds.listConnections(connections, d=True, s=False)

    return all_shaders


def get_shading_group_from_shader(shader):
    shading_groups = cmds.listConnections(shader, type="shadingEngine", source=False, destination=True)
    if not shading_groups:
        return None
    return shading_groups[0]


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
    place_2d_texture = cmds.shadingNode(MayaDgType.PLACE_2D_TEXTURE,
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

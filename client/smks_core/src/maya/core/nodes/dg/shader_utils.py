import maya.cmds
from maya import cmds as cmds

from smks_core.src.maya.core.nodes.attributes.connection_utils import \
    dependencies_of
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER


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

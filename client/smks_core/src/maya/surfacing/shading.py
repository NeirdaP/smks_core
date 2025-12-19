import maya.cmds as cmds

from smks_core.src.maya.core.nodes.attributes.connection_utils import dependencies_of


ASSIGNATIONS_ATTRIBUTE = '_smks_assignations'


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

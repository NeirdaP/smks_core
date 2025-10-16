import os
import maya.cmds
import maya.mel

from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.bounding_boxes import get_dimensions
from smks_core.src.maya.nodes.attributes.connections import connect_attributes
from smks_core.src.maya.nodes.attributes.copy import copy_attributes
from smks_core.src.maya.nodes.attributes.lock import lock_attributes

from smks_core.src.headless.linguistics.english.tools import print_list
from smks_core.src.maya.rigging.attributes import (connect_similar_attributes,
                                                   update_similar_attributes)


def create_locators_from_attributes(source_item):
    if maya.cmds.objExists(source_item) == 0:
        raise NameError(f"Error: source_item '{source_item}' doesn't exist")

    # Create a group to hold locators
    group_name = '_'.join((source_item, 'eyeShader', 'locators', 'grp'))
    group = maya.cmds.group(em=True, n=group_name)

    locators = []
    attributes = ('Center', 'Front', 'Up')
    for attribute in attributes:
        # get position values from attribute
        print("Getting values from attribute {}...".format(attribute))
        pos_values = maya.cmds.getAttr('{}.{}'.format(source_item, attribute))

        # Create a locator
        locator_name = '_'.join((source_item, attribute.lower(), 'loc'))
        locator = maya.cmds.spaceLocator(n=locator_name)
        locator = maya.cmds.parent(locator, group)[0]

        # Apply position values
        maya.cmds.xform(locator, ws=True, t=pos_values[0])
        locators.append(locator)

    return locators


def constrain_locators(locators, eye_anim, head_anim):
    if maya.cmds.objExists(eye_anim) == 0:
        raise NameError("Error: eye_anim '{}' doesn't exist".format(eye_anim))

    if maya.cmds.objExists(head_anim) == 0:
        raise NameError(
            "Error: head_anim '{}' doesn't exist".format(head_anim)
        )

    for locator in locators:
        if maya.cmds.objExists(locator) == 0:
            raise NameError(
                "Error: locator '{}' doesn't exist"
                .format(locator)
            )

        if "front" in locator:
            print((
                "Constraining '{}' by eye_anim '{}'"
                .format(locator, eye_anim)
            ))
            maya.cmds.parentConstraint(eye_anim, locator)

        elif "up" in locator or "center" in locator:
            print((
                "Constraining '{}' by head_anim '{}'"
                .format(locator, eye_anim)
            ))
            maya.cmds.parentConstraint(head_anim, locator, mo=True)

        else:
            print("Error: Unable to identify locator!")
            return False


def create_cgfx_shader(shader_name):

    print('Creating CGFX Shader...')
    if not maya.cmds.pluginInfo('cgfxShader', q=True, loaded=True):
        message = 'cgfxShader plugin is not loaded.'
        maya.cmds.confirmDialog(
            button='Ok', dismissString='Ok', icon='warning',
            message=message, title='Warning'
        )
        raise NameError(message)

    if not maya.cmds.objExists(shader_name):
        # On creer le shader et on l'applique a l'oeil
        shader_set_name = '{}SG'.format(shader_name)
        shader = maya.cmds.shadingNode(
            'cgfxShader',
            asShader=True,
            n=shader_name
        )
        if maya.cmds.objExists(shader) == 0:
            raise NameError("shader {} couldn't be created.".format(shader))

        shader_set = maya.cmds.sets(
            n=shader_set_name,
            renderable=True,
            nss=True,
            em=True
        )
        maya.cmds.connectAttr(
            '{}.outColor'.format(shader),
            '{}.surfaceShader'.format(shader_set),
            f=True
        )
        print('shader: {}'.format(shader))

        print("\nLooking for shader_scene...")
        shader_path = os.path.join(
            'M:',
            os.path.sep,
            'KABARET_PROJECTS',
            'MINUS',
            'SYSTEM',
            'TOOLS',
            'CGFX'
        )
        print('shader_path: {}'.format(shader_path))

        shader_scene = os.path.join(shader_path, 'Eye.cgfx')
        print('shader_scene: {}'.format(shader_scene))
        shader_scene = shader_scene.replace('\\', '/')
        print('shader_scene: {}'.format(shader_scene))

        print("\nApplying shader_scene to shader '{}' ...".format(shader))
        maya.mel.eval(f'cgfxShader -e -fx "{shader_scene}" {shader};')
        print("Created shader: '{}'.".format(shader))

        return shader, shader_set
    else:
        print('Shader already exists, reconnect it if needed')
        return False


def apply_cgfx_shader(item):
        if maya.cmds.objExists(item) == 0:
            raise NameError(f"Error: item '{item}' doesn't exist")

        shader_name = f'{item}_cgfxShader'
        shader, shader_set = create_cgfx_shader(shader_name)

        if maya.cmds.objExists(shader) == 0:
            LOGGER.error(f"shader '{shader}' doesn't exist")

        if maya.cmds.objExists(shader_set) == 0:
            LOGGER.error(f"shader_set '{shader_set}' doesn't exist")

        maya.cmds.sets(item, e=True, fe=shader_set)

        return shader


def connect_locator_position(locator, shader, attr_target):
    locator_translate_attrs = maya.cmds.listAttr(f'{locator}.t')
    locator_translates = [locator + '.' + attr
                          for attr in locator_translate_attrs]
    LOGGER.debug(f'{SPACE}locator_translates: {locator_translates}')

    shader_specific_attrs = maya.cmds.listAttr(f'{shader}.{attr_target}')
    shader_attributes = [shader + '.' + attr for attr in shader_specific_attrs]
    LOGGER.debug(f'shader_attributes: {shader_attributes}')

    connect_attributes(locator_translates, shader_attributes, force=True)


def create_shader_anim(eye_anim):
    if maya.cmds.objExists(eye_anim) == 0:
        raise NameError("Error: eye_anim '{}' doesn't exist".format(eye_anim))

    eye_anim_parts = eye_anim.split('_')

    shader_anim_parts = []

    for eye_anim_part in eye_anim_parts:
        part = eye_anim_part
        if eye_anim_part == 'anim':
            part = f'shader_{eye_anim_part}'
        shader_anim_parts.append(part)
    LOGGER.info(f"shader_anim_parts: '{shader_anim_parts}'")

    shader_anim_name = '_'.join(shader_anim_parts)
    LOGGER.info(f"shader_anim_name: '{shader_anim_name}'")

    dimensions = get_dimensions(eye_anim)
    radius = max(dimensions) * 0.5

    shader_anim = maya.cmds.circle(radius=radius, normal=(1, 0, 0),
                                   n=shader_anim_name)[0]
    maya.cmds.parent(shader_anim, eye_anim, r=True)
    attributes_to_lock = []
    for channel in ('t', 'r', 's'):
        for axis in ('x', 'y', 'z'):
            attributes_to_lock.append(channel + axis)

    full_name_attributes_to_lock = [
        shader_anim + '.' + attr for attr in attributes_to_lock
    ]
    print_list(full_name_attributes_to_lock)
    lock_attributes(full_name_attributes_to_lock)

    return shader_anim


def connect_shader_anim_to_shader(shader_anim, shader):
    connect_similar_attributes(
        shader_anim, shader,
        ('0', '1', '2', 'R', 'G', 'B', 'CorneaIndexOfRefraction'),
        (
            'X', 'Y', 'Z', 'X', 'Y', 'Z', 'CorneaRefractIOR'))


def connect_shader_attributes_to_item_attributes(shader, item):
    connect_similar_attributes(
        shader,
        item,
        ('X', 'Y', 'Z', 'X', 'Y', 'Z', 'CorneaRefractIOR'),
        ('0', '1', '2', 'R', 'G', 'B', 'CorneaIndexOfRefraction'))


def update_shader_anim_from_eye_geo_attributes(shader_anim, item):
    update_similar_attributes(
        item,
        shader_anim,
        ('0', '1', '2', 'R', 'G', 'B', 'CorneaIndexOfRefraction'),
        ('X', 'Y', 'Z', 'X', 'Y', 'Z', 'CorneaRefractIOR'))


def connect_locators_to_shader_attributes(locators, shader):
    center_loc, front_loc, up_loc = locators
    if maya.cmds.objExists(center_loc) == 0:
        raise NameError("center_loc '{}' doesn't exist".format(center_loc))

    if maya.cmds.objExists(front_loc) == 0:
        raise NameError("front_loc '{}' doesn't exist".format(front_loc))

    if maya.cmds.objExists(up_loc) == 0:
        raise NameError("up_loc '{}' doesn't exist".format(up_loc))

    connect_locator_position(center_loc, shader, 'Center')
    connect_locator_position(front_loc, shader, 'Front')
    connect_locator_position(up_loc, shader, 'Up')


def lock_shader_anim_attributes(shader_anim):
    for attr in ('Center', 'Front', 'Up'):
        attributes = maya.cmds.listAttr(f'{shader_anim}.{attr}')
        for attr in attributes:
            full_name_attr = f'{shader_anim}.{attr}'
            print_list(full_name_attr)
            if maya.cmds.objExists(full_name_attr):
                LOGGER.info(f'Yes.')
                LOGGER.info(f"Deleting attr '{full_name_attr}'...")
                maya.cmds.deleteAttr(full_name_attr)


def create_eye_shader_setup(item, eye_anim, head_anim):
    locators = create_locators_from_attributes(item)
    constrain_locators(locators, eye_anim, head_anim)
    shader = apply_cgfx_shader(item)
    shader_anim = create_shader_anim(eye_anim)
    copy_attributes(item, shader_anim, copy_value=True)
    connect_shader_anim_to_shader(shader_anim, shader)
    connect_locators_to_shader_attributes(locators, shader)
    connect_shader_attributes_to_item_attributes(shader, item)


def patch_eye_shader_connections():
    debug = 1

    LOGGER.info("\n\n")
    LOGGER.info("[ patch_eye_shader_connections ] script...")

    # list CGFX shaders
    LOGGER.info("\n")
    LOGGER.info('Looking for cgfx_shaders...')
    cgfx_shaders = maya.cmds.ls('*_eye_geo_cgfxShader', sn=True)
    if cgfx_shaders:
        LOGGER.info('cgfx_shaders:')
        for cgfx_shader in cgfx_shaders:
            LOGGER.info(cgfx_shader)

    # list eye geometries
    LOGGER.info("\n")
    LOGGER.info('Looking for eye_transforms...')
    eye_transforms = maya.cmds.ls('*_eye_geo', type='transform', sn=True)
    if eye_transforms:
        LOGGER.info('eye_transforms:')
        for eye_transform in eye_transforms:
            LOGGER.info(eye_transform)

    for eye_transform, cgfx_shader in zip(eye_transforms, cgfx_shaders):
        LOGGER.info("\n")
        LOGGER.info("eye_transform: {}".format(eye_transform))
        LOGGER.info("cgfx_shader:   {}".format(cgfx_shader))

        # check if eye is connected to cgfx_shader
        LOGGER.info('check if eye is connected to cgfx_shader...')

    LOGGER.info("\n")
    LOGGER.info("[ patch_eye_shader_connections ] Done.")

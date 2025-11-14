# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.nodes.dag.hierarchy import add_null

# Core - Pymel
from smks_core.src.pymel.core.utils import create_preset_curve, get_dimensions



def add_cores(items):
    cmds.select(cl=True)
    duplicate_items = []
    locators = []
    for item in items:
        name_parts = item.split('_')

        core_name_parts = list(name_parts)
        core_name_parts.insert(1, 'core')

        locator_name_parts = list(name_parts)
        locator_name_parts[1] = 'loc'

        locator = cmds.spaceLocator(n='_'.join(locator_name_parts))[0]
        locators.append(locator)
        matrix = cmds.xform(item, q=True, ws=True, matrix=True)

        LOGGER.info('Applying {} matrix to {}...'.format(item, locator))
        cmds.select(cl=True)
        cmds.xform(locator, ws=True, matrix=matrix)
        duplicate_item = cmds.duplicate(item, rr=True, name='_'.join(
            core_name_parts))[0]
        LOGGER.info('{}- {}'.format(SPACE, duplicate_item))
        duplicate_items.append(duplicate_item)
    LOGGER.info('items ({})'.format(len(items)))
    LOGGER.info('duplicate_item ({})'.format(len(duplicate_item)))
    LOGGER.info('locators ({})'.format(len(locators)))

    LOGGER.info('Parenting items...')
    for item, duplicate_item, locator in zip(items, duplicate_items, locators):
        LOGGER.info('{}- item: {}'.format(SPACE, item))
        LOGGER.info('{}- duplicate_item: {}'.format(SPACE, duplicate_item))
        LOGGER.info('{}- locator: {}'.format(SPACE, locator))
        LOGGER.info('')

        for i, obj in enumerate([item, duplicate_item]):
            cmds.parent(obj, locator, a=True)
            for channel in 'trs':
                for axis in 'xyz':
                    value = 0
                    if channel == 's':
                        value = 1
                        if i:
                            value = .5
                    cmds.setAttr('{}.{}{}'.format(obj, channel, axis), value)


def add_emitters(vertices, base_name='blob'):
    if not vertices:
        raise RuntimeError('Please provide vertices')

    for i, vertex in enumerate(vertices):
        cmds.select(vertex, r=True)
        cmds.emitter(vertex, type='surface', name='_'.join(
            [base_name, str(i), 'emitter']))


def set_loc_scale(loc, value=1):
    for axis in 'xyz':
        cmds.setAttr('{}.ls{}'.format(loc, axis), value)


def connect_global_scale(anim_null, global_scale_null='global_scale_null'):
    for axis in 'xyz':
        attr = 's{}'.format(axis)
        cmds.connectAttr(
            '.'.join([global_scale_null, attr]), '.'.join([anim_null, attr]))


def connect_sub_anim_scales(sub_anim, loc):
    for axis in 'xyz':
        attr = 's{}'.format(axis)
        cmds.connectAttr('.'.join([sub_anim, attr]), '.'.join([loc, attr]))


def remove_name_part(item, part='loc'):
    name_parts = item.split('_')
    name_parts.remove(part)
    return '_'.join(name_parts)


def rig_blobs(loc_grps, anim_suffix='ctrl'):
    transform_type = 'transform'
    global_scale_null = 'global_scale_null'
    anims = []
    for loc_grp in loc_grps:

        loc = cmds.listRelatives(loc_grp, c=True, type='transform')[0]
        base_name = remove_name_part(loc)

        cmds.select(cl=True)

        position = cmds.xform(loc, q=True, ws=True, t=True)
        matrix = cmds.xform(loc, q=True, ws=True, matrix=True)

        set_loc_scale(loc, 1)
        dimensions = get_dimensions([loc, ])
        set_loc_scale(loc, 0)

        LOGGER.info('dimensions: {}'.format(dimensions))
        scale = [_ * .5 for _ in dimensions]

        anim = create_preset_curve(shape_preset='Sphere',
                                   transform_type=transform_type, scale=scale,
                                   name=f'{base_name}_{anim_suffix}')
        anim_null = add_null(anim)
        cmds.xform(anim_null, ws=True, t=position)

        sub_anim = create_preset_curve(shape_preset='Sphere',
                                       transform_type=transform_type,
                                       name=f'{base_name}_sub_{anim_suffix}')
        cmds.xform(sub_anim, ws=True, matrix=matrix)

        cmds.parent(sub_anim, anim)

        cmds.parentConstraint(sub_anim, loc)
        # cmds.scaleConstraint(sub_anim, loc)
        # connect_global_scale(anim_null, global_scale_null=global_scale_null)
        connect_sub_anim_scales(sub_anim, loc)

        for ctrl, attr in ((anim, 'controls'), (sub_anim, 'subControls')):
            cmds.connectAttr(
                '.'.join(['center_ctrl', attr]), '.'.join([ctrl, 'v']))

        anims.append(anim)


def unaprent_and_constraint():
    """unparent and constraintParent instead."""
    anim_nulls = cmds.ls('blob*_loc_anim_null')
    for anim_null in anim_nulls:
        parent = cmds.listRelatives(anim_null, parent=True)[0]
        cmds.parent(anim_null, world=True)
        cmds.parentConstraint(parent, anim_null)


def add_grp_on_locs():
    """Add world oriented groups as parent and at locators' position."""
    locators = cmds.ls('blob*_loc')
    for locator in locators:
        position = cmds.xform(locator, q=True, ws=True, t=True)
        grp = cmds.createNode('transform', n='{}_grp'.format(locator))
        cmds.xform(grp, ws=True, t=position)
        cmds.parent(grp, 'blob_msh_grp')
        cmds.parent(locator, grp)


def rig_loc_grps():
    """
    Rig loc_grps from mod, by constraining them and connecting their scale
    from anim controllers.
    """
    loc_grps = cmds.ls('mod:blob*_loc_grp')
    anims = cmds.ls('blob*_loc_anim')
    for loc_grp, anim in zip(loc_grps, anims):
        cmds.parentConstraint(anim, loc_grp)
        for axis in 'xyz':
            attr = 's{}'.format(axis)
            cmds.connectAttr('.'.join([anim, attr]), '.'.join([loc_grp, attr]))


def get_volume_lights(raise_error=False):
    volume_light_shapes = cmds.ls(type='volumeLight')
    if raise_error and volume_light_shapes:
        raise RuntimeError('This scene already contains volumeLights')
    volume_lights = [
        cmds.listRelatives(_, p=True, type='transform')[0]
        for _ in volume_light_shapes]
    return volume_lights


def add_lights(ns='AnimBake', val=.55):
    import maya.cmds as mc
    light_type = 'VRayLightSphereShape'
    loc_name = 'blob*_loc'
    cloudlets_name = 'cloudlet*_loc'
    locators = cmds.ls(
        '{}:{}'.format(ns, loc_name), '{}:{}'.format(ns, cloudlets_name))
    lights = []
    for i, loc in enumerate(locators):
        LOGGER.info('{}- {}'.format(SPACE, loc))

        # loc_ns = loc.split(':')[-2]
        asset_attr = '.'.join([loc, 'smks_asset_namespace'])
        asset_id = cmds.getAttr(asset_attr)

        LOGGER.info('{}Creating {}...'.format(SPACE * 2, light_type))
        light = cmds.shadingNode(light_type, asLight=True)
        light = cmds.rename(light, '{}_blob{}_light'.format(asset_id, i))
        LOGGER.info('{}- {}'.format(SPACE * 3, light))
        light = cmds.parent(light, loc, relative=True)[0]
        cmds.xform(light, ws=True, s=(val, ) * 3)
        lights.append(light)
    LOGGER.info('Created {} {}s.'.format(len(lights), light_type))

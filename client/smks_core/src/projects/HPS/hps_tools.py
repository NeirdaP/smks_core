import pymel.core as pm

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.core.file_paths import get_scene_full_path
from smks_core.src.pymel.core.nodes.attributes.utils import add_attr
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.attributes.connections import break_connections
from smks_core.src.maya.nodes.attributes.constants import (
    JOINTS_XFORM_ATTS_EXTENDED)

from smks_core.src.maya.references.cmds import (get_references,
                                                import_reference,
                                                remove_reference)
from smks_core.src.pipe.file_paths import split_maya_path

LINE = '-' * 80


#  __        ___                   __     ___  __   __        __
# /  ` |    |__   /\  |\ | | |\ | / _`     |  /  \ /  \ |    /__`
# \__, |___ |___ /~~\ | \| | | \| \__>     |  \__/ \__/ |___ .__/
def delete_alembic_nodes():
    pm.delete(pm.ls(type='AlembicNode'))


#  __     __   ___    ___  __   __        __
# |__) | |__) |__      |  /  \ /  \ |    /__`
# |    | |    |___     |  \__/ \__/ |___ .__/
@undoable
def save_declination(declination_name, base_name='ace'):
    ref_nodes = get_references(2)
    LOGGER.debug('ref_nodes: {}'.format(ref_nodes))
    for ref_node in ref_nodes:
        LOGGER.debug("{}- {}".format(SPACE, ref_node))
        LOGGER.debug("{}Looking for '{}' in ref node's name...".format(
            SPACE * 2, base_name))
        if declination_name in ref_node:
            import_reference(ref_node)
        else:
            remove_reference(ref_node)


def get_scale_factor(jnt, scale_factor=1):
    radius_attr = '{}.radius'.format(jnt)
    if pm.objExists(radius_attr):
        scale_factor = pm.getAttr(radius_attr) * .6
    return scale_factor


#                         __      __   __             ___      ___    __
# |\ |  /\   |\/| | |\ | / _`    /  ` /  \ |\ | \  / |__  |\ |  |  | /  \ |\ |
# | \| /~~\  |  | | | \| \__>    \__, \__/ | \|  \/  |___ | \|  |  | \__/ | \|
def get_input_name(jnt):
    return '{}_input_jnt'.format(jnt)


def get_anim_input_null_name(jnt):
    return '{}_anim_input_null'.format(jnt)


def get_anim_null_name(jnt):
    return '{}_anim_null'.format(jnt)


def get_anim_name(jnt):
    return '{}_anim'.format(jnt)


def get_anim_output_name(jnt):
    return '{}_anim_output_jnt'.format(jnt)


def get_ik_name(jnt):
    return '{}_ik_jnt'.format(jnt)


def get_item_side(item):
    if 'Right' in item and 'Left' in item:
        raise RuntimeError('Unable to detect side of item {}'.format(item))
    elif 'Right' in item:
        return 'r'
    elif 'Left' in item:
        return 'l'
    elif 'Reference' in item or 'Hips' in item or 'Head' in item:
        return 'special'
    else:
        return 'c'


def get_asset_name():
    scene_path = get_scene_full_path()
    LOGGER.debug('scene_path: {}'.format(scene_path))
    scene_path_parts = split_maya_path(scene_path)
    LOGGER.debug('scene_path_parts: {}'.format(scene_path_parts))
    file_name = scene_path_parts[-1]
    file_name_parts = file_name.split('_')
    project, asset_name, scene_type, increment = file_name_parts
    return asset_name


def get_asset_root():
    return 'root'


def get_system_grp(grp_name):
    if not pm.objExists(grp_name):
        grp = pm.createNode('transform', n=grp_name)
        if grp in ('setup_grp', 'anim_grp'):
            # grp = mc.parent(grp, get_asset_root())[0]
            pm.parent(grp, get_asset_root())
        else:
            if 'system_grp' in grp_name:
                setup_grp = get_system_grp('setup_grp')
                pm.parent(grp, setup_grp)
            elif 'anim_grp' in grp_name:
                anim_grp = get_system_grp('anim_grp')
                pm.parent(grp, anim_grp)
        return grp
    return grp_name


def get_namespace(item):
    namespace_parts = item.split(':')
    LOGGER.debug('namespace_parts: {}'.format(namespace_parts))
    namespace = ''
    if len(namespace_parts) > 1:
        namespace = ':'.join(namespace_parts[:-1])
        LOGGER.debug('{}tmp_namespace: {}'.format(SPACE, namespace))
        namespace = '{}:'.format(namespace)
        LOGGER.debug('{}tmp_namespace: {}'.format(SPACE, namespace))
    LOGGER.debug('namespace: {}'.format(namespace))
    return namespace


#         ___  __        __   __
# |__| | |__  |__)  /\  |__) /  ` |__| \ /
# |  | | |___ |  \ /~~\ |  \ \__, |  |  |
def parent_like_jnt(item, jnt, callback=None, alt_callback=None):
    """
    Parent item like jnt, or any alternative parent baced on callback's output
    """
    # jnt_parent = mc.listRelatives(jnt, p=True, type='transform')[0]
    jnt_parent = pm.listRelatives(jnt, p=True, type='transform')[0]
    # jnt_parent = jnt.getParent(type='transform')
    if callback or alt_callback:
        LOGGER.debug('Looking for item_parent from jnt_parent {}...'.format(
            jnt_parent))
        item_parent = callback(jnt_parent)
        if pm.objExists(item_parent):
            LOGGER.debug("Parenting '{}' to '{}'".format(item, item_parent))
            # item = mc.parent(item, item_parent)[0]
            pm.parent(item, item_parent)
        else:
            if not alt_callback:
                raise RuntimeError(
                    'Unable to find proper parent for {}'.format(item))
            alt_parent = alt_callback(jnt_parent)
            LOGGER.debug("Parenting '{}' to '{}' (alt parent)".format(
                item, alt_parent))
            # item = mc.parent(item, alt_parent)[0]
            pm.parent(item, alt_parent)
    else:
        # item = mc.parent(item, jnt_parent)[0]
        pm.parent(item, jnt_parent)
    return item


def get_all_ancestors(item):
    """Return a list of all ancestors of given item."""
    LOGGER.debug('getting item {} ancestors...'.format(item))
    if not item:
        raise RuntimeError(
            'Expected Maya item, got {} ({})'.format(item, type(item)))

    LOGGER.debug('{}item {}'.format(SPACE, item))

    item = pm.PyNode(item)
    LOGGER.debug('{}item {}'.format(SPACE, item))

    # ancestors = mc.listRelatives(item, p=True)
    ancestors = pm.listRelatives(item, p=True)
    if ancestors is not None:
        if ancestors:
            ancestor = ancestors[0]
            LOGGER.debug('{}{} ancestor is: {}'.format(
                SPACE * 2, item, ancestor))
            grand_ancestors = get_all_ancestors(ancestor)
            if grand_ancestors is not None:
                ancestors += grand_ancestors

    if ancestors:
        LOGGER.debug(LINE)
        LOGGER.debug('{}{} ancestors:'.format(SPACE, item))
        for ancestor in ancestors:
            LOGGER.debug('{}- {}'.format(SPACE * 2, ancestor))

        return ancestors


def place_like_jnt(item, jnt):
    for attr in ('t', 'r', 's', 'jo'):
        src_attr = '{}.{}'.format(jnt, attr)
        dest_attr = '{}.{}'.format(item, attr)
        if pm.objExists(src_attr):
            src_attr = pm.PyNode(src_attr)
            # value = mc.getAttr(src_attr)[0]
            if pm.objExists(dest_attr):
                dest_attr = pm.PyNode(dest_attr)
                # mc.setAttr(dest_attr, *src_attr.get())
                dest_attr.set(*src_attr.get())


#      ___ ___  __     __       ___  ___  __
#  /\   |   |  |__) | |__) |  |  |  |__  /__`
# /~~\  |   |  |  \ | |__) \__/  |  |___ .__/
def mirror_radius(src, dest, ns=''):
    src_jnts = pm.ls('{}{}*'.format(ns, src))
    # dest_jnts = mc.ls('{}{}*'.format(ns, dest))

    for src_jnt in src_jnts:
        dest_jnt = src_jnt.replace(src, dest)
        # mc.setAttr('{}.radius'.format(src_jnt), mc.getAttr(
        #     '{}.radius'.format(dest_jnt)))
        src_jnt.radius.set(dest_jnt.radius.get())


def mimic_matrix(src_item, dest_itemn):
    matrix = pm.xform(src_item, q=True, ws=True, matrix=True)
    LOGGER.debug('Applying matrix {} from {} on dest_itemn {}...'.format(
        matrix, src_item, dest_itemn))
    pm.xform(dest_itemn, ws=True, matrix=matrix)


def mimic_radius(item, jnt, attr='radius'):
    jnt_attr = pm.PyNode('{}.{}'.format(jnt, attr))
    item_attr = pm.PyNode('{}.{}'.format(item, attr))
    # return pm.setAttr(
    #     '{}.{}'.format(item, attr), pm.getAttr('{}.{}'.format(jnt, attr)))
    return item_attr.set(jnt_attr.get())


def place_roll_bones(root):
    """
    place roll_bones half way between parent and other sibling
    """
    roll_joints = pm.ls(pm.listConnections(root, p=False), type='joint')
    if not roll_joints:
        roll_joints = pm.listRelatives(root, ad=True, type='joint')
    if not roll_joints:
        raise RuntimeError('No roll joints could be found from {}'.format(
            roll_joints))
    for roll_jnt in roll_joints:
        if 'Roll' not in roll_jnt:
            LOGGER.debug('ignoring item {}'.format(roll_jnt))
            continue
        LOGGER.debug('{}- {}'.format(SPACE, roll_jnt))
        parent_name = roll_jnt.replace('Leaf', '')
        parent_name = parent_name.replace('Roll1', '')
        LOGGER.debug('{}parent_name: {}'.format(SPACE * 2, parent_name))
        # relative_parent = pm.listRelatives(roll_jnt, p=True)[0]
        relative_parent = roll_jnt.getParent()
        LOGGER.debug('{}relative_parent: {}'.format(
            SPACE * 2, relative_parent))

        if parent_name != relative_parent:
            raise RuntimeError(
                'parent_name {} is different from relative_parent {}'.format(
                    parent_name, relative_parent))
        parent_jnt = parent_name
        LOGGER.debug('{}parent_jnt: {}'.format(SPACE * 2, parent_jnt))

        # children = mc.listRelatives(parent_jnt, c=True)
        children = parent_jnt.getChildren()
        real_children = []
        for child in children:
            if child != roll_jnt:
                real_children.append(child)

        LOGGER.debug('{}real_children:'.format(SPACE * 2))
        for child in real_children:
            LOGGER.debug('{}- {}'.format(SPACE * 3, child))
        if len(real_children) > 1:
            raise RuntimeError('More than on real child has been found.')
        real_child = real_children[0]
        # translate = mc.getAttr('{}.{}'.format(real_child, 't'))[0]
        translate = real_child.t.get()
        LOGGER.debug('{}translate: {}'.format(SPACE * 2, translate))
        roll_translate = [float(_) * .5 for _ in translate]
        # mc.setAttr('{}.{}'.format(roll_jnt, 't'), *roll_translate)
        roll_jnt.t.set(roll_translate)
        # mc.setAttr('{}.{}'.format(roll_jnt, 'jo'), *(0, 0, 0))
        roll_jnt.jo.set(0, 0, 0)


def break_input_connections(item):
    for at in JOINTS_XFORM_ATTS_EXTENDED:
        attr = f'{item}.{at}'
        if pm.objExists(attr):
            break_connections(attr, silent=True)


def connect_items(input_jnt, anim_null, anim_output, jnt):
    for attr in ('t', 'r', 's'):
        input_attr = '{}.{}'.format(input_jnt, attr)
        null_attr = '{}.{}'.format(anim_null, attr)
        anim_output_attr = '{}.{}'.format(anim_output, attr)
        dest_attr = '{}.{}'.format(jnt, attr)
        pm.connectAttr(input_attr, null_attr)
        pm.connectAttr(anim_output_attr, dest_attr)


def store_text_data(item, data_name, text):
    add_attr(item, 'string', data_name, nn=None, dv=text)


#  __   __   ___      ___    __
# /  ` |__) |__   /\   |  | /  \ |\ |
# \__, |  \ |___ /~~\  |  | \__/ | \|
def create_joint(name):
    LOGGER.debug('creating joint: {}'.format(name))
    pm.select(clear=True)
    joint = pm.joint(n=name)
    LOGGER.debug('{}joint: {}'.format(SPACE, joint))
    return joint


def select_head_faces():
    pm.select('body_sym_skin.f[0:4681]')

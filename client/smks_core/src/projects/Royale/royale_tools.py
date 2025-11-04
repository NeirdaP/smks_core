# Standard Libraries
import os

# Maya
from maya import cmds as mc
from maya import mel

# Pymel
import pymel.core as pm

# Core
import smks_core
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.exceptions import GlobalScaleError
from smks_core.src.maya.nodes.exceptions import NoSkinClusterError

# Core - Maya
from smks_core.src.maya.naming_conventions.constants import GLM_SUFFIX

from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.lock import lock_attributes

from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.dag.hierarchy import get_all_ancestors
from smks_core.src.maya.nodes.deformers.skin_clusters.get.pymel import (
    get_skin_cluster, get_skin_influences)
from smks_core.src.maya.nodes.deformers.skin_clusters.set.pymel import (
    normalize_weights)
from smks_core.src.maya.nodes.deformers.skin_clusters.utils import (
    remove_unused_influences)
from smks_core.src.api import transfer_skin

from smks_core.src.maya.nodes.xforms.joints.constants import JointDisplayModes

from smks_core.src.maya.nodes.xforms.joints.joints import set_draw_style

from smks_core.src.maya.nodes.dag.shapes.tools import is_mesh

from smks_core.src.maya.nodes.deformers.skin_clusters.create import (
    create_skin_cluster)
from smks_core.src.maya.rigging.attributes.vray import (
    get_item_vray_user_attr_name)
from smks_core.src.maya.rigging.connections import get_out_msh
from smks_core.src.maya.rigging.naming import get_parent_name_from_digits
from smks_core.src.maya.rigging.safe_duplicate import safe_duplicate

# Core - Python
from smks_core.src.smks_utils.maths import is_close


GRP_SUFFIX = 'grp'
COLOR_ATTR_NAME = 'color'
ENUM_LIST = 'blue:red'
SWITCH_ATTR = 'switchcolor.inputs[0].alpha'
CONTROLLERS = ('placer_Ctrl', 'superROOT', 'c_position_anim')
VRAY_HOLDERS = ('msh_grp', 'DEFORM')
source_path = os.path.join('P:', os.path.sep, 'KABARET_PROJECTS', 'Royale',
                           'TOOLS', 'MAYA', 'SCRIPTS', 'lib.mel')
MAYA_SOURCE_PATH = source_path.replace('\\', '/')


LOGGER.info(f'source_path: {source_path}')
LOGGER.info(f'MAYA_SOURCE_PATH: {MAYA_SOURCE_PATH}')


class GmlGeoError(Exception):
    def __init__(self, message):
        super(GmlGeoError, self).__init__(message)


def add_color_attr(controller):
    alpha_switch_attr = pm.Attribute(SWITCH_ATTR)
    color_attr = add_attr(
        controller, 'enum', ln=COLOR_ATTR_NAME, en=ENUM_LIST)
    pm.connectAttr(color_attr, alpha_switch_attr)
    return color_attr


def get_item_from_list(input_list, ns=''):
    """
    Return first existing Maya item from given input list and raises an error
    if more than one exists.

    :return: Maya item
    :rtype: str
    """
    namespaced_list = ['{}:{}'.format(ns, _) for _ in input_list]
    items = mc.ls(namespaced_list)
    if not items:
        message = 'No item matches given list: {}.'.format(namespaced_list)
        # raise RuntimeError(message)
        LOGGER.warning(message)
        return None
    if len(items) > 1:
        message = 'More than one item matches the list.'
        for item in items:
            LOGGER.warning('{}- {}'.format(SPACE, item))

        resolved_item = None
        for i, item in enumerate(items):
            if i:
                previous_item = items[i - 1]
                if item in mc.listRelatives(
                        previous_item, ad=True, type='transform'):
                    resolved_item = previous_item

                elif previous_item in mc.listRelatives(
                        item, ad=True, type='transform'):
                    resolved_item = item

        if not resolved_item:
            for item in items:
                LOGGER.error('{}- {}'.format(SPACE, item))
            raise RuntimeError(message)
        else:
            return resolved_item
    return items[0]


def set_script_job(color_switch_attr, vray_user_attr):
    """
    Setup a scriptJob in current Maya scene
    """
    LOGGER.info('Sourcing MAYA_SOURCE_PATH...')
    mel.eval('source "{}";'.format(MAYA_SOURCE_PATH))

    script_job_cmd = (
        'scriptJob -attributeChange '
        '"{0}" "color_switch_callback(\\"{0}\\", \\"{1}\\");"'.format(
            color_switch_attr, vray_user_attr))
    script_job_id = mel.eval(script_job_cmd)

    # script_job_id = mc.scriptJob(attributeChange=[
    #     color_switch_attr,
    #     '"color_switch_callback(\\"{0}\\", \\"{1}\\");"'.format(
    #         color_switch_attr, vray_user_attr)])
    LOGGER.info('Created new scriptJob (id: {})'.format(script_job_id))
    return script_job_id


def set_mass_script_jobs(ns_exceptions=['UI', 'shared']):
    namespaces = mc.namespaceInfo(listOnlyNamespaces=True)
    if not namespaces:
        raise RuntimeError('No namespaces found in the scene.')

    LOGGER.info('namespaces ({}):'.format(len(namespaces)))

    script_job_ids = []
    script_jobs_dict = {}

    # Wipe previous scriptJobs
    mc.scriptJob(killAll=True)

    for ns in namespaces:
        LOGGER.info('{}- {}'.format(SPACE, ns))
        if ns in ns_exceptions:
            LOGGER.warning(
                'Namespace \'{}\' is an exception and will bee ignored.'
                .format(ns))
            continue

        controller = get_item_from_list(CONTROLLERS, ns=ns)
        if not controller:
            continue

        color_switch_attr = '{}.{}'.format(controller, COLOR_ATTR_NAME)
        LOGGER.info('{}color_switch_attr: {}'.format(
            SPACE * 3, color_switch_attr))
        if not mc.objExists(color_switch_attr):
            LOGGER.info(
                'Asset {} has no color_switch_attr {}. Skipping it.'.format(
                    ns, color_switch_attr))
            continue

        vray_holder = get_item_from_list(VRAY_HOLDERS, ns=ns)
        vray_user_attr = get_item_vray_user_attr_name(vray_holder)
        LOGGER.info('{}vray_user_attr: {}'.format(SPACE * 3, vray_user_attr))

        LOGGER.info(
            '{}Setting scriptJob for color_switch_attr: \'{}\''.format(
                SPACE * 2, color_switch_attr))
        script_job_id = set_script_job(color_switch_attr, vray_user_attr)
        LOGGER.info('{}script_job_id: {}'.format(SPACE * 3, script_job_id))
        script_job_ids.append(script_job_id)
        script_jobs_dict[script_job_id] = (color_switch_attr, vray_user_attr)


# def color_switch_callback(color_switch_attr, vray_user_attr):
#     color = mc.getAttr(color_switch_attr)


def set_script_node():
    """
    Run set_script_node function
    """

    # Get tool path

    import_path = 'from maya_tools.src.lib.py_tools.projects.Royale import royale_tools'

    # Get script node command
    script_node_cmd = 'source "{}";\n'.format(MAYA_SOURCE_PATH)
    script_node_cmd += 'python("{}");\n'.format(import_path)
    script_node_cmd += 'python("royale_tools.set_mass_script_jobs()");\n'

    # Create scriptNode
    script_node_id = mc.scriptNode(
        scriptType=1, beforeScript=script_node_cmd,
        n='color_switch_scriptNode')
    LOGGER.info(
        'Created new scriptNode (name: \'{}\')'.format(script_node_id))
    return script_node_id


def rig_color_switch(asset):
    controller = mc.ls(CONTROLLERS, type='transform')[0]
    # Add Color Switch
    LOGGER.info(
        '{}Adding color_switch to controller \'{}\'...'.format(
            SPACE, controller))
    color_attribute = '{}.color'.format(controller)
    exists = mc.objExists(color_attribute)
    LOGGER.info('{}Checking if color_attribute \'{}\' exists...{}'.format(
        SPACE, color_attribute, exists))
    if not exists:
        LOGGER.warning('{}color_attribute \'{}\' does not exist.'.format(
            SPACE * 2, color_attribute))
        LOGGER.info('{}Adding color_attribute...'.format(SPACE * 3))
        color_attribute = str(add_color_attr(controller))
    else:
        LOGGER.info('Skipping attribute creation.')
    LOGGER.info('{}color_attribute: \'{}\''.format(
        SPACE * 4, color_attribute))
    if not mc.objExists('switchcolor'):
        raise RuntimeError('Asset has no \'switchcolor\' node.')

    # color_attribute = str(add_color_attr(controller))

    # Update VrayUserAttribute
    # asset = kbt.get_asset()
    # item = mc.ls('msh_grp', 'DEFORM', type='transform')[0]
    item = get_item_from_list(VRAY_HOLDERS)
    # kbt.update_vray_attr(item, asset)

    # Set Script Job
    # set_script_job(color_attribute, item)


def parent_cape_offsets(side='l'):
    l_items = pm.ls('{}_cape*skin'.format(side))
    c_items = pm.ls('c_cape*skin')
    for l_item, c_item in zip(l_items, c_items):
        pm.parent(l_item, c_item)


def get_item_type(item):
    transform_type = item.type()
    shape_type = item.getShape().type() if item.getShape() else None

    if shape_type is None:
        return transform_type
    else:
        if transform_type == 'joint' and shape_type == 'nurbsCurve':
            return 'joint_controller'
        elif transform_type == 'transform' and shape_type == 'nurbsCurve':
            return 'controller'
        else:
            return shape_type


def get_single_identical_value_from_list(input_list, tolerance=0.0):
    LOGGER.debug('getting single identical value from list...')

    LOGGER.debug('{}input_list:'.format(SPACE))
    for item in input_list:
        LOGGER.debug('{}- {}'.format(SPACE * 2, item))

    LOGGER.debug('{}tolerance: {}'.format(SPACE, tolerance))

    work_list = []
    if tolerance:
        for i, item in enumerate(input_list):
            if i:
                if is_close(input_list[i - 1], input_list[i]):
                    continue
            work_list.append(item)
    else:
        work_list = list(input_list)

    reduced_list = list(set(work_list))
    if len(work_list) > 1:
        LOGGER.warning(
            'more than one identical_value has been found in input list')
        return reduced_list
    elif len(reduced_list) == 1:
        return reduced_list[0]


def get_global_scale(items, tolerance=0.001):
    global_scales = []
    for item in items:
        scale = pm.xform(item, q=True, ws=True, s=True)
        global_scales.append(get_single_identical_value_from_list(
            scale, tolerance=tolerance))

    global_scale = get_single_identical_value_from_list(global_scales,
                                                        tolerance=tolerance)
    if isinstance(global_scale, list) and len(global_scale) > 1:
        raise GlobalScaleError('More than one global scale has been found')
    else:
        return global_scale


def set_global_scale(skin_grp, global_scale):
    for value in pm.xform(skin_grp, q=True, ws=True, s=True):
        if not is_close(value, global_scale):
            pm.xform(skin_grp, ws=True, s=(global_scale,) * 3)


def get_best_parent(item, reference_list, indentation=0):
    """
    :return: item's first maya relative that appears in reference_list
    :rtype: pm.nt.Transform
    """
    all_parents = get_all_ancestors(item)
    for degree, relative in enumerate(all_parents):
        if relative.name() == item.name():
            continue
        else:
            if relative in reference_list:
                return relative
    return None


def smart_parent(glm_influences, all_influences):
    """
    parent each glm_influence to its best glm parent
    """
    parented_influences = []
    for influence in all_influences:
        best_parent = get_best_parent(influence, all_influences)

        if best_parent is not None:
            glm_influence = glm_influences.get(influence)
            glm_parent = glm_influences.get(best_parent)
            if glm_parent is None:
                raise RuntimeError(
                    'best_parent {} does not seem to have a corresponding '
                    'glm_parent')
            pm.parent(glm_influence, glm_parent)
            parented_influences.append(glm_influence)
    LOGGER.warning(f'{len(parented_influences)}/{len(all_influences)} '
                   f'influence joints are parented to another influence joint.')
    return parented_influences


def get_all_influences(skinned_geometry, remove_unused=True):
    """
    :return: joints that influence given geometries
    :rtype: list
    """
    all_influences = []
    # Get shapes
    # shapes = skin.get_shapes(geo)
    if get_skin_cluster(skinned_geometry):
        skin_cluster = get_skin_cluster(skinned_geometry)
        remove_unused_influences(skin_cluster)
        all_influences = get_skin_influences(skinned_geometry)
    else:
        raise NoSkinClusterError(f'Given geometry \'{skinned_geometry}\' has '
                                 f'no skin cluster. Ignoring it.')
    return all_influences


def create_glm_influences(all_influences):
    """
    duplicate influences to create glm_influences
    :return: list of duplicate skin influences (joints)
    :rtype: list
    """
    glm_influences = {}
    for influence in all_influences:
        glm_influence_name = f'{influence}_{GLM_SUFFIX}'
        if not pm.objExists(glm_influence_name):
            glm_influence = pm.duplicate(influence, po=True,
                                         n=glm_influence_name)[0]
            attrs = []
            for channel in 'trs':
                for axis in 'xyz':
                    attrs.append(f'{glm_influence}.{channel}{axis}')
            lock_attributes(attrs, lock=False, keyable=True, channel_box=True)
            lock_attributes([glm_influence.radius], lock=False, keyable=False,
                            channel_box=True)
        else:
            glm_influence = pm.PyNode(glm_influence_name)
        set_draw_style([glm_influence], JointDisplayModes.BONE)
        glm_influences[influence] = glm_influence

    return glm_influences


def get_glm_geometry(geometry, use_out_msh=True):
    """
    :return: clean duplicate of given geometry with no ghost shape
    :rtype: pm.nt.Transform
    """
    if use_out_msh:
        out_msh = get_out_msh(geometry)
        if out_msh is None:
            raise GmlGeoError('out_msh is None!')
        elif not is_mesh(out_msh):
            raise GmlGeoError('out_msh is not a mesh!')
        return safe_duplicate(out_msh, suffix=GLM_SUFFIX)
    else:
        return safe_duplicate(geometry, suffix=GLM_SUFFIX,
                              disable_deformers=False)


def create_constraints(glm_influences):
    for src, dest in glm_influences.items():
        pm.parentConstraint(src, dest)
        pm.scaleConstraint(src, dest)


def create_grp(name, parent=None):
    group_name = f'{name}_{GRP_SUFFIX}'
    if not pm.objExists(group_name):
        return pm.createNode('transform', p=parent, n=group_name)
    else:
        return pm.PyNode(group_name)


@undoable
def reparent(joints=[]):
    if not joints:
        joints = pm.ls('*_glm', type='joint')
    for jnt in joints:
        name = jnt.shortName()

        parent_name = get_parent_name_from_digits(name)
        if parent_name:
            parents = pm.ls(parent_name, type='joint')
            assert len(parents) == 1, f'More than one parent has been found ' \
                                      f'for jnt \'{jnt}\'.'
            if parents:
                pm.parent(jnt, parents[0])


@undoable
def create_golaem_rig(skinned_geometries, use_out_msh=True, suffix=GLM_SUFFIX):
    """
    Create a new version of the given skinned geometry with an alternate set of
     influence joints adding a suffix
    """
    if not skinned_geometries:
        raise RuntimeError('Please provide at least one skinned geometry.')

    # Create new groups
    glm_grp = create_grp(suffix)
    glm_skin_grp = create_grp(f'{suffix}_skin', parent=glm_grp)
    glm_geo_grp = create_grp(f'{suffix}_geo', parent=glm_grp)

    all_glm_geometries = {}
    all_glm_influences = {}
    for geo in skinned_geometries:
        try:
            # Geometry
            glm_geo = get_glm_geometry(geo, use_out_msh=use_out_msh)
            if not glm_geo:
                raise GmlGeoError('No glm_geo was created')
            pm.parent(glm_geo, glm_geo_grp)

            # Influences
            source_influences = get_all_influences(geo)
            global_scale = get_global_scale(source_influences)
            set_global_scale(glm_skin_grp, global_scale)

            glm_influences = create_glm_influences(source_influences)
            all_glm_influences.update(glm_influences)

            # Parent Golaem influences to glm_grp
            pm.parent(list(glm_influences.values()), glm_skin_grp)

            skin_influences = list(glm_influences.values())

            skin_cluster = create_skin_cluster(
                glm_geo, skin_influences)

            transfer_skin(geo, glm_geo)
            # raise RuntimeError('transferred skin')

            normalize_weights(glm_geo, skin_cluster)

            all_glm_geometries[geo] = glm_geo

            create_constraints(glm_influences)
            reparent(list(glm_influences.values()))

        except (GmlGeoError, NoSkinClusterError) as e:
            LOGGER.warning(f'geometry: {geo} has been ignored because: '
                           f'{smks_core.src.maya.ui.messages.display_hud_message}.')

    pm.select(skinned_geometries, replace=True)

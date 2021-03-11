"""Facial Tools Module."""
import logging
import maya.cmds
from smks_core.utils.maya import blendshapes
from smks_core.pipe import tools, lib


SPACE = ' ' * 4


def connect_facial_result(result, reciever, facial_namespace=lib.FACIAL_NS):
    """Connect Facial Result Geometry."""
    maya.cmds.namespace(setNamespace=facial_namespace)
    try:
        blendshapes.add_input_blendshape(
            result, reciever, prefix='{}:'.format(facial_namespace),
            topologyCheck=False)
    finally:
        maya.cmds.namespace(setNamespace=':')


def replace_name_part(name, part):
    replace_part = '_{}_'.format(part)
    by_part = '_'
    logging.info("{}Replacing '{}' by '{}'".format(
        SPACE * 2, replace_part, by_part))
    return name.replace(replace_part, by_part)


def remove_name_part(name, part):
    name_parts = name.split('_')
    if part in name_parts:
        name_parts.remove(part)
    return '_'.join(name_parts)


def get_reciever(result, replace=(lib.RESULT_PART, ''), reciever_ns='mod'):
    """
    remove_result_part (default True), removes given result part from the name
    If False, replace result part by reciever suffix instead
    """
    logging.info('looking for a reciever...'.format(result))
    logging.info('{}result: {}'.format(SPACE, result))
    logging.info('{}replace: {}'.format(SPACE, replace))

    reciever = None

    result_core_name = result.split(':')[-1]
    logging.info('{}result_core_name: {}'.format(SPACE * 2, result_core_name))

    # base_rcv = remove_name_part(result_core_name, result_part)
    logging.info('Replacing result_core_name {} (replace {} by {})...'.format(
        result_core_name, replace[0], replace[1]))
    base_rcv = result_core_name.replace(*replace)
    alt_rcv = base_rcv.replace('head', 'body')
    ns_rcv = ':'.join([reciever_ns, base_rcv])
    ns_alt_rcv = ':'.join([reciever_ns, alt_rcv])

    logging.info('{}base_rcv: {}'.format(SPACE * 2, base_rcv))
    logging.info('{}alt_rcv: {}'.format(SPACE * 2, alt_rcv))
    logging.info('{}ns_rcv: {}'.format(SPACE * 2, ns_rcv))
    logging.info('{}ns_alt_rcv: {}'.format(SPACE * 2, ns_alt_rcv))

    for reciever in (base_rcv, alt_rcv, ns_rcv, ns_alt_rcv):
        logging.info('{}- {}'.format(SPACE * 3, reciever))
        if maya.cmds.objExists(reciever):
            logging.info('{}Found an existing reciever: {}'.format(
                SPACE * 4, reciever))
            return reciever
        else:
            logging.info('{}does not exist'.format(SPACE * 4))
    return None


def get_recievers(facial_results, replace=(lib.RESULT_PART, '')):
    recievers = {}
    missing_recievers = {}
    for result in facial_results:
        logging.debug('{}- {}'.format(SPACE, result))
        reciever = get_reciever(result, replace)
        logging.debug('{}reciever: {}'.format(SPACE * 2, reciever))
        if reciever is not None:
            logging.debug('{}Found reciever {}.'.format(SPACE * 3, reciever))
            recievers[result] = reciever

        if result not in recievers.keys():
            logging.debug('{}Does not exist.'.format(SPACE * 3, reciever))
            reciever = ''
            missing_recievers[result] = reciever
    return recievers, missing_recievers


def connect_facial(
        facial_namespace=lib.FACIAL_NS,
        set_name=lib.RESULTS_SET_NAME,
        replace=(lib.RESULT_PART, '')):
    """Connect Facial Rig to the Main Body Rig Geometry."""

    logging.debug('{}replace: {}'.format(SPACE, replace))
    # Get facial results
    results_set_name = ':'.join((facial_namespace, set_name))
    facial_results = maya.cmds.sets(results_set_name, q=True)
    logging.debug('facial_results ({}):'.format(len(facial_results)))

    # Get Reciever items
    recievers, missing_recievers = get_recievers(facial_results, replace)
    logging.debug('{}recievers: {}'.format(SPACE * 2, recievers))

    message = 'No recievers could be found.'
    if recievers:
        message = (
            'Found {}/{} recievers:'
            .format(len(recievers), len(facial_results)))
        logging.debug(message)
        for result, reciever in recievers.iteritems():
            logging.debug("{}{}   -->   {}".format(SPACE, result, reciever))
            connect_facial_result(result, reciever, facial_namespace)

    if missing_recievers:
        amount = len(missing_recievers)
        plural = ' is'
        if amount > 1:
            plural = 's are'
        warning_message = (
            '{}/{} reciever{} missing:'
            .format(amount, len(facial_results), plural))
        for key, value in missing_recievers.iteritems():
            warning_message += ("\n{}{}   -->   {}".format(SPACE, key, value))
        logging.warning(warning_message)
        raise RuntimeError(warning_message)


def parent_set_members(
        parent_item='c_head_anim',
        facial_namespace=lib.FACIAL_NS,
        set_name=lib.HEAD_CHILDREN_SET_NAME):
    """Parent given set's member as children of the given parent_item."""
    # Get items to parent_item
    head_children_set_name = ':'.join((facial_namespace, set_name))
    if not maya.cmds.objExists(parent_item):
        logging.error(
            "Given parent_item '{}' doesn't exist.".format(parent_item))
        return

    if not maya.cmds.objExists(head_children_set_name):
        logging.error(
            "Given set '{}' doesn't exist.".format(head_children_set_name))
        return

    items_to_parent = maya.cmds.sets(head_children_set_name, q=True)
    if not items_to_parent:
        logging.error("set '{}' has no member.".format(head_children_set_name))
        return
    logging.debug('items_to_parent ({}):'.format(len(items_to_parent)))

    for item in items_to_parent:
        maya.cmds.parent(items_to_parent, parent_item)


def hide_items(facial_namespace=lib.FACIAL_NS, set_name=lib.HIDE_SET_NAME):
    """Turn off the visibility of the given set's members."""
    hide_set_name = ':'.join((facial_namespace, set_name))

    if not maya.cmds.objExists(hide_set_name):
        logging.error("Given set '{}' doesn't exist.".format(hide_set_name))
        return

    # Get items to hide
    items_to_hide = maya.cmds.sets(hide_set_name, q=True)
    logging.debug('items_to_hide ({}):'.format(len(items_to_hide)))

    if not items_to_hide:
        logging.error(
            "No member could be found from set '{}'.".format(hide_set_name))
        return

    for item in items_to_hide:
        maya.cmds.setAttr('{}.v'.format(item), 0)


def check_facial_scene():
    """Check Facial Scene."""
    successes = []
    warnings = []
    output = ()
    # Check scene name
    if not tools.get_scene_info('scene_type') == lib.FACIAL_NS:
        warnings.append(
            "Scene_type is not '{}'.".format(lib.FACIAL_NS)
            .format(lib.RESULTS_SET_NAME))
    else:
        successes.append('Scene name is valid.')

    # Check results_set_grp
    if not maya.cmds.objExists(lib.RESULTS_SET_NAME):
        warnings.append(
            "No set nammed '{}' could be found."
            .format(lib.RESULTS_SET_NAME))
    else:
        successes.append('results_set exists.')

        # Check results_set content
        set_members = maya.cmds.sets(lib.RESULTS_SET_NAME, q=True)
        if not set_members:
            warnings.append(
                "results set is empty."
                .format(lib.RESULTS_SET_NAME))
        else:
            successes.append(
                'results_set contains {} members.'.format(len(set_members)))

    if warnings:
        plural = ' has'
        if len(warnings) > 1:
            plural = 's have'
        for warning in warnings:
            logging.warning('{}- {}'.format(SPACE, warning))
        logging.warning(
            '{} warning{} been found.'.format(len(warnings), plural))
        output = (0, warnings)
        return output

    for success in successes:
        logging.debug('{}- {}'.format(SPACE, success))
    logging.debug('Facial Scene is clean!')
    output = (1, successes)
    return output

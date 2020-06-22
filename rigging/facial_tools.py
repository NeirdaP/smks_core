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
            [reciever, result], prefix='{}:'.format(facial_namespace),
            topologyCheck=False)
    finally:
        maya.cmds.namespace(setNamespace=':')


def get_reciever(result, result_part=lib.RESULT_PART):
    reciever = result.split(':')[-1]
    reciever = reciever.replace('_{}_'.format(result_part), '_')
    logging.debug('{}reciever: {}'.format(SPACE * 2, reciever))
    return reciever


def connect_facial(
        facial_namespace=lib.FACIAL_NS,
        set_name=lib.RESULTS_SET_NAME,
        result_part=lib.RESULT_PART):
    """Connect Facial Rig to the Main Body Rig Geometry."""
    # Get items to connect
    results_set_name = ':'.join((facial_namespace, set_name))
    facial_results = maya.cmds.sets(results_set_name, q=True)
    logging.debug('facial_results ({}):'.format(len(facial_results)))

    # Get Reciever items
    recievers = {}
    missing_recievers = {}
    for result in facial_results:
        logging.debug('{}- {}'.format(SPACE, result))
        reciever = get_reciever(result, result_part=result_part)
        logging.debug('{}reciever: {}'.format(SPACE * 2, reciever))

        alt_reciever = reciever.replace('head', 'body')
        logging.debug('{}alt_reciever: {}'.format(SPACE * 2, alt_reciever))

        # TMP Add a Variable Argument for namespace
        ns_reciever = 'mod:{}'.format(reciever)
        ns_alt_reciever = 'mod:{}'.format(alt_reciever)

        for rcv in (reciever, alt_reciever, ns_reciever, ns_alt_reciever):
            if maya.cmds.objExists(rcv):
                recievers[result] = reciever
                break
        if not recievers[result]:
            logging.debug('{}Does not exist.'.format(SPACE * 3, reciever))
            reciever = ''
            missing_recievers[result] = reciever

        # reciever_exists = maya.cmds.objExists(reciever)
        # alt_reciever_exists = maya.cmds.objExists(alt_reciever)
        # ns_reciever_exists = maya.cmds.objExists(ns_reciever)
        # ns_alt_reciever_exists = maya.cmds.objExists(ns_alt_reciever)

        # if reciever_exists:
        #     logging.debug('{}Exist.'.format(SPACE * 3, reciever))
        #     recievers[result] = reciever
        # elif not reciever_exists and alt_reciever_exists:
        #     logging.debug('{}Exist.'.format(SPACE * 3, alt_reciever_exists))
        #     recievers[result] = alt_reciever
        # elif not reciever_exists and not alt_reciever_exists \
        #         and ns_reciever_exists:
        #     logging.debug('{}Exist.'.format(SPACE * 3, ns_reciever))
        #     recievers[result] = ns_reciever
        # elif not reciever_exists and not alt_reciever_exists \
        #         and not ns_reciever_exists and ns_alt_reciever_exists:
        #     logging.debug('{}Exist.'.format(SPACE * 3, ns_alt_reciever))
        #     recievers[result] = ns_alt_reciever
        # else:
        #     logging.debug('{}Does not exist.'.format(SPACE * 3, reciever))
        #     reciever = ''
        #     missing_recievers[result] = reciever

    message = 'No recievers could be found.'
    if recievers:
        message = (
            'Found {}/{} recievers:'
            .format(len(recievers), len(facial_results)))
        logging.info(message)
        for result, reciever in recievers.iteritems():
            logging.info("{}{}   -->   {}".format(SPACE, result, reciever))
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
    logging.info('items_to_hide ({}):'.format(len(items_to_hide)))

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
        logging.info('{}- {}'.format(SPACE, success))
    logging.info('Facial Scene is clean!')
    output = (1, successes)
    return output

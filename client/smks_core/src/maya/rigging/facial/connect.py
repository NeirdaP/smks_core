"""Facial Tools Module."""
import pymel.core as pm

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pymel.core.nodes.dag.blendshape_utils import \
    add_input_blendshape
from smks_core.src.pipe.constants import (FACIAL_NS, RESULT_PART,
                                          RESULTS_SET_NAME,
                                          HEAD_CHILDREN_SET_NAME, HIDE_SET_NAME)


def connect_facial_result(result, reciever, facial_namespace=FACIAL_NS):
    """Connect Facial Result Geometry."""
    pm.namespace(setNamespace=facial_namespace)
    try:
        add_input_blendshape(result, reciever, prefix=f'{facial_namespace}:',
                             topology_check=False)
    finally:
        pm.namespace(setNamespace=':')


def replace_name_part(name, part):
    replace_part = '_{}_'.format(part)
    by_part = '_'
    LOGGER.info(f"{SPACE * 2}Replacing '{replace_part}' by '{by_part}'")
    return name.replace(replace_part, by_part)


def remove_name_part(name, part):
    name_parts = name.split('_')
    if part in name_parts:
        name_parts.remove(part)
    return '_'.join(name_parts)


def get_reciever(result, replace=(RESULT_PART, ''), reciever_ns='mod'):
    """
    remove_result_part (default True), removes given result part from the name
    If False, replace result part by reciever suffix instead
    """
    LOGGER.info('looking for a reciever...'.format(result))
    LOGGER.info('{}result: {}'.format(SPACE, result))
    LOGGER.info('{}replace: {}'.format(SPACE, replace))

    reciever = None

    result_core_name = result.split(':')[-1]
    LOGGER.info('{}result_core_name: {}'.format(SPACE * 2, result_core_name))

    # base_rcv = remove_name_part(result_core_name, result_part)
    LOGGER.info('Replacing result_core_name {} (replace {} by {})...'.format(
        result_core_name, replace[0], replace[1]))
    base_rcv = result_core_name.replace(*replace)
    alt_rcv = base_rcv.replace('head', 'body')
    ns_rcv = ':'.join([reciever_ns, base_rcv])
    ns_alt_rcv = ':'.join([reciever_ns, alt_rcv])

    LOGGER.info('{}base_rcv: {}'.format(SPACE * 2, base_rcv))
    LOGGER.info('{}alt_rcv: {}'.format(SPACE * 2, alt_rcv))
    LOGGER.info('{}ns_rcv: {}'.format(SPACE * 2, ns_rcv))
    LOGGER.info('{}ns_alt_rcv: {}'.format(SPACE * 2, ns_alt_rcv))

    for reciever_name in (base_rcv, alt_rcv, ns_rcv, ns_alt_rcv):
        LOGGER.info('{}- {}'.format(SPACE * 3, reciever_name))
        if pm.objExists(reciever_name):
            reciever = pm.PyNode(reciever_name)
            LOGGER.info('{}Found an existing reciever: {}'.format(
                SPACE * 4, reciever))
            return reciever
        else:
            LOGGER.info('{}does not exist'.format(SPACE * 4))
    return None


def get_recievers(facial_results, replace=(RESULT_PART, '')):
    recievers = {}
    missing_recievers = {}
    for result in facial_results:
        LOGGER.debug('{}- {}'.format(SPACE, result))
        reciever = get_reciever(result, replace)
        LOGGER.debug('{}reciever: {}'.format(SPACE * 2, reciever))
        if reciever is not None:
            LOGGER.debug('{}Found reciever {}.'.format(SPACE * 3, reciever))
            recievers[result] = reciever

        if result not in list(recievers.keys()):
            LOGGER.debug('{}Does not exist.'.format(SPACE * 3, reciever))
            reciever = ''
            missing_recievers[result] = reciever
    return recievers, missing_recievers


def connect_facial(
        facial_namespace=FACIAL_NS,
        set_name=RESULTS_SET_NAME,
        replace=(RESULT_PART, '')):
    """Connect Facial Rig to the Main Body Rig Geometry."""

    LOGGER.debug('{}replace: {}'.format(SPACE, replace))
    # Get facial results
    results_set_name = ':'.join((facial_namespace, set_name))
    facial_results = pm.sets(results_set_name, q=True)
    LOGGER.debug('facial_results ({}):'.format(len(facial_results)))

    # Get Reciever items
    recievers, missing_recievers = get_recievers(facial_results, replace)
    LOGGER.debug('{}recievers: {}'.format(SPACE * 2, recievers))

    message = 'No recievers could be found.'
    if recievers:
        message = ('Found {}/{} recievers:'.format(
            len(recievers), len(facial_results)))
        LOGGER.info(message)
        for result, reciever in recievers.items():
            LOGGER.info("{}{}   -->   {}".format(SPACE, result, reciever))
            connect_facial_result(result, reciever, facial_namespace)

    if missing_recievers:
        amount = len(missing_recievers)
        plural = ' is'
        if amount > 1:
            plural = 's are'
        warning_message = (
            '{}/{} reciever{} missing:'
            .format(amount, len(facial_results), plural))
        for key, value in missing_recievers.items():
            warning_message += ("\n{}{}   -->   {}".format(SPACE, key, value))
        LOGGER.warning(warning_message)
        raise RuntimeError(warning_message)


def parent_set_members(
        parent_item='c_head_anim',
        facial_namespace=FACIAL_NS,
        set_name=HEAD_CHILDREN_SET_NAME):
    """Parent given set's member as children of the given parent_item."""
    # Get items to parent_item
    head_children_set_name = ':'.join((facial_namespace, set_name))
    if not pm.objExists(parent_item):
        raise NameError("Given parent_item '{}' does not exist.".format(
            parent_item))

    if not pm.objExists(head_children_set_name):
        raise NameError("Given set '{}' does not exist.".format(
            head_children_set_name))

    items_to_parent = pm.sets(head_children_set_name, q=True)
    if not items_to_parent:
        raise RuntimeError("set '{}' has no member.".format(
            head_children_set_name))
    LOGGER.debug('items_to_parent ({}):'.format(len(items_to_parent)))

    for item in items_to_parent:
        pm.parent(items_to_parent, parent_item)


def hide_items(facial_namespace=FACIAL_NS, set_name=HIDE_SET_NAME):
    """Turn off the visibility of the given set's members."""
    hide_set_name = ':'.join((facial_namespace, set_name))

    if not pm.objExists(hide_set_name):
        raise NameError(f"Given set '{hide_set_name}' does not exist.")

    # Get items to hide
    items_to_hide = pm.sets(hide_set_name, q=True)
    LOGGER.debug(f'items_to_hide ({len(items_to_hide)}):')

    assert items_to_hide, (f"Expected items_to_hide, from hide"
                           f"_set: {hide_set_name}, "
                           f"got: {items_to_hide}.")
    for item in items_to_hide:
        pm.setAttr(f'{item}.v', 0)


def connect_bs_controller(controller, blendshape_weight):
    """
    Connect given controller with given bcs_node weight attribute
    """
    raise NotImplementedError('Not yet implemented')


def connect_bs_controllers(controllers, bcs_node):
    """
    Connect existing bs_controllers with existing bcs_weight attributes
    """
    raise NotImplementedError('Not yet implemented')

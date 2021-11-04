import pprint
from smks_core.utils.python import logging_tools
import maya.cmds as mc
import pymel.core as pm

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


def get_interesting_states():
    items = pm.ls('*')
    exceptions = []
    types = []
    for item in items:
        obj_type = pm.objectType(item)
        if obj_type not in exceptions and obj_type not in types:
            types.append(obj_type)

    types_dict = {}
    non_interesting_types = []
    clashing_types = {}
    for _typ in types:
        print _typ
        items = pm.ls(type=_typ)
        info = None
        for item in items:
            LOGGER.info('{}- {}'.format(SPACE, item))
            # new_info = mc.getAttr(
            #     '.'.join([item, 'isHistoricallyInteresting']))
            new_info = item.isHistoricallyInteresting.get()
            if new_info == 0 and _typ not in non_interesting_types:
                non_interesting_types.append(_typ)
            if info is not None:
                if info != new_info:
                    clashing_types[_typ] = []
                    clashing_types[_typ].append(new_info)
            info = new_info
        types_dict[_typ] = info
    pprint.pprint(types_dict)
    pprint.pprint(clashing_types)
    pprint.pprint(non_interesting_types)
    return non_interesting_types


def make_interesting(state=True):
    items = pm.ls('*')
    exceptions = [
        'objectSet',
        'groupId',
        'groupParts',
        'shadingEngine',
        'clusterHandle',
        'softModHandle',
        'addDoubleLinear',
        'baseLattice',
        'animCurveUU',
        'animCurveUL',
        'animCurveUA',
        'lightLinker',
        'unitConversion'
    ]
    tried = 0
    succeeded = 0
    for item in items:
        if pm.objectType(item) not in exceptions:
            try:
                tried += 1
                # mc.setAttr(
                #     '{}.isHistoricallyInteresting'.format(item), state)
                item.isHistoricallyInteresting.set(state)
                succeeded += 1
            except Exception as e:
                print e

    print "Set {}/{} items as {}".format(tried, succeeded, state)


def get_history(item):
    return pm.listHistory(item, pruneDagObjects=True, gl=True)


def get_history_deformers(item, envelope_attributes=False):
    """
    Return a list of every item in the history that has an enveloppe attribute.
    Optionnally returns directly the enveloppe attributes
    """
    envelope_attrs = []
    deformers = []
    for history_node in get_history(item):
        envelope_attr = '{}.envelope'.format(history_node)
        if pm.objExists(envelope_attr):
            LOGGER.info('{}Found enveloppe_attr: {}'.format(
                SPACE, history_node.envelope))
            envelope_attrs.append(history_node.envelope)
            deformers.append(history_node)

    if envelope_attributes:
        return envelope_attrs
    return deformers


def get_deform_history(item, indent=0):
    history_nodes = mc.listHistory(item, levels=0, allConnections=True)
    future_history_nodes = mc.listHistory(
        item, levels=0, future=True, allConnections=True)
    # input_connections = mc.listConnections(
    #     item, source=True, destination=False)
    # input_type_exceptions = ('displayLayer', )
    # output_type_exceptions = ('transferAttributes', )
    # shapes = mc.listRelatives(item, shapes=True)
    # LOGGER.debug('{}shapes: {}'.format(SPACE * (indent), shapes))
    real_history_nodes = []
    for node in history_nodes:
        # LOGGER.debug("{}- {}".format(SPACE * (indent + 1), node))
        # if input_connections:
        #     if node in input_connections:
        #         if shapes:
        #             if node not in shapes:
        #                 if mc.objectType(node) not in input_type_exceptions:
        #                     real_history_nodes.append(node)
        real_history_nodes.append(node)
    for node in future_history_nodes:
        real_history_nodes.append(node)
    LOGGER.debug("{}item '{}' has {} real_history_nodes".format(
        SPACE * (indent), item, len(real_history_nodes)))
    for node in real_history_nodes:
        LOGGER.debug("{}- {}".format(SPACE * (indent + 1), node))
    return real_history_nodes

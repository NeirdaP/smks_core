import pprint
import logging
import maya.cmds as mc

SPACE = ' ' * 4


def get_interesting_states():
    items = mc.ls('*')
    exceptions = []
    types = []
    for item in items:
        obj_type = mc.objectType(item)
        if obj_type not in exceptions:
            if obj_type not in types:
                types.append(obj_type)

    types_dict = {}
    non_interesting_types = []
    clashing_types = {}
    for _typ in types:
        print _typ
        items = mc.ls(type=_typ)
        info = None
        for item in items:
            print item
            new_info = mc.getAttr(
                '.'.join([item, 'isHistoricallyInteresting']))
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
    items = mc.ls('*')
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
        obj_type = mc.objectType(item)
        if obj_type not in exceptions:
            try:
                tried += 1
                mc.setAttr(
                    '{}.isHistoricallyInteresting'.format(item), state)
                succeeded += 1
            except Exception as e:
                print e

    print "Set {}/{} items as {}".format(tried, succeeded, state)


def get_history(item):
    return mc.listHistory(item, pruneDagObjects=True, gl=True)


def get_history_deformers(item, envelope_attributes=False):
    """
    Return a list of every item in the history that has an enveloppe attribute.
    Optionnally returns directly the enveloppe attributes
    """
    envelope_attrs = []
    deformers = []
    for history_node in get_history(item):
        envelope_attr = '{}.envelope'.format(history_node)
        if mc.objExists(envelope_attr):
            logging.info('{}Found enveloppe_attr: {}'.format(
                SPACE, envelope_attr))
            envelope_attrs.append(envelope_attr)
            deformers.append(history_node)

    if envelope_attributes:
        return envelope_attrs
    return deformers

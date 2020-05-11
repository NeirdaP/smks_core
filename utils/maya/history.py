import maya.cmds as mc
import pprint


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

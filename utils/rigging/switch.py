import maya.cmds
from supa.tools.lib.py_tools.maya import name as maya_name
from supa.tools.lib.py_tools.maya import attributes


def create_switchable_duplicate(
        item_a, item_b, attrs, switch_attr, name='switchable'):
    # Check inputs
    wrong_attrs = []
    for attr in attrs:
        for item in (item_a, item_b):
            attr_name = '.'.join((item, attr))
            if not maya.cmds.objExists(attr_name):
                wrong_attrs.append(attr_name)
    if wrong_attrs:
        raise NameError(
            "{} attrs do not exist: {}".format(len(wrong_attrs), wrong_attrs))

    # Start Function
    base_name_a = maya_name.get_base_name(item_a)
    base_name_b = maya_name.get_base_name(item_b)
    switchable_duplicate = maya.cmds.duplicate(item_a, po=True, n=name)[0]

    for attr in attrs:
        blend = maya.cmds.createNode('blendColors', name='{}_{}_switch_blend')

        maya.cmds.connectAttr(switch_attr, '.'.join((blend, 'blender')))

        pairs = (
            (item_a, 'input1'),
            (item_b, 'input2'),
            ('output', switchable_duplicate)
        )
        for item, input_name in pairs:
            attributes.connect_attributes(
                '.'.join((item_a, attr)), '.'.join((blend, input_name)))

    return switchable_duplicate

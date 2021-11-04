# import maya.cmds
from smks_core.utils.python import logging_tools
import pymel_core as pm
# from smks_core.utils.maya import naming as maya_name
from smks_core.utils.maya import attributes
from smks_core.utils.maya import pymel_tools
from smks_core.rigging import naming


DEFAULT_NAMING_CONVENTION = naming.DEFAULT_NAMING_CONVENTION


def create_switchable_duplicate(
        source_a, source_b, attrs=['t', 'r', 's', 'ro'], switch_attr,
        naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    :param source_a: first item that should be alternative lead for duplicate
    :param source_b: second item that should be alternative lead for duplicate
    :param attrs: list of attributs that should be switched. Defaut is
    ['t', 'r', 's', 'ro'] for translate, rotate, scale and rotateOrder
    :param switch_attr: Maya attribute that should trigger the switch
    :return: switchable_duplicate
    :rtype: pm.nt.Transform
    """
    # Check inputs
    wrong_attrs = []
    for attr in attrs:
        for item in (source_a, source_b):
            attr_name = '.'.join((item, attr))
            if not pm.objExists(attr_name):
                wrong_attrs.append(attr_name)
    if wrong_attrs:
        raise NameError(
            "{} attrs do not exist: {}".format(len(wrong_attrs), wrong_attrs))

    # Start Function
    # source_a = maya_name.get_base_name(item_a)
    # source_b = maya_name.get_base_name(item_b)
    core_name_a = naming_convention.get_core_name(source_a)
    core_name_b = naming_convention.get_core_name(source_b)
    if core_name_a != core_name_b:
        LOGGER.warning('core_name_a: {}'.format(core_name_a))
        LOGGER.warning('core_name_b: {}'.format(core_name_b))
        raise NameError(
            'Unable to get a similar core_name from source_a and source_b.')

    type_source_a = source_a.type()
    type_source_b = source_b.type()
    if type_source_a != type_source_b:
        LOGGER.warning('type_source_a: {}'.format(type_source_a))
        LOGGER.warning('type_source_b: {}'.format(type_source_b))
        raise NameError(
            'Unable to get a similar item_type from source_a and source_b.')

    core_name = core_name_a
    item_type = source_a.type()
    switchable_duplicate = pm.duplicate(
        source_a, po=True, n=naming.convention.get_name(
            core_name, item_type))[0]

    for attr in attrs:
        make_switchable(
            switchable_duplicate, source_a, source_b, attr, switch_attr)

    return switchable_duplicate


def make_switchable(switchable, source_a, source_b, attr, switch_attr):
    """
    make dest rotateOrder attribute switch from source_a and source_b
    :param switchable: item that will recieve the switchable state on given
    attribute
    :param source_a: first source that switchable attr will recieve
    :param source_b: second source that switchable attr will recieve
    :param attr: attribute that will become switchable
    :param switch_attr: leader attribute that switched between source_a and
    source_b
    """
    if not isinstance(attr, basestring):
        raise TypeError('Expected an attr of type basestring, got {}'.format(
            type(attr)))
    switchable = pymel_tools.get_pymel_item(switchable)

    blend = pm.createNode('blendColors', name='{}_{}_switch_blend'.format(
        switchable.nodeName(), attr))

    pm.connectAttr(switch_attr, blend.blender)

    pairs = (
        (source_a, 'input1'),
        (source_b, 'input2'),
        ('output', switchable)
    )
    for src, dest in pairs:
        attributes.connect_attributes(
            '.'.join((src.name(), attr)),
            '.'.join((blend.name(), dest)))

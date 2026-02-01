# Pymel
import pymel.core as pm

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import check_type


# Core - Maya
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.core.nodes.attributes.connection_utils import connect_attributes

# Core - Pymel
from smks_core.src.pymel.core.virtual_instances.utils import get_pymel_item


def create_switchable_duplicate(
        source_a, source_b, switch_attr, attrs: tuple=('t', 'r', 's', 'ro'),
        naming_convention=DEFAULT_NAMING_CONVENTION) -> pm.nt.Transform:
    """

    Args:
        source_a: first item that should be alternative lead for duplicate
        source_b: second item that should be alternative lead for duplicate
        switch_attr: Maya attribute that should trigger the switch
        attrs: list of attributes that should be switched. Default is ('t',
        'r', 's', 'ro') for translate, rotate, scale and rotateOrder
        naming_convention:

    Returns: switchable_duplicate
    """

    # Check inputs
    wrong_attrs = []
    for attr in attrs:
        for item in (source_a, source_b):
            attr_name = '.'.join((item, attr))
            if not pm.objExists(attr_name):
                wrong_attrs.append(attr_name)
    if wrong_attrs:
        raise NameError(f"{len(wrong_attrs)} attrs do not exist: "
                        f"{wrong_attrs}")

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
    name = naming_convention.compute_name(core_name, item_type)
    switchable_duplicate = pm.duplicate(source_a, po=True, n=name)[0]

    for attr in attrs:
        make_switchable(switchable_duplicate, source_a, source_b, attr,
                        switch_attr)

    return switchable_duplicate


def make_switchable(switchable, source_a, source_b, attr, switch_attr):
    """
    Make dest rotateOrder attribute switch from source_a and source_b
    Args:
        switchable: item that will receive the switchable state on given
        attribute.
        source_a: first source that switchable attr will receive.
        source_b: second source that switchable attr will receive.
        attr: attribute that will become switchable.
        switch_attr: leader attribute that switched between source_a and
        source_b.
    """
    check_type(attr, str, 'attr')
    switchable = get_pymel_item(switchable)

    blend = pm.createNode('blendColors',
                          name=f'{switchable.nodeName()}_{attr}_switch_blend')

    pm.connectAttr(switch_attr, blend.blender)

    pairs = (source_a, 'input1'), (source_b, 'input2'), ('output', switchable)
    for src, dest in pairs:
        connect_attributes(f'{src.name()}.{attr}',
                           f'{blend.name()}.{dest}')

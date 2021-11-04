from smks_core.utils.python import logging_tools
import pymel.core as pm

SPACE = ' ' * 4


def add_attr():
    from smks_core.utils.maya import attributes, lib
    attr_types = lib.ATTR_TYPES
    LOGGER.info('attr_types: ')
    for _ in attr_types:
        LOGGER.info('{}- {}'.format(SPACE, _))

    settings = {
        'double3': (1, 1, 1),
    }
    for attr_type, default_value in settings.iteritems():
        test_item = pm.createNode('transform', n='{}_test'.format(attr_type))
        attr_name = 'my_{}_test'.format(attr_type)
        new_attr = attributes.add_attr(
            test_item, attr_type=attr_type, ln=attr_name)
        LOGGER.info('new_attr ({}): {}'.format(
            pm.addAttr(new_attr, q=True, dt=True), new_attr))
        new_attr.set(default_value)
        value = new_attr.get()
        if len(value) != len(default_value):
            raise RuntimeError(
                'new_attr.get() ({}) is different from default_value ({})'
                .format(new_attr.get(), default_value))
        for v, dv in zip(value, default_value):
            if not v == dv:
                raise RuntimeError(
                    'value {} is different from default_value {}'
                    .format(v, dv))
        # test_item.addAttr(attr_name, dt=attr_type)

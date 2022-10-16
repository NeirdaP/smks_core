from smks_core.logging import LOGGER, SPACE
import pymel.core as pm


def run():


def test_add_attr_default_value():
    from smks_core.utils.maya import attributes, lib
    attr_types = lib.ATTR_TYPES
    LOGGER.info('attr_types: ')
    for _ in attr_types:
        LOGGER.info('{}- {}'.format(SPACE, _))

    settings = {
        'double3': (1.01, 1.02, 1.03),
        'short3': (0, 1, 0),
    }
    tests = []
    for attr_type, default_value in settings.items():
        test_item = pm.createNode('transform', n='{}_test'.format(attr_type))
        attr_name = 'my_{}_test'.format(attr_type)
        new_attr = attributes.add_attr(
            test_item, attr_type=attr_type, ln=attr_name)
        LOGGER.info('new_attr ({}): {}'.format(
            pm.addAttr(new_attr, q=True, dt=True), new_attr))
        new_attr.set(default_value)
        tests.append([attr_type, default_value, new_attr])

    report = {}
    for attr_type, default_value, new_attr in tests:
        try:
            value = new_attr.get()
            if len(value) != len(default_value):
                raise RuntimeError(
                    'final value ({}) is different from default_value ({})'
                    .format(new_attr.get(), default_value))
            result = 'default_value ({}) has successfully been set!'
        except Exception as e:
            result = str(e)
        report[attr_type] = ('default_value', result)

        # for v, dv in zip(value, default_value):
        #     if not v == dv:
        #         raise RuntimeError(
        #             'value {} is different from default_value {}'
        #                 .format(v, dv))

        # test_item.addAttr(attr_name, dt=attr_type)

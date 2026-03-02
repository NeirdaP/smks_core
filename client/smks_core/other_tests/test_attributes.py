from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
import pymel.core as pm
from maya import cmds

from smks_core.src.maya.core.nodes.attributes.constants import ATTR_TYPES


def run():
    pass

def create_test_node(test_type):
    """
    Create an attribute holder tests node of type transform
    :return:
    :rtype:
    """
    test_node_name = '{}_test'.format(test_type)
    if cmds.objExists(test_node_name):
        AttributeError('An item named {} already exists'.format(test_node_name))
    new_test_node = pm.createNode('transform', n=test_node_name)
    if not cmds.objExists(test_node_name):
        AttributeError('Expected a test_node named {}, got {}'.format(
            test_node_name, new_test_node))
    return new_test_node


def add_test_attr(test_item, attr_type, attr_name):
    """
    Add a user defined tests attribute
    :param test_item:
    :type test_item:
    :param attr_type:
    :type attr_type:
    :param attr_name:
    :type attr_name:
    :return:
    :rtype:
    """
    from smks_core.src.pymel.core.nodes.attributes.utils import add_attr

    new_attr_name = '{}.{}'.format(test_item, attr_type)
    if cmds.objExists(new_attr_name):
        AttributeError('An item named {} already exists'.format(new_attr_name))

    # attr_name = 'my_{}_test'.format(attr_type)
    new_attr = add_attr(test_item, attr_type=attr_type, ln=attr_name)

    new_attr_name = '{}.{}'.format(test_item, attr_type)
    if not cmds.objExists(new_attr_name):
        AttributeError('Expected an attribute named {}, got {}'.format(
            new_attr_name, new_attr))

    return new_attr


def test_default_value(attribute, expected_default_value):
    value = attribute.get()
    if len(value) != len(expected_default_value):
        raise RuntimeError(
            'Expected default_value {}, got {}.'.format(
                expected_default_value, value))
    return 'default_value ({}) has successfully been set!'


def test_add_attr_default_value():
    LOGGER.info('attr_types: ')
    for _ in ATTR_TYPES:
        LOGGER.info('{}- {}'.format(SPACE, _))

    settings = {
        'double3': (1.01, 1.02, 1.03),
        'short3': (0, 1, 0),
    }
    tests = []
    for attr_type, default_value in settings.items():
        test_item = create_test_node(attr_type)
        new_attr = add_test_attr(test_item, attr_type)
        LOGGER.info('new_attr ({}): {}'.format(
            pm.addAttr(new_attr, q=True, dt=True), new_attr))
        new_attr.set(default_value)
        tests.append([attr_type, default_value, new_attr])

    # Test default values
    report = {}
    for attr_type, expected_default_value, attribute in tests:
        try:
            result = test_default_value(attribute, expected_default_value)
        except Exception as e:
            result = str(e)
        report[attr_type] = ('default_value', result)

        # for v, dv in zip(value, default_value):
        #     if not v == dv:
        #         raise RuntimeError(
        #             'value {} is different from default_value {}'
        #                 .format(v, dv))

        # test_item.addAttr(attr_name, dt=attr_type)


def create_connection_test_node(
        node_name, attribute_name='test_attribute', attribute_type='short'):
    test_node = create_test_node(node_name)
    test_attribute = add_test_attr(test_node, attribute_type)

    LOGGER.info('test_attribute ({}): {}'.format(
        pm.addAttr(test_attribute, q=True, dt=True), test_attribute))
    return test_attribute


def test_proxy_attribute():
    from smks_core.src.pymel.core.nodes.attributes.utils import \
        get_output_connections
    from smks_core.src.pymel.core.nodes.attributes.utils import \
        get_input_connections
    from smks_core.src.pymel.core.attributes_utils import add_proxy_attribute

    LOGGER.info('attr_types: ')
    for _ in ATTR_TYPES:
        LOGGER.info('{}- {}'.format(SPACE, _))

    attribute_type = 'short'
    attribute_name = 'my_{}_test'.format(attribute_type)

    input_node = create_test_node('input')
    input_attribute = add_test_attr(input_node, attribute_type, attribute_name)

    connected_node = create_test_node('connected')
    connected_attribute = add_test_attr(
        connected_node, attribute_type, attribute_name)

    pm.connectAttr(input_attribute, connected_attribute)

    output_attributes = []
    for i in range(2):
        output_node = create_test_node('output{}'.format(i))
        output_attribute = add_test_attr(
            output_node, attribute_type, attribute_name)
        pm.connectAttr(connected_attribute, output_attribute)
        output_attributes.append(output_attribute)

    input_connections = get_input_connections(connected_attribute)
    output_connections = get_output_connections(connected_attribute)
    LOGGER.info('input_connections: {}'.format(input_connections))
    LOGGER.info('output_connections: {}'.format(output_connections))

    settings = (
        ('output', (False, True)),
        ('input', (True, False)),
    )
    # final_report = {}
    for proxy_type, (input_state, output_state) in settings:
        # report = {}
        proxy_node = create_test_node('{}_proxy'.format(proxy_type))
        proxy_attribute = add_proxy_attribute(
            connected_node, proxy_node, attribute_name, input=input_state,
            output=output_state, force_locked=1)
        LOGGER.info('proxy_attribute: {}'.format(proxy_attribute))

        if input_state is False and output_state is True:
            expected_input_connections = [connected_attribute, ]
            expected_output_connections = output_attributes

        elif input_state is True and output_state is False:
            expected_input_connections = [input_attribute, ]
            expected_output_connections = [connected_attribute, ]

        else:
            raise RuntimeError(
                'Unexpected tests: input_state: {}, output_state: {}'.format(
                    input_state, output_state))

        proxy_input_connections = get_input_connections(proxy_attribute)
        proxy_output_connections = get_output_connections(proxy_attribute)

        for connection in expected_input_connections:
            missing_input_connections = []
            if len(proxy_input_connections) != len(expected_input_connections):
                raise AttributeError(
                    'Expected {} input_connections, got {}'.format(
                        len(expected_input_connections),
                        len(proxy_input_connections))
                )
            if connection not in proxy_input_connections:
                missing_input_connections.append(connection)
            if missing_input_connections:
                raise AttributeError(
                    'Expected input_connections {}, got missing connections: '
                    '{}'.format(expected_input_connections,
                                missing_input_connections))

        for connection in expected_output_connections:
            missing_output_connections = []
            if len(proxy_output_connections) != len(expected_output_connections):
                raise AttributeError(
                    'Expected {} output_connections, got {}'.format(
                        len(expected_output_connections),
                        len(proxy_output_connections))
                )
            # else:
            #     report['outputs_length'] = 'Got {} output_connections as ' \
            #                                'expected'.format(
            #         len(expected_output_connections))
            if connection not in proxy_output_connections:
                missing_output_connections.append(connection)
            if missing_output_connections:
                raise AttributeError(
                    'Expected output_connections {}, got missing connections: '
                    '{}'.format(expected_output_connections,
                                missing_output_connections))

        # final_report[proxy_type] = report

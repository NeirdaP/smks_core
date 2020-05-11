import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import joints
from supa.tools.lib.py_tools.rigging import create, rig_tools


def add_bend_and_stretch(chain_items):

    # Create controller
    chain_main_axis = joints.get_main_axis(chain_items)
    controller_name = 'bend_and_stretch_controller'
    controller = create.controller(
        controller_name=controller_name, chain_main_axis=chain_main_axis,
        controller_parent=chain_items[-1])

    # Create null
    null, controller = rig_tools.add_null(controller)
    maya.cmds.parent(null, world=True)
    logging.debug('null: {}'.format(null))

    logging.debug('chain_items:')
    for item in chain_items:
        logging.debug('    - {}'.format(item))

        # Connect translates to rotate
        for trans, rot, sign in (('ty', 'rz', 1), ('tz', 'ry', -1)):
            source_attr = '.'.join((controller, trans))
            if sign < 0:
                reverse_mult = maya.cmds.createNode(
                    'multDoubleLinear',
                    name='_'.join((item, rot, 'reverse_mult')))
                maya.cmds.connectAttr(
                    source_attr, '.'.join((reverse_mult, 'input1')))
                maya.cmds.setAttr('.'.join((reverse_mult, 'input2')), sign)
                source_attr = '.'.join((reverse_mult, 'output'))
            maya.cmds.connectAttr(source_attr, '.'.join((item, rot)))

        set_range = maya.cmds.createNode(
            'setRange',
            name='_'.join((item, 'squash', 'and', 'stretch', 'setRange')))

        settings = (
            ('oldMinX', -7.5),
            ('oldMaxX', 7.5),
            ('minX', 0),
            ('maxX', 7.5 / 4),
        )
        for attr, value in settings:
            logging.debug(
                'Setting {}.{} to value {}...'
                .format(set_range, attr, value))
            maya.cmds.setAttr('.'.join((set_range, attr)), value)

        connections = (
            (
                '.'.join((controller, 'tx')),
                '.'.join((set_range, 'valueX'))),
            (
                '.'.join((set_range, 'outValueX')),
                '.'.join((item, 'sx'))),
        )
        for source, dest in connections:
            logging.debug('Connecting {} --> {}...'.format(source, dest))
            maya.cmds.connectAttr(source, dest)

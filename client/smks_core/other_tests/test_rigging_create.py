import pymel.core as pm
import traceback

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pymel.core.nodes.dag.dag_node_utils import dag_node
from smks_core.src.maya.core.nodes.dag.shapes.constants import SHAPE_TYPES
from smks_core.src.maya.core.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.src.maya.core.nodes.xforms.constants import (MAYA_IDENTITY,
                                                            DEFAULT_SCALE)
from smks_core.other_tests.abstract_test import AbstractTest
from smks_core.src.exceptions import HierarchyError
from smks_core.src.maya.rigging.constants import (DEFAULT_AIM_AXIS,
                                                  DEFAULT_CONTROLLER)


class RiggingCreateTest(AbstractTest):
    def __init__(self):
        super().__init__()

    def run(self):
        # ind = Indent(indent)

        tested_shape_types = [None, ]
        tested_shape_types.extend(SHAPE_TYPES)

        test_parent = pm.createNode('transform', name='test_parent_tmp')

        for tr_type in TRANSFORM_TYPES:
            for shape_type in tested_shape_types:
                for parent in [None, test_parent]:
                    try:
                        self.runned += 1
                        test_id = (tr_type, shape_type, parent)
                        item = dag_node(
                            name='new_item#',
                            parent=parent,
                            shape_type=None,
                            matrix=list(MAYA_IDENTITY),
                            scale=DEFAULT_SCALE,
                            shape_direction=DEFAULT_AIM_AXIS,
                            shape_preset=DEFAULT_CONTROLLER,
                            transform_type=tr_type)
                        if item.type() != tr_type:
                            raise TypeError(
                                'Expected a transform of type {}, got: {}'
                                .format(tr_type, item.type()))
                        if item.getParent() != parent:
                            raise HierarchyError(
                                'Expected {} as a parent, got: {}'.format(
                                    parent, item.getParent()))
                        self.successes.append([test_id, item])
                    except Exception as e:
                        traceback.print_exc()
                        self.fails.append([test_id, str(e)])
                        LOGGER.error(f'{SPACE}!! {e} !!')
        self.get_report()


def run():
    """Test rigging.create functions."""
    LOGGER.info('Testing create_item function...')
    try:
        test_instance = RiggingCreateTest()
        return test_instance.run()
    except Exception:
        raise

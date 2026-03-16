from maya import cmds

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.core.nodes.constraints.constants import CONSTRAINT_TYPES


def get_constraint_leaders(constraint):
    connections = cmds.listConnections('{}.target'.format(constraint))
    leaders = []
    for connection in connections:
        if connection != constraint and connection not in leaders:
            leaders.append(connection)
    LOGGER.info('leaders: {}'.format(leaders))
    return leaders


def get_constraints_leaders(constraints=None):
    if not constraints:
        constraints = cmds.ls(type='constraint', sl=True)
    leaders = []
    for constraint in constraints:
        leaders += get_constraint_leaders(constraint)
    lead_amnt = len(leaders)
    const_amnt = len(constraints)
    lead_plural = 's' * (lead_amnt > 1)
    const_plural = 's' * (const_amnt > 1)
    LOGGER.info(f'returning {lead_amnt} leader{lead_plural}, '
                f'from {const_amnt} constraint{const_plural}.')
    return leaders


def get_all_constraints():
    """."""
    constraints = []
    for c_type in CONSTRAINT_TYPES:
        constraints.extend(cmds.ls(type='{}Constraint'.format(c_type)))
    return constraints

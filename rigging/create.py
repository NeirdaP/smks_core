"""Create Module."""

import pymel.core as pm
from smks_core.logging import LOGGER, SPACE
from smks_core.utils.maya.lib import IDENTITY, TRANSFORM_TYPES, SHAPE_TYPES
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.rigging import DEFAULT_TRANSFORM_TYPE, DEFAULT_CONTROLLER
from smks_core.rigging import DEFAULT_DIRECTION, DEFAULT_SCALE


# def create_node(
#         core_name, node_type, side=None, parent=None,
#         naming_convention=DEFAULT_NAMING_CONVENTION):
#     transform_types = {
#         'group': 'transform',
#         'joint': 'joint',
#     }
#     transform_type = transform_types.get(node_type)
#     node_name = naming_convention.get_name(
#         core_name=core_name, item_type=node_type, side=side)
#     node = pm.createNode(transform_type, name=node_name, parent=parent)
#     return node


# def create_group(name, children=[], parent=None):
#     """Create a group with the given name and optionnal children parented."""
#     new_group = create_transform(
#         transform_type=DEFAULT_TRANSFORM_TYPE, name=name, parent=parent)

#     valid_children = []
#     if children:
#         for child in children:
#             if not pm.objExists(child):
#                 LOGGER.warning(
#                     "Given child name '{}' does not exist".format(child))
#             else:
#                 if len(pm.ls(child)) > 1:
#                     LOGGER.warning(
#                         "More than one child named '{}' has been found, "
#                         "therefore Ignoring it.".format(child))
#                 else:
#                     valid_children.append(child)

#     if valid_children:
#         valid_children_length = len(valid_children)
#         children_length = len(children)
#         if valid_children_length < children_length:
#             LOGGER.warning(
#                 "Only {}/{} valid children have been found from given children"
#                 " list.".format(valid_children_length, children_length))
#         pm.parent(valid_children, new_group)
#     else:
#         LOGGER.warning(
#             'No valid children could be fround from given children list.')

#     return new_group

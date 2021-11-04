from smks_core.utils.python import logging_tools
import maya.cmds


LOGGER = logging_tools.get_smks_core_logger()

SPACE = ' ' * 4


def get_shaped_children(item):
    shaped_children = []
    children = maya.cmds.listRelatives(item, children=True)
    if children:
        LOGGER.debug('{}children:'.format(SPACE))
        for child in children:
            LOGGER.debug('{}- {}'.format(SPACE * 2, child))
            shapes = maya.cmds.listRelatives(child, shapes=True)
            if shapes:
                LOGGER.debug(
                    '{}children has shape. Adding it to shaped_children...'
                    .format(SPACE * 2))
                shaped_children.append(child)

            shaped_children.extend(get_shaped_children(child))

    return shaped_children


def get_hierarchy_dict(item, list_shapes=False):
    hierarchy_dict = {}
    children = maya.cmds.listRelatives(item, children=True)
    LOGGER.debug('{}children:{}'.format(SPACE, children))

    shapes = maya.cmds.listRelatives(item, shapes=True)
    LOGGER.debug('{}shapes: {}'.format(SPACE, shapes))
    if children:
        relevent_children = children
        if shapes:
            relevent_children = [
                child for child in children if child not in shapes]
        if relevent_children:
            LOGGER.debug('{}relevent_children:'.format(SPACE))
            children_dict = {}
            for child in relevent_children:
                children_dict[child] = {}
                LOGGER.debug('{}- {}'.format(SPACE * 2, child))
                if list_shapes:
                    shapes = maya.cmds.listRelatives(child, shapes=list_shapes)
                    if shapes:
                        LOGGER.debug(
                            '{}child has shape. Adding it to shaped_children'
                            '...'.format(SPACE * 2))
                        for shape in shapes:
                            children_dict[child].append(shape)

                children_dict.update(get_hierarchy_dict(child))

            hierarchy_dict[item] = children_dict

    return hierarchy_dict


def add_grouped_blendshapes(base_item, bs_grp):
    bs = get_shaped_children(bs_grp)
    bsNode = maya.cmds.blendShape(bs, base_item, '{}_bsNode'.format(base_item))

    return bsNode

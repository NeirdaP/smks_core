import traceback

from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE

# Core
from smks_core.src.maya.core.nodes.dag.constants import TRANSFORM_TYPES


def create_connected_clone(original_root_object, search, replace):
    logger = LOGGER.getLogger("smks_core")

    if not original_root_object:
        raise RuntimeError("Please select an object to clone first.")

    if not cmds.objExists(original_root_object):
        raise RuntimeError(
            "Given original_root_object '{}' does not exist.\n".format(
                original_root_object))

    if type(search) is 'str':
        raise RuntimeError(
            "Given 'search' argument is of type '{}' instead of 'str'\n"
            .format(type(search)))

    if type(replace) is 'str':
        raise RuntimeError(
            "Given 'replace' argument is of type '{}' instead of 'str'\n"
            .format(type(replace)))

    cmds.undoInfo(openChunk=True)
    try:
        original_objects = [original_root_object]

        original_relatives = cmds.listRelatives(
            original_root_object, type='transform', ad=True)

        original_objects += original_relatives

        logger.debug('original_objects: {}'.format(original_objects))

        # duplicate object and it's shape
        logger.debug('{}duplicating original_objects...'.format(SPACE))
        duplicated_objects = cmds.duplicate(original_root_object, rc=True)
        if len(duplicated_objects) != 1:
            logger.warning("More than 1 object was duplicated.")

        clone_root_object = duplicated_objects[0]
        logger.debug(
            'Sucessfully duplicated original_root_object "{}" as "{}" '
            'and all of its children\n'
            .format(original_root_object, clone_root_object))

        cloned_objects = [clone_root_object]

        cloned_relatives = cmds.listRelatives(
            clone_root_object, type='transform', ad=True)
        cloned_objects += cloned_relatives

        logger.debug('cloned_objects: {}'.format(cloned_objects))

        # unparent
        logger.debug(
            "{}unparenting clone_root_object '{}'...".format(
                SPACE, clone_root_object))
        cmds.parent(clone_root_object, world=True)

        logger.debug("{}(original_object) | (cloned_object)".format(SPACE * 2))
        for original_object, cloned_object in zip(
                original_objects, cloned_objects):
            logger.debug(
                "{}'{}' | '{}'".format(
                    SPACE * 2, original_object, cloned_object))

            object_type = cmds.objectType(cloned_object)
            if object_type not in TRANSFORM_TYPES:
                logger.warning(
                    "{}{} is of type '{}' which is not an allowed type. "
                    "Skipped".format(SPACE * 3, cloned_object, object_type))
            else:
                logger.debug('{}Connecting attributes...'.format(SPACE * 4))
                transform_attributes = []
                for channel in 'trs':
                    for axis in 'xyz':
                        transform_attributes.append(
                            '{}{}'.format(channel, axis))
                attributes = transform_attributes

                custom_attributes = cmds.listAttr(
                    original_object,
                    serDefined=True,
                    settable=True,
                    unlocked=True,
                    keyable=True,
                    connectable=True,
                    visible=True)
                if custom_attributes:
                    attributes = transform_attributes + custom_attributes

                for attribute in attributes:
                    original_attr = '{}.{}'.format(original_object, attribute)
                    clone_attr = '{}.{}'.format(cloned_object, attribute)

                    original_value = cmds.getAttr(original_attr)
                    clone_value = cmds.getAttr(clone_attr)

                    original_value_type = type(original_value)
                    clone_value_type = type(clone_value)

                    logger.debug(
                        "{}original_value type: {}".format(
                            SPACE * 4, original_value_type))

                    logger.debug(
                        "{}clone_value type: {}".format(
                            SPACE * 4, clone_value_type))

                    valid_types = (float, int)
                    valid = 0
                    for valid_type in valid_types:
                        if isinstance(original_value, valid_type):
                            valid = 1

                    if valid:
                        delta = original_value - clone_value
                        tolerance = 0.0001

                        if delta > tolerance or delta < (-1 * tolerance):
                            logger.error(
                                "{}clone_attr's value '{}' is different "
                                "from original_attr's value '{}'".format(
                                    SPACE * 6, clone_value, original_value))
                            logger.debug(
                                "{}Skipping connection from clone_attr '{}' "
                                "to original_attr '{}'".format(
                                    SPACE * 6, clone_attr, original_attr))

                    logger.debug(
                        '{}{} --> {} ...'.format(
                            SPACE * 4, clone_attr, original_attr))
                    cmds.connectAttr(clone_attr, original_attr)

                # Rename original_object
                logger.debug(
                    '{}renaming original_object: {}...'.format(
                        SPACE * 3, original_object))
                original_object_rename = original_object.replace(
                    search, replace)
                logger.debug(
                    '{}new name will be: {}'.format(
                        SPACE * 3, original_object_rename))
                original_object = cmds.rename(
                    original_object, original_object_rename)
                logger.debug(
                    '{}renamed into: {}'.format(SPACE * 3, original_object))

                # Rename cloned_object
                logger.debug(
                    '{}renaming {}...'.format(SPACE * 3, cloned_object))
                if cloned_object.endswith('1'):
                    cloned_object_rename = cloned_object[:-1]
                else:
                    cloned_object_rename = cloned_object

                logger.debug(
                    '{}new name will be: {}'.format(
                        SPACE * 3, cloned_object_rename))
                cloned_object = cmds.rename(cloned_object, cloned_object_rename)
                logger.debug(
                    '{}renamed into: {}'.format(SPACE * 3, cloned_object))
    except Exception:
        traceback.print_exc()
    cmds.undoInfo(closeChunk=True)

    return True

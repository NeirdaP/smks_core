import pprint
from smks_core.logging import LOGGER
import maya.cmds
from smks_core.utils.maya import naming
from smks_core.rigging import selection_sets


def create_character_sets(type_suffix):
    LOGGER.info('Creating character sets...')
    LOGGER.info('type_suffix: {}'.format(type_suffix))
    sides = ('', 'c', 'l', 'r')
    center_body_parts = (
        (
            'head_global',
            (
                'neck', 'head', 'jaw', 'ears', 'tongue', 'teeth', 'eyes',
                'eyelid', 'eyebrow', 'hair',
            )
        ),
        ('torso_global', ('root', 'spine', 'pelvis', 'shoulders'))
    )

    side_body_parts = (
        ('arm_global', ('clavicle', 'arm')),
        ('hand_global', ('hand', 'metacarpal', 'finger')),
        ('leg_global', ('leg',)),
        ('foot_global', ('foot', 'toes')),
    )

    body_parts = []
    for center_body_part, center_sub_parts in center_body_parts:
        sided_sub_parts = []
        for sub_part in center_sub_parts:
            for side in sides:
                sided_sub_parts.append('{}_{}'.format(side, sub_part))
        body_parts.append((center_body_part, sided_sub_parts))
    body_parts.extend(side_body_parts)
    LOGGER.info('body_parts:')
    pprint.pprint(body_parts)

    every_part = []
    body_sets = []
    registered_items = []
    for body_part, sub_parts in body_parts:
        for side in sides:
            print(
                "\nBody part '{}' has {} sub-parts:"
                .format(body_part, len(sub_parts)))
            sided_body_part = body_part
            if side:
                sided_body_part = '{}_{}'.format(side, body_part)
            sub_sets = []
            for sub_part in sub_parts:
                print '    - {}'.format(sub_part)
                sided_sub_part = sub_part
                if side:
                    sided_sub_part = '{}_{}'.format(side, sub_part)
                if sided_sub_part in every_part:
                    LOGGER.error(
                        "sided_sub_part '{}' cannot be declared with '{}' "
                        "since it has already been assigned to a previous "
                        "body_part!".format(sided_sub_part, sided_body_part))
                LOGGER.debug(
                    "Adding sided_sub_part '{}' to every_part list...")
                name_pattern = '{}*{}'.format(sided_sub_part, type_suffix)
                set_name = '{}_{}_set'.format(sided_sub_part, type_suffix)
                remove_name_pattern = '{}*_tip_{}'.format(
                    sided_sub_part, type_suffix)
                items = naming.get_items_from_name_pattern(name_pattern)
                if items:
                    every_part.append(sided_sub_part)
                    sub_set = selection_sets.create_set(
                        name_pattern, set_name, remove_name_pattern)
                    sub_sets.append(sub_set)
                    registered_items.extend(maya.cmds.sets(set_name, q=True))
            if sub_sets:
                body_set_name = '{}_{}_set'.format(
                    sided_body_part, type_suffix)
                body_set = selection_sets.create_set(sub_sets, body_set_name)
                body_sets.append(body_set)

    if body_sets:
        # Create full body set
        full_body_set = selection_sets.create_set(
            body_sets, 'all_{}_set'.format(type_suffix))

        # Add every missing items to the all_anim_set
        all_items = maya.cmds.ls('*{}'.format(type_suffix), sn=True)
        tip_items = maya.cmds.ls('*_tip_{}'.format(type_suffix), sn=True)

        # registered_items = maya.cmds.sets(full_body_set, query=True)
        print 'registered_items:'
        for item in registered_items:
            print item

        unwanted_items = registered_items + tip_items
        unregistered_items = [
            item for item in all_items
            if item not in unwanted_items
        ]
        if unregistered_items:
            print 'unregistered_items:'
            for item in unregistered_items:
                print item
            maya.cmds.sets(unregistered_items, addElement=full_body_set)

    return full_body_set

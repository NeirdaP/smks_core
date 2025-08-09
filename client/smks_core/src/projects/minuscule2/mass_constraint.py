import maya.cmds


def get_items_from_pattern(pattern):
    items = maya.cmds.ls(pattern, sn=True)

    return items


def create_mass_constraint(source_name, destination_pattern):

    source_item = get_items_from_pattern(source_name)
    destination_items = get_items_from_pattern(destination_pattern)

    constraint_nodes = []
    for destination_item in destination_items:
        print((
            "Constraining destination_item '{}' by source item '{}'"
            .format(destination_item, source_item)))

        constraint_node = maya.cmds.parentConstraint(
            source_item, destination_item, mo=True)

        if constraint_node:
            constraint_nodes.append(constraint_node)

    print("Created {} constraint nodes.".format(len(constraint_nodes)))

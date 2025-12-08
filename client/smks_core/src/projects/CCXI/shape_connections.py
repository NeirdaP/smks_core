from maya import cmds


def connect_shape_driver(shape_driver: str=None,
                         bs_node_prefixes: list[str]=None,
                         bs_node_suffix=None):
    """

    Args:
        shape_driver: Shape driver (node with attributes) name. defaults to
        "shapeDriver".
        bs_node_prefixes: Destination blendShape node prefixes (1 for each).
        Defaults to ["blendshapes", "eyelashes", "eyebrows"]
        bs_node_suffix: Destination blendShape node suffix (1 for all).
        Defaults to "bsNode"

    Returns:

    """
    if shape_driver is None:
        shape_driver = "shapeDriver"

    if bs_node_prefixes is None:
        bs_node_prefixes = ["blendshapes", "eyelashes", "eyebrows"]

    if bs_node_suffix is None:
        bs_node_suffix = "_bsNode"

    for attr in cmds.listAttr(shape_driver, ud=True):
        source_attr = f"{shape_driver}.{attr}"
        print(f"{source_attr=}")
        for prefix in bs_node_prefixes:
            try:
                bs_node = f"{prefix}{bs_node_suffix}"
                print(f"\t{bs_node=}")
                destination_attrs = cmds.listAttr(f"{bs_node}.w", m=True)
                for d_attr in destination_attrs:
                    # print(f"\t\tComparing {attr} with {d_attr}")  # too noisy
                    if attr in d_attr:
                        dest_attr = f"{bs_node}.{d_attr}"
                        print(f"\t\tConnecting: {source_attr} -> {dest_attr}")
                        cmds.connectAttr(source_attr, dest_attr, f=True)
            except (RuntimeError, ValueError) as e:
                print(f"{e} -> skipped.")

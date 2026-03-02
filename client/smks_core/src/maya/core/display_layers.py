from maya import cmds


def get_empty_layers():
    layers = cmds.ls(typ='displayLayer')
    empty_layers = []
    if layers:
        for layer in layers:
            members = cmds.editDisplayLayerMembers(layer, query=True)
            if not members:
                empty_layers.append(layer)
    return empty_layers


def delete_empty_layers():
    empty_layers = get_empty_layers()
    for layer in empty_layers:
        try:
            cmds.delete(layer)
        except Exception as e:
            pass

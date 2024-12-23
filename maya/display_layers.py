from maya import cmds as mc


def get_empty_layers():
    layers = mc.ls(typ='displayLayer')
    empty_layers = []
    if layers:
        for layer in layers:
            members = mc.editDisplayLayerMembers(layer, query=True)
            if not members:
                empty_layers.append(layer)
    return empty_layers


def delete_empty_layers():
    empty_layers = get_empty_layers()
    for layer in empty_layers:
        try:
            mc.delete(layer)
        except Exception as e:
            pass

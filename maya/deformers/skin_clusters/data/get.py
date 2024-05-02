from maya import cmds as mc

from smks_core.logging import LOGGER, SPACE


def get_skin_clusters(item):
    relatives = item.getShapes(shapes=True, ni=False)

    skin_clusters = set()
    for relative in relatives:
        print(f'    {relative}')
        connections = relative.listConnections(type='skinCluster')
        for connection in connections:
            print(f'        {connection}')
            skin_clusters.add(connection)

    print('\n\nskin_clusters:')
    for skin_cluster in skin_clusters:
        print(f'    {skin_cluster}')


def get_missing_influences(skin_data):
    """Get a list of every missing influence from a skin data."""
    influences = skin_data.get('influences')
    missing_influences = []
    for influence in influences:
        if not mc.objExists(influence):
            LOGGER.warning(f"{SPACE}- influence: '{influence}' does not exist "
                           f"in the current scene and will be ignored.")
            missing_influences.append(influence)
    return missing_influences


def get_skin_data_dict_info(skin_data_dict, info):
    deformer_weight_dict = skin_data_dict.get('deformerWeight')

    if info in ('fileName', 'worldMatrix'):
        header_info_dict = deformer_weight_dict.get('headerInfo')
        return header_info_dict.get(info)
    elif info in ('name', 'group', 'stride', 'size', 'max', 'points'):
        shapes_list = deformer_weight_dict.get('shapes')
        infos = []
        for shape_dict in shapes_list:
            infos.append(shape_dict.get(info))
        return infos
    elif info in ('deformer', 'source', 'shape', 'layer', 'defaultValue',
                  'points'):
        weights_list = deformer_weight_dict.get('weights')
        infos = []
        for weights_dict in weights_list:
            infos.append(weights_dict.get(info))
        return infos

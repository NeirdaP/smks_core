from smks_core.exceptions import SupaException
from smks_core.python.lists import print_list


class MultipleSkinClustersError(SupaException):
    def __init__(self, item, skin_clusters):
        print_list(skin_clusters, f'{item} skinCluster')
        super().__init__(f'Expected only one single skinCluster deforming '
                         f'{item}, got {len(skin_clusters)} skinCluster '
                         f'nodes. See script editor for more details.')
        self.item = item
        self.skin_clusters = skin_clusters

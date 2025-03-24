class SkinClusterTuple(object):
    def __init__(self, geometry, skin_clusters, skin_cluster):
        super().__init__()
        self.geometry = geometry
        self.skin_clusters = skin_clusters
        self.skin_cluster = skin_cluster
        self.has_many_skin_clusters = len(skin_clusters) > 1
        self.index = None
        self.shape_orig = None

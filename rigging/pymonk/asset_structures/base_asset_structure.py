class BaseAssetStructure(object):
	def __init__(self):
		super(BaseAssetStructure, self).__init__()

	@property
	def name(self):
		return self.__class__.__name__

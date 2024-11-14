class AssetStructure(object):
	dict = None
	def __init__(self):
		super().__init__()

	@classmethod
	def get_name(cls):
		return cls.__name__

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.python.dicts import count_key_occurrences


class AssetStructure(object):
	dict = None

	def __init__(self):
		super().__init__()

	@classmethod
	def get_name(cls):
		return cls.__name__

	@property
	def depth(self) -> int:
		return count_key_occurrences(self.dict, PymonkEnum.CHILDREN_KEY)

	@property
	def root_dict(self) -> dict:
		"""
		Returns:
			dict associated with Root Key in dict.
		"""
		return self.dict.get(PymonkEnum.ROOT)

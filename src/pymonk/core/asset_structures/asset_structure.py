from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.python.dicts import count_key_occurrences
from smks_core.src.python.object_types import check_type


class AssetStructure(object):
	dict = None

	def __init__(self):
		super().__init__()

	@classmethod
	def get_name(cls):
		return cls.__name__

	@property
	def depth(self) -> int:
		depth = count_key_occurrences(self.dict, PymonkEnum.CHILDREN_KEY)
		check_type(depth, int, 'depth')  # TODO - Remove later
		return depth

	@property
	def root_dict(self) -> dict:
		"""
		Returns:
			dict associated with Root Key in dict.
		"""
		return self.dict.get(PymonkEnum.ROOT)

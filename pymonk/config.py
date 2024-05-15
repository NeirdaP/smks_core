from collections import namedtuple

from smks_core.pipe.config import DataType, DataTypesExtension


PymonkDataType = namedtuple('PymonkDataType', ['name', 'ext'])
SKIN_DATA_TYPE = PymonkDataType(name=DataType.SKIN,
                                ext=DataTypesExtension.SKIN)
SHAPES_DATA_TYPE = PymonkDataType(name=DataType.SHAPES,
                                  ext=DataTypesExtension.SHAPES)
GUIDES_DATA_TYPE = PymonkDataType(name=DataType.GUIDES,
                                  ext=DataTypesExtension.GUIDES)
ASSET_STRUCTURE_DATA_TYPE = PymonkDataType(
        name=DataType.ASSET_STRUCTURE, ext=DataTypesExtension.ASSET_STRUCTURE)


def get_data_type_from_name(name):
    data_types_dict = {
        DataType.SKIN                 : SKIN_DATA_TYPE,
        DataType.SHAPES               : SHAPES_DATA_TYPE,
        DataType.GUIDES               : GUIDES_DATA_TYPE,
        DataType.ASSET_STRUCTURE      : ASSET_STRUCTURE_DATA_TYPE}
    return data_types_dict.get(name)

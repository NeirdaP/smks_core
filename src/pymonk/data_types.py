from collections import namedtuple

from smks_core.src.pipe.config import DataType, DataTypesExtension

PymonkDataType = namedtuple('PymonkDataType', ['name', 'ext'])
SKIN_DATA_TYPE = PymonkDataType(name=DataType.SKIN,
                                ext=DataTypesExtension.SKIN)
GUIDE_JOINTS_SHAPE_DATA_TYPE = PymonkDataType(name=DataType.GUIDE_JOINTS_SHAPE,
                                              ext=DataTypesExtension.SHAPES)
ANIMS_SHAPE_DATA_TYPE = PymonkDataType(name=DataType.ANIMS_SHAPE,
                                       ext=DataTypesExtension.SHAPES)
GUIDES_DATA_TYPE = PymonkDataType(name=DataType.GUIDES,
                                  ext=DataTypesExtension.GUIDES)
ASSET_STRUCTURE_DATA_TYPE = PymonkDataType(
        name=DataType.ASSET_STRUCTURE, ext=DataTypesExtension.ASSET_STRUCTURE)


def get_data_type_from_name(name):
    data_types_dict = {
        DataType.SKIN              : SKIN_DATA_TYPE,
        DataType.GUIDE_JOINTS_SHAPE: GUIDE_JOINTS_SHAPE_DATA_TYPE,
        DataType.ANIMS_SHAPE       : ANIMS_SHAPE_DATA_TYPE,
        DataType.GUIDES            : GUIDES_DATA_TYPE,
        DataType.ASSET_STRUCTURE   : ASSET_STRUCTURE_DATA_TYPE}
    return data_types_dict.get(name)

from smks_core.src.smks_utils.maths import AXES

from .enums import MayaAttributeType


DISPLAY_TYPES = ('Normal', 'Template', 'Reference')
MULTI_ATTRIBUTE_TYPES = (MayaAttributeType.SHORT2,
                         MayaAttributeType.LONG2,
                         MayaAttributeType.FLOAT2,
                         MayaAttributeType.DOUBLE2,
                         MayaAttributeType.SHORT3,
                         MayaAttributeType.LONG3,
                         MayaAttributeType.FLOAT3,
                         MayaAttributeType.DOUBLE3,
                         MayaAttributeType.COMPOUND)
ATTR_TYPES = (MayaAttributeType.DOUBLE, MayaAttributeType.FLOAT,
              MayaAttributeType.FLOAT3)

MULTI_TO_SIMPLE_TYPES = {attr_type: attr_type[:-1]
                         for attr_type in MULTI_ATTRIBUTE_TYPES
                         if attr_type[-1] in '23'}
MULTI_TO_SIMPLE_TYPES[MayaAttributeType.COMPOUND] = MayaAttributeType.DOUBLE
XFORM_ATTRIBUTES = tuple([c + a for c in 'trs' for a in AXES])
XFORM_ATTS_EXTENDED = tuple(list(XFORM_ATTRIBUTES) + list('trs'))
JOINTS_XFORM_ATTS_EXTENDED = tuple(list(XFORM_ATTS_EXTENDED)
                                   + [f'jo{axis}' for axis in AXES] + ['jo'])
CHANNELS = tuple('rgb')
FORBIDDEN_ATTRIBUTE_TYPES = ('Tdata', 'typed', )
FORBIDDEN_DATA_TYPES = ('TdataNumeric', 'double2')
RO_ATTR = 'rotateOrder'
ROTATE_ORDERS = ['xyz',
                 'yzx',
                 'zxy',
                 'xzy',
                 'yxz',
                 'zyx']

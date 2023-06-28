from smks_core.utils.maya.axes import AXES

DISPLAY_TYPES = ('Normal', 'Template', 'Reference')
MULTI_ATTRIBUTE_TYPES = ('short2', 'long2', 'float2', 'double2',
                         'short3', 'long3', 'float3', 'double3',
                         'compound')
ATTR_TYPES = ('double', 'float', 'double3')
MULTI_TO_SIMPLE_TYPES = {
    attr_type: attr_type[:-1]
    for attr_type in MULTI_ATTRIBUTE_TYPES
    if attr_type[-1] in ['2', '3']
}
MULTI_TO_SIMPLE_TYPES['compound'] = 'double'
XFORM_ATTRIBUTES = tuple([c + a for c in 'trs' for a in AXES])
XFORM_ATTS_EXTENDED = tuple(list(XFORM_ATTRIBUTES) + list('trs'))
JOINTS_XFORM_ATTS_EXTENDED = tuple(list(XFORM_ATTS_EXTENDED)
                                   + [f'jo{axis}' for axis in AXES] + ['jo'])

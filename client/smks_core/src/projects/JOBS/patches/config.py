# NAMESPACE = 'generic02_id1:'

NAMESPACE = ''

# Project Settings
DEFAULT_SIZE = 1.0
ADULT_SIZE = 1.2

# NAMESPACE = 'generic02_id1:'
# TEETH_ATTR = 'teeth_design'

SIDES = 'lr'

HUMAN_RIG_COMPOUND_GRP = 'generic02|rig_root_grp|rig_compound_grp'
DOG_RIG_COMPOUND_GRP = 'dogGeneric001|rig_root_grp|rig_compound_grp'
POSITION_ANIM = 'position_anim'
COG_NULL = 'cog_1_null'

COG_HEELS_POS = [0.0, 28.45143699645996, 4.135988712310791]

WIRE_NAME = 'top_wire'


class LimbProp(object):
    def __init__(self, limb: str, props: tuple):
        super().__init__()
        self.limb = limb
        self.props = props


HEELS_PROPS = ('shoes002', )

GLOVES_PROPS = (
    'accessory007',
    'accessory008',
    'accessory014',
    'accessory017',
)

ADULT_TEETH = 'adult'

ASSET_NAME_TO_TEETH = {
    'bernard': ('bernard', 'bernard002', 'bernard003', 'bernard004',
                'bernard005', 'bernard006', 'bernard007', 'bernard008',
                'bernard009', 'bernard010', 'bernard011', 'bernard012',
                'bernard013', 'bernard014', ),
    'discarded': ('',),
    'kid': ('',),
    'mono_discarded': ('',)
}


class JobsTags:
    ADULT = 'adult'
    MUSTACHE = 'mustache'
    HEELS = 'heels'
    WOMAN_LIPS = 'woman_lips'

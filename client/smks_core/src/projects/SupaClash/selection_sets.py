from smks_core.src.maya.rigging.selection_sets import SelectionSetsBuilder


class SupaClashSelectionSetsBuilder(SelectionSetsBuilder):
    """
    SubClassed variation of regular SelectionSets adapted to Supercell rigs.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self._sides = {
            'arm': ('Lf', 'Rt'),
            'leg': ('Lf', 'Rt'),
        }

        self._sub_sides = {
            'spine': (None, 'Md'),
            'facial': (None, 'Md', 'Lf', 'Rt'),
            'head': (None, 'Md', 'Mid', 'Lf', 'Rt'),
            'cloth': (
                None,
                'Lf',
                'Rt',
                'Lf_B',
                'Rt_B',
                'Bk',
                'Fw',
                'Lf_Bk',
                'Lf_Fw',
                'Rt_Fw',
                'Rt_Bk',
            ),
        }
        self._suffixes = ('Ctrl', 'anim')

        self._sub_limbs = {
            'arm': (
                'clavicle',
                'arm',
                'wrist',
                'hand',
                'thumb',
                'index',
                'middle',
                'ring',
                'pinky',
                'cuff',
            ),
            'leg': ('leg', 'ankle', 'toe', 'heelFlap', 'shoeCurl'),
            'spine': (
                'lowerBody',
                'midBody',
                'upperBody',
                'fk',
                'hip',
            ),
            'head': (
                'lowerNeck',
                'midNeck',
                'upperNeck',
                'head',
                'ear',
                'hair',
                'mulet',
                'mullet',
            ),
            'cloth': (
                'Belt',
                'belt',
                'buckle',
                'Cape',
                'loin',
                'crown',
                'skirt',
                'sandal',
                'connectorBuckle',
                'suspender',

            ),
            'facial': (
                'cheek',
                'eye',
                'lid',
                'mouth',
                'stache',
                'mustache',
                'nostril',
                'tear',
                'lowerLid',
                'upperLid',
                'upper_TWK',
                'lowerLip',
                'upperLip',
                'beard',
                'midBrow',
                'brow',
                'Brow',
                'aim_eye',
                'cornerLip',
                'chin',
                'faceMaster',
                'jawMain',
                'jaw',
                'nose',
                'tongue',
                'upperTeeth',
                'lowerTeeth',
                'teethBottom',
                'teethTop',
                'inner',
                'outer',
                'lower_TWK',
            ),
            'sword': (
                'sword'
            )
        }

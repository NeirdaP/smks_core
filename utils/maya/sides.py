from smks_core.logging import LOGGER

SIDE_INDEX = 0


class MayaSides:
    CENTER = 'Center'
    LEFT = 'Left'
    RIGHT = 'Right'
    NONE = 'None'


class SupaSides:
    CENTER = str(MayaSides.CENTER).lower()
    LEFT = str(MayaSides.LEFT).lower()
    RIGHT = str(MayaSides.RIGHT).lower()
    NONE = str(MayaSides.NONE).lower()
    EXPLICIT_CENTER = 'explicit_center'
    SPECIAL_CENTER = 'special_center'

    MIRROR_SIDES = LEFT, RIGHT
    EXTENDED_SIDES = list(MIRROR_SIDES) + [CENTER, ]

    @classmethod
    def get_mirror_side_name(cls, side):
        """
        Get the opposite side from given side name.
        :param side: side name
        :type side: str
        :return: opposite side name
        :rtype: str
        """
        try:
            assert isinstance(side, str), ('Expected a side name of type str, '
                                           f'got: {side} of type {type(side)}.')
            index = cls.MIRROR_SIDES.index(side)
            mirror_index = 1 - index
            return cls.MIRROR_SIDES[mirror_index]
        except ValueError as e:
            LOGGER.error(str(e))
            LOGGER.warning(f'{side} is not sided and will be returned  '
                           f'has a mirror side')
            return None


SIDES = 'lrc'


def get_mirror_side_name(side):
    """
    Get the opposite side from given side name.
    :param side: side name
    :type side: str
    :return: opposite side name
    :rtype: str
    """
    return SupaSides.get_mirror_side_name(side)

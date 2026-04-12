from smks_core.src.smks_utils.linguistics import SideName


MIRROR_SIDES = SideName.LEFT, SideName.RIGHT
EXTENDED_SIDES = list(MIRROR_SIDES) + [SideName.CENTER, ]


GRP_SUFFIX = "_grp"
MIRROR_SIDES_MAP: dict[SideName, SideName] = {MIRROR_SIDES[0]: MIRROR_SIDES[1],
                                              MIRROR_SIDES[1]: MIRROR_SIDES[0]}

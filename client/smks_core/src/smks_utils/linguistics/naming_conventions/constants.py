from smks_core.src.smks_utils.linguistics import SideName


MIRROR_SIDES = SideName.LEFT, SideName.RIGHT
EXTENDED_SIDES = list(MIRROR_SIDES) + [SideName.CENTER, ]


GRP_SUFFIX = "_grp"
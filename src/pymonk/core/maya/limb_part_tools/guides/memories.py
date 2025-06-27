from typing import List, Optional

from pymel.core.nodetypes import Transform

from smks_core.src.logging.singletons import LOGGER


def get_guide_memory(guides_memory: List[Transform],
                     i: int) -> Optional[Transform]:
    try:
        return guides_memory[i]
    except IndexError as e:
        LOGGER.debug(str(e))
        return None

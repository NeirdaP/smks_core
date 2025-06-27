from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
import pymel.core as pm
from smks_core.src.maya.naming_conventions.constants import DEFAULT_NAMING_CONVENTION
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dg.enums import MayaDgType


def draw_bounding_box(bounding_box, name='bounding_box#', degree=1,
                      naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Create a visible curve bounding box from item's ExactWorldBoundingBox
    """
    LOGGER.info('Drawing faces:')
    minX, minY, minZ, maxX, maxY, maxZ = bounding_box

    points = [
        (minX, minY, minZ),  # Bottom front-left corner
        (maxX, minY, minZ),  # Bottom front-right corner
        (maxX, minY, maxZ),  # Bottom back-right corner
        (minX, minY, maxZ),  # Bottom back-left corner

        (minX, minY, minZ),  # Bottom front-left corner (again)

        (minX, maxY, minZ),  # Top front-left corner

        (maxX, maxY, minZ),  # Top front-right corner
        (maxX, minY, minZ),  # Bottom front-right corner (again)
        (maxX, maxY, minZ),  # Top front-right corner (again)

        (maxX, maxY, maxZ),  # Top back-right corner
        (maxX, minY, maxZ),  # Bottom back-right corner (again)
        (maxX, maxY, maxZ),  # Top back-right corner (again)

        (minX, maxY, maxZ),  # Top back-left corner
        (minX, minY, maxZ),  # Bottom back-left corner (again)
        (minX, maxY, maxZ),  # Top back-left corner (again)
        (minX, maxY, minZ),  # Top front-left corner
    ]

    for i in range(6):
        LOGGER.info(f'{SPACE}- {i}')

    full_name = naming_convention.get_name(name, MayaShapeType.NURBS_CURVE,
                                           side=None, extra_part='')
    bbox_crv = pm.curve(d=degree, p=points,
                        k=[i for i in range(len(points) + degree - 1)],
                        n=full_name)
    LOGGER.info(f'bbox_crv: {bbox_crv}')

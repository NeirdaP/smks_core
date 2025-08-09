from enum import Enum

PROJECT_NAME = 'METI'

class MetiDataKey:
    # PRIORITY = 'priority'
    TAGS = 'tags'
    ORDER = 'order'
    NB_OCCURENCES = 'nb_occurences'


class Priority(Enum):
    """Enum for JOBS Kitsu dict data keys"""
    CAMARADE = 'Camarade'
    METIER = 'Metier'
    SECONDARY = 'Secondary'

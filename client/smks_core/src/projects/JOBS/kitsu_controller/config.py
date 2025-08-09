from enum import Enum

PROJECT_NAME = 'JOBS'

class JobsDataKey:
    PRIORITY = 'priority'
    TAGS = 'tags'
    ORDER = 'order'
    NB_OCCURENCES = 'nb_occurences'


class Tags(Enum):
    BOY = 'Garçon'
    GIRL = 'Fille'
    MAN = 'Homme'
    WOMAN = 'Femme'


class Priority(Enum):
    """Enum for JOBS Kitsu dict data keys"""
    CAMARADE = 'Camarade'
    METIER = 'Metier'
    SECONDARY = 'Secondary'

from .base_asset_structure import BaseAssetStructure


class Biped(BaseAssetStructure):
    dict = {'root': {'children': [{'cog': {'children': [{'pelvis': {'children': [{'leg': {'children': [{'foot': {'children': [{'toes': {'children': [{'sole': {'children': []}}]}}]}}]}}]}},
                                             {'spine': {'children': [{'clavicle': {'children': [{'arm': {'children': [{'hand': {'children': [{'thumbfinger': {'children': []}},
                                                                                                                                             {'indexmetacarpal': {'children': [{'indexfinger': {'children': []}}]}},
                                                                                                                                             {'middlemetacarpal': {'children': [{'middlefinger': {'children': []}}]}},
                                                                                                                                             {'ringmetacarpal': {'children': [{'ringfinger': {'children': []}}]}},
                                                                                                                                             {'littlemetacarpal': {'children': [{'littlefinger': {'children': []}}]}}]}}]}}]}},
                                                                     {'neck': {'children': [{'head': {'children': [{'eye': {'children': []}}]}}]}}]}}]}}]}}

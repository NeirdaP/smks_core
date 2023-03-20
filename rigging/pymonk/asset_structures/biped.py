from .base_asset_structure import BaseAssetStructure


class Biped(BaseAssetStructure):
    dict = {'root': {'children': [{'cog': {'children': [{'spine': {'children': [{'clavicle': {'children': [{'arm': {'children': [{'hand': {'children': [{'indexfinger': {'children': []},
                                                                                                                                              'littlefinger': {'children': []},
                                                                                                                                              'middlefinger': {'children': []},
                                                                                                                                              'ringfinger': {'children': []},
                                                                                                                                              'thumbfinger': {'children': []}}]}}]}}]}},
                                                                     {'neck': {'children': [{'head': {'children': [{'eye': {'children': []}}]}}]}}]}},
                                             {'leg': {'children': [{'foot': {'children': [{'toes': {'children': [{'sole': {'children': []}}]}}]}}]}}]}}]}}

    # dict = {
    #     'root':
    #         [
    #             {
    #                 'cog':
    #                     [
    #                         {
    #                             'spine':
    #                                 [
    #                                     {
    #                                         'clavicle':
    #                                             [
    #                                                 {
    #                                                     'arm':
    #                                                         [
    #                                                             {
    #                                                                 'hand': [
    #                                                                     {
    #                                                                         'thumbfinger': [],
    #                                                                         'indexfinger': [],
    #                                                                         'middlefinger': [],
    #                                                                         'ringfinger': [],
    #                                                                         'littlefinger': []
    #                                                                     }
    #                                                                 ]
    #                                                             }
    #                                                         ]
    #                                                 },
    #                                             ]
    #                                     },
    #                                     {
    #                                         'neck':
    #                                             [
    #                                                 {
    #                                                     'head': [
    #                                                         {
    #                                                             'eye': [],
    #                                                         }
    #                                                     ],
    #                                                 }
    #                                             ]
    #                                     },
    #                                 ]
    #                         },
    #                         {
    #                             'leg':
    #                                 [
    #                                     {
    #                                         'foot': [
    #                                             {
    #                                                 'toes': [
    #                                                     {
    #                                                         'sole': []
    #                                                     }
    #                                                 ]
    #                                             }
    #
    #                                         ]
    #                                     }
    #                                 ]
    #                         },
    #                     ]
    #             },
    #         ]
    # }

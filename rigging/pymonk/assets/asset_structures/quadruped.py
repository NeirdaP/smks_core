from .base_asset_structure import BaseAssetStructure


class Quadruped(BaseAssetStructure):
    dict = {'root': {'children': [{'cog': {'children': [{'spine': {'children': [
        {'clavicle': {'children': [{'arm': {'children': [
            {'hand': {'children': [{'indexfinger': {'children': []},
                                    'littlefinger': {'children': []},
                                    'middlefinger': {'children': []},
                                    'ringfinger': {'children': []},
                                    'thumbfinger': {'children': []}}]}}]}}]}},
        {'neck': {'children': [
            {'head': {'children': [{'eye': {'children': []}}]}}]}}]}},
                                                        {'tail': {'children': []}},
                                                        {'leg': {'children': [{
                                                                                  'foot': {
                                                                                      'children': [
                                                                                          {
                                                                                              'toes': {
                                                                                                  'children': [
                                                                                                      {
                                                                                                          'sole': {
                                                                                                              'children': []}}]}}]}}]}}]}}]}}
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
    #                                                                 'hand': []
    #                                                             }
    #                                                         ]
    #                                                 },
    #                                             ]
    #                                     },
    #                                     {
    #                                         'neck':
    #                                             [
    #                                                 {
    #                                                     'head': []
    #                                                 }
    #                                             ]
    #                                     },
    #                                 ]
    #                         },
    #                         {
    #                             'leg':
    #                                 [
    #                                     {
    #                                         'foot': []
    #                                     }
    #                                 ]
    #                         },
    #                         {
    #                             'tail': []
    #                         }
    #                     ]
    #             },
    #         ]
    # }

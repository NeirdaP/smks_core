from .base_asset_structure import BaseAssetStructure


class Biped(BaseAssetStructure):
    dict = {'root': {'children': [{'cog': {'children': [{'spine': {'children': [{'clavicle': {'children': [{'arm': {'children': [{'hand': {'children': [{'thumbfinger': {'children': []}},
                                                                                                                                             {'middlemetacarpal': {'children': [{'middlefinger': {'children': []}}]}},
                                                                                                                                             {'ringmetacarpal': {'children': [{'ringfinger': {'children': []}}]}},
                                                                                                                                             {'littlemetacarpal': {'children': [{'littlefinger': {'children': []}}]}},
                                                                                                                                             {'indexmetacarpal': {'children': [{'indexfinger': {'children': []}}]}}]}}]}}]}},
                                                                     {'neck': {'children': [{'head': {'children': [{'eye': {'children': []}}]}}]}}]}},
                                             {'leg': {'children': [{'foot': {'children': [{'toes': {'children': [{'sole': {'children': []}}]}}]}}]}}]}}]}}
    # dict = {
    #     "root": {
    #         "add_fk": True,
    #         "add_ik": False,
    #         "aim_vector": [
    #             0,
    #             1,
    #             0
    #         ],
    #         "auto_follow": True,
    #         "children": [
    #             {
    #                 "cog": {
    #                     "add_fk": True,
    #                     "add_ik": False,
    #                     "aim_vector": [
    #                         0,
    #                         1,
    #                         0
    #                     ],
    #                     "auto_follow": True,
    #                     "children": [
    #                         {
    #                             "spine": {
    #                                 "add_fk": True,
    #                                 "add_ik": False,
    #                                 "aim_vector": [
    #                                     0,
    #                                     1,
    #                                     0
    #                                 ],
    #                                 "auto_follow": True,
    #                                 "children": [
    #                                     {
    #                                         "clavicle": {
    #                                             "add_fk": True,
    #                                             "add_ik": False,
    #                                             "aim_vector": [
    #                                                 0,
    #                                                 1,
    #                                                 0
    #                                             ],
    #                                             "auto_follow": True,
    #                                             "children": [
    #                                                 {
    #                                                     "arm": {
    #                                                         "add_fk": True,
    #                                                         "add_ik": True,
    #                                                         "aim_vector": [
    #                                                             0,
    #                                                             1,
    #                                                             0
    #                                                         ],
    #                                                         "auto_follow": True,
    #                                                         "children": [
    #                                                             {
    #                                                                 "hand": {
    #                                                                     "add_fk": True,
    #                                                                     "add_ik": True,
    #                                                                     "aim_vector": [
    #                                                                         0,
    #                                                                         1,
    #                                                                         0
    #                                                                     ],
    #                                                                     "auto_follow": True,
    #                                                                     "children": [
    #                                                                         {
    #                                                                             "thumbfinger": {
    #                                                                                 "add_fk": True,
    #                                                                                 "add_ik": False,
    #                                                                                 "aim_vector": [
    #                                                                                     0,
    #                                                                                     1,
    #                                                                                     0
    #                                                                                 ],
    #                                                                                 "auto_follow": True,
    #                                                                                 "children": [],
    #                                                                                 "direction": [
    #                                                                                     1.0,
    #                                                                                     0.0,
    #                                                                                     0.0
    #                                                                                 ],
    #                                                                                 "graph_offset": [
    #                                                                                     -18.74999999999997,
    #                                                                                     73.74999999999997
    #                                                                                 ],
    #                                                                                 "graph_position": [
    #                                                                                     191.25000000000003,
    #                                                                                     -226.25000000000003
    #                                                                                 ],
    #                                                                                 "increment": 0,
    #                                                                                 "length": 10.0,
    #                                                                                 "orient_switch": False,
    #                                                                                 "ribbon": False,
    #                                                                                 "segments": 2,
    #                                                                                 "side": "left",
    #                                                                                 "up_direction": [
    #                                                                                     0.0,
    #                                                                                     -1.0,
    #                                                                                     0.0
    #                                                                                 ],
    #                                                                                 "up_vector": [
    #                                                                                     0,
    #                                                                                     0,
    #                                                                                     -1
    #                                                                                 ]
    #                                                                             }
    #                                                                         },
    #                                                                         {
    #                                                                             "middlemetacarpal": {
    #                                                                                 "add_fk": True,
    #                                                                                 "add_ik": False,
    #                                                                                 "aim_vector": [
    #                                                                                     0,
    #                                                                                     1,
    #                                                                                     0
    #                                                                                 ],
    #                                                                                 "auto_follow": True,
    #                                                                                 "children": [
    #                                                                                     {
    #                                                                                         "middlefinger": {
    #                                                                                             "add_fk": True,
    #                                                                                             "add_ik": False,
    #                                                                                             "aim_vector": [
    #                                                                                                 0,
    #                                                                                                 1,
    #                                                                                                 0
    #                                                                                             ],
    #                                                                                             "auto_follow": True,
    #                                                                                             "children": [],
    #                                                                                             "direction": [
    #                                                                                                 1.0,
    #                                                                                                 0.0,
    #                                                                                                 0.0
    #                                                                                             ],
    #                                                                                             "graph_offset": [
    #                                                                                                 47.5,
    #                                                                                                 41.25
    #                                                                                             ],
    #                                                                                             "graph_position": [
    #                                                                                                 328.75000000000006,
    #                                                                                                 -221.25
    #                                                                                             ],
    #                                                                                             "increment": 0,
    #                                                                                             "length": 10.0,
    #                                                                                             "orient_switch": False,
    #                                                                                             "ribbon": False,
    #                                                                                             "segments": 3,
    #                                                                                             "side": "left",
    #                                                                                             "up_direction": [
    #                                                                                                 0.0,
    #                                                                                                 1.0,
    #                                                                                                 0.0
    #                                                                                             ],
    #                                                                                             "up_vector": [
    #                                                                                                 0,
    #                                                                                                 0,
    #                                                                                                 -1
    #                                                                                             ]
    #                                                                                         }
    #                                                                                     }
    #                                                                                 ],
    #                                                                                 "direction": [
    #                                                                                     0.0,
    #                                                                                     1.0,
    #                                                                                     0.0
    #                                                                                 ],
    #                                                                                 "graph_offset": [
    #                                                                                     71.25000000000006,
    #                                                                                     37.5
    #                                                                                 ],
    #                                                                                 "graph_position": [
    #                                                                                     281.25000000000006,
    #                                                                                     -262.5
    #                                                                                 ],
    #                                                                                 "increment": 0,
    #                                                                                 "length": 20.0,
    #                                                                                 "orient_switch": False,
    #                                                                                 "ribbon": False,
    #                                                                                 "segments": 1,
    #                                                                                 "side": "left",
    #                                                                                 "up_direction": [
    #                                                                                     0.0,
    #                                                                                     0.0,
    #                                                                                     -1.0
    #                                                                                 ],
    #                                                                                 "up_vector": [
    #                                                                                     0,
    #                                                                                     0,
    #                                                                                     -1
    #                                                                                 ]
    #                                                                             }
    #                                                                         },
    #                                                                         {
    #                                                                             "ringmetacarpal": {
    #                                                                                 "add_fk": True,
    #                                                                                 "add_ik": False,
    #                                                                                 "aim_vector": [
    #                                                                                     0,
    #                                                                                     1,
    #                                                                                     0
    #                                                                                 ],
    #                                                                                 "auto_follow": True,
    #                                                                                 "children": [
    #                                                                                     {
    #                                                                                         "ringfinger": {
    #                                                                                             "add_fk": True,
    #                                                                                             "add_ik": False,
    #                                                                                             "aim_vector": [
    #                                                                                                 0,
    #                                                                                                 1,
    #                                                                                                 0
    #                                                                                             ],
    #                                                                                             "auto_follow": True,
    #                                                                                             "children": [],
    #                                                                                             "direction": [
    #                                                                                                 1.0,
    #                                                                                                 0.0,
    #                                                                                                 0.0
    #                                                                                             ],
    #                                                                                             "graph_offset": [
    #                                                                                                 99.99999999999989,
    #                                                                                                 -1.2499999999999432
    #                                                                                             ],
    #                                                                                             "graph_position": [
    #                                                                                                 391.24999999999994,
    #                                                                                                 -303.75
    #                                                                                             ],
    #                                                                                             "increment": 0,
    #                                                                                             "length": 10.0,
    #                                                                                             "orient_switch": False,
    #                                                                                             "ribbon": False,
    #                                                                                             "segments": 3,
    #                                                                                             "side": "left",
    #                                                                                             "up_direction": [
    #                                                                                                 0.0,
    #                                                                                                 1.0,
    #                                                                                                 0.0
    #                                                                                             ],
    #                                                                                             "up_vector": [
    #                                                                                                 0,
    #                                                                                                 0,
    #                                                                                                 -1
    #                                                                                             ]
    #                                                                                         }
    #                                                                                     }
    #                                                                                 ],
    #                                                                                 "direction": [
    #                                                                                     0.0,
    #                                                                                     1.0,
    #                                                                                     0.0
    #                                                                                 ],
    #                                                                                 "graph_offset": [
    #                                                                                     81.25000000000006,
    #                                                                                     -2.500000000000057
    #                                                                                 ],
    #                                                                                 "graph_position": [
    #                                                                                     291.25000000000006,
    #                                                                                     -302.50000000000006
    #                                                                                 ],
    #                                                                                 "increment": 0,
    #                                                                                 "length": 20.0,
    #                                                                                 "orient_switch": False,
    #                                                                                 "ribbon": False,
    #                                                                                 "segments": 1,
    #                                                                                 "side": "left",
    #                                                                                 "up_direction": [
    #                                                                                     0.0,
    #                                                                                     0.0,
    #                                                                                     -1.0
    #                                                                                 ],
    #                                                                                 "up_vector": [
    #                                                                                     0,
    #                                                                                     0,
    #                                                                                     -1
    #                                                                                 ]
    #                                                                             }
    #                                                                         },
    #                                                                         {
    #                                                                             "littlemetacarpal": {
    #                                                                                 "add_fk": True,
    #                                                                                 "add_ik": False,
    #                                                                                 "aim_vector": [
    #                                                                                     0,
    #                                                                                     1,
    #                                                                                     0
    #                                                                                 ],
    #                                                                                 "auto_follow": True,
    #                                                                                 "children": [
    #                                                                                     {
    #                                                                                         "littlefinger": {
    #                                                                                             "add_fk": True,
    #                                                                                             "add_ik": False,
    #                                                                                             "aim_vector": [
    #                                                                                                 0,
    #                                                                                                 1,
    #                                                                                                 0
    #                                                                                             ],
    #                                                                                             "auto_follow": True,
    #                                                                                             "children": [],
    #                                                                                             "direction": [
    #                                                                                                 1.0,
    #                                                                                                 0.0,
    #                                                                                                 0.0
    #                                                                                             ],
    #                                                                                             "graph_offset": [
    #                                                                                                 71.25,
    #                                                                                                 -60.0
    #                                                                                             ],
    #                                                                                             "graph_position": [
    #                                                                                                 356.25000000000006,
    #                                                                                                 -401.25000000000006
    #                                                                                             ],
    #                                                                                             "increment": 0,
    #                                                                                             "length": 10.0,
    #                                                                                             "orient_switch": False,
    #                                                                                             "ribbon": False,
    #                                                                                             "segments": 3,
    #                                                                                             "side": "left",
    #                                                                                             "up_direction": [
    #                                                                                                 0.0,
    #                                                                                                 1.0,
    #                                                                                                 0.0
    #                                                                                             ],
    #                                                                                             "up_vector": [
    #                                                                                                 0,
    #                                                                                                 0,
    #                                                                                                 -1
    #                                                                                             ]
    #                                                                                         }
    #                                                                                     }
    #                                                                                 ],
    #                                                                                 "direction": [
    #                                                                                     0.0,
    #                                                                                     1.0,
    #                                                                                     0.0
    #                                                                                 ],
    #                                                                                 "graph_offset": [
    #                                                                                     75.00000000000006,
    #                                                                                     -41.25000000000006
    #                                                                                 ],
    #                                                                                 "graph_position": [
    #                                                                                     285.00000000000006,
    #                                                                                     -341.25000000000006
    #                                                                                 ],
    #                                                                                 "increment": 0,
    #                                                                                 "length": 20.0,
    #                                                                                 "orient_switch": False,
    #                                                                                 "ribbon": False,
    #                                                                                 "segments": 1,
    #                                                                                 "side": "left",
    #                                                                                 "up_direction": [
    #                                                                                     0.0,
    #                                                                                     0.0,
    #                                                                                     -1.0
    #                                                                                 ],
    #                                                                                 "up_vector": [
    #                                                                                     0,
    #                                                                                     0,
    #                                                                                     -1
    #                                                                                 ]
    #                                                                             }
    #                                                                         },
    #                                                                         {
    #                                                                             "indexmetacarpal": {
    #                                                                                 "add_fk": True,
    #                                                                                 "add_ik": False,
    #                                                                                 "aim_vector": [
    #                                                                                     0,
    #                                                                                     1,
    #                                                                                     0
    #                                                                                 ],
    #                                                                                 "auto_follow": True,
    #                                                                                 "children": [
    #                                                                                     {
    #                                                                                         "indexfinger": {
    #                                                                                             "add_fk": True,
    #                                                                                             "add_ik": False,
    #                                                                                             "aim_vector": [
    #                                                                                                 0,
    #                                                                                                 1,
    #                                                                                                 0
    #                                                                                             ],
    #                                                                                             "auto_follow": True,
    #                                                                                             "children": [],
    #                                                                                             "direction": [
    #                                                                                                 1.0,
    #                                                                                                 0.0,
    #                                                                                                 0.0
    #                                                                                             ],
    #                                                                                             "graph_offset": [
    #                                                                                                 5.000000000000057,
    #                                                                                                 47.50000000000003
    #                                                                                             ],
    #                                                                                             "graph_position": [
    #                                                                                                 262.50000000000006,
    #                                                                                                 -176.25
    #                                                                                             ],
    #                                                                                             "increment": 0,
    #                                                                                             "length": 10.0,
    #                                                                                             "orient_switch": False,
    #                                                                                             "ribbon": False,
    #                                                                                             "segments": 3,
    #                                                                                             "side": "left",
    #                                                                                             "up_direction": [
    #                                                                                                 0.0,
    #                                                                                                 1.0,
    #                                                                                                 0.0
    #                                                                                             ],
    #                                                                                             "up_vector": [
    #                                                                                                 0,
    #                                                                                                 0,
    #                                                                                                 -1
    #                                                                                             ]
    #                                                                                         }
    #                                                                                     }
    #                                                                                 ],
    #                                                                                 "direction": [
    #                                                                                     0.0,
    #                                                                                     1.0,
    #                                                                                     0.0
    #                                                                                 ],
    #                                                                                 "graph_offset": [
    #                                                                                     47.5,
    #                                                                                     76.24999999999997
    #                                                                                 ],
    #                                                                                 "graph_position": [
    #                                                                                     257.5,
    #                                                                                     -223.75000000000003
    #                                                                                 ],
    #                                                                                 "increment": 0,
    #                                                                                 "length": 20.0,
    #                                                                                 "orient_switch": False,
    #                                                                                 "ribbon": False,
    #                                                                                 "segments": 1,
    #                                                                                 "side": "left",
    #                                                                                 "up_direction": [
    #                                                                                     0.0,
    #                                                                                     0.0,
    #                                                                                     -1.0
    #                                                                                 ],
    #                                                                                 "up_vector": [
    #                                                                                     0,
    #                                                                                     0,
    #                                                                                     -1
    #                                                                                 ]
    #                                                                             }
    #                                                                         }
    #                                                                     ],
    #                                                                     "direction": [
    #                                                                         1.0,
    #                                                                         0.0,
    #                                                                         0.0
    #                                                                     ],
    #                                                                     "graph_offset": [
    #                                                                         70.0,
    #                                                                         0.0
    #                                                                     ],
    #                                                                     "graph_position": [
    #                                                                         210.0,
    #                                                                         -300.0
    #                                                                     ],
    #                                                                     "increment": 0,
    #                                                                     "length": 5.0,
    #                                                                     "orient_switch": False,
    #                                                                     "ribbon": False,
    #                                                                     "segments": 1,
    #                                                                     "side": "left",
    #                                                                     "up_direction": [
    #                                                                         0.0,
    #                                                                         0.0,
    #                                                                         -1.0
    #                                                                     ],
    #                                                                     "up_vector": [
    #                                                                         0,
    #                                                                         0,
    #                                                                         -1
    #                                                                     ]
    #                                                                 }
    #                                                             }
    #                                                         ],
    #                                                         "direction": [
    #                                                             1.0,
    #                                                             0.0,
    #                                                             0.0
    #                                                         ],
    #                                                         "graph_offset": [
    #                                                             70.0,
    #                                                             0.0
    #                                                         ],
    #                                                         "graph_position": [
    #                                                             140.0,
    #                                                             -300.0
    #                                                         ],
    #                                                         "increment": 0,
    #                                                         "length": 30.0,
    #                                                         "orient_switch": False,
    #                                                         "ribbon": False,
    #                                                         "segments": 2,
    #                                                         "side": "left",
    #                                                         "up_direction": [
    #                                                             0.0,
    #                                                             0.0,
    #                                                             -1.0
    #                                                         ],
    #                                                         "up_vector": [
    #                                                             0,
    #                                                             0,
    #                                                             -1
    #                                                         ]
    #                                                     }
    #                                                 }
    #                                             ],
    #                                             "direction": [
    #                                                 1.0,
    #                                                 0.0,
    #                                                 0.0
    #                                             ],
    #                                             "graph_offset": [
    #                                                 70.0,
    #                                                 0.0
    #                                             ],
    #                                             "graph_position": [
    #                                                 70.0,
    #                                                 -300.0
    #                                             ],
    #                                             "increment": 0,
    #                                             "length": 10.0,
    #                                             "orient_switch": False,
    #                                             "ribbon": False,
    #                                             "segments": 1,
    #                                             "side": "left",
    #                                             "up_direction": [
    #                                                 0.0,
    #                                                 0.0,
    #                                                 -1.0
    #                                             ],
    #                                             "up_vector": [
    #                                                 0,
    #                                                 0,
    #                                                 -1
    #                                             ]
    #                                         }
    #                                     },
    #                                     {
    #                                         "neck": {
    #                                             "add_fk": True,
    #                                             "add_ik": False,
    #                                             "aim_vector": [
    #                                                 0,
    #                                                 1,
    #                                                 0
    #                                             ],
    #                                             "auto_follow": True,
    #                                             "children": [
    #                                                 {
    #                                                     "head": {
    #                                                         "add_fk": True,
    #                                                         "add_ik": False,
    #                                                         "aim_vector": [
    #                                                             0,
    #                                                             1,
    #                                                             0
    #                                                         ],
    #                                                         "auto_follow": False,
    #                                                         "children": [
    #                                                             {
    #                                                                 "eye": {
    #                                                                     "add_fk": True,
    #                                                                     "add_ik": False,
    #                                                                     "aim_vector": [
    #                                                                         0,
    #                                                                         1,
    #                                                                         0
    #                                                                     ],
    #                                                                     "auto_follow": True,
    #                                                                     "children": [],
    #                                                                     "direction": [
    #                                                                         0.0,
    #                                                                         0.0,
    #                                                                         1.0
    #                                                                     ],
    #                                                                     "graph_offset": [
    #                                                                         60.0,
    #                                                                         -60.0
    #                                                                     ],
    #                                                                     "graph_position": [
    #                                                                         60.0,
    #                                                                         -440.0
    #                                                                     ],
    #                                                                     "increment": 0,
    #                                                                     "length": 10.0,
    #                                                                     "orient_switch": False,
    #                                                                     "ribbon": False,
    #                                                                     "segments": 1,
    #                                                                     "side": "left",
    #                                                                     "up_direction": [
    #                                                                         0.0,
    #                                                                         1.0,
    #                                                                         0.0
    #                                                                     ],
    #                                                                     "up_vector": [
    #                                                                         0,
    #                                                                         0,
    #                                                                         -1
    #                                                                     ]
    #                                                                 }
    #                                                             }
    #                                                         ],
    #                                                         "direction": [
    #                                                             0.0,
    #                                                             1.0,
    #                                                             0.0
    #                                                         ],
    #                                                         "graph_offset": [
    #                                                             0.0,
    #                                                             -40.0
    #                                                         ],
    #                                                         "graph_position": [
    #                                                             0.0,
    #                                                             -380.0
    #                                                         ],
    #                                                         "increment": 0,
    #                                                         "length": 10.0,
    #                                                         "orient_switch": True,
    #                                                         "ribbon": False,
    #                                                         "segments": 1,
    #                                                         "side": "center",
    #                                                         "up_direction": [
    #                                                             0.0,
    #                                                             0.0,
    #                                                             -1.0
    #                                                         ],
    #                                                         "up_vector": [
    #                                                             0,
    #                                                             0,
    #                                                             -1
    #                                                         ]
    #                                                     }
    #                                                 }
    #                                             ],
    #                                             "direction": [
    #                                                 0.0,
    #                                                 1.0,
    #                                                 0.0
    #                                             ],
    #                                             "graph_offset": [
    #                                                 0.0,
    #                                                 -40.0
    #                                             ],
    #                                             "graph_position": [
    #                                                 0.0,
    #                                                 -340.0
    #                                             ],
    #                                             "increment": 0,
    #                                             "length": 5.0,
    #                                             "orient_switch": False,
    #                                             "ribbon": False,
    #                                             "segments": 1,
    #                                             "side": "center",
    #                                             "up_direction": [
    #                                                 0.0,
    #                                                 0.0,
    #                                                 -1.0
    #                                             ],
    #                                             "up_vector": [
    #                                                 0,
    #                                                 0,
    #                                                 -1
    #                                             ]
    #                                         }
    #                                     }
    #                                 ],
    #                                 "direction": [
    #                                     0.0,
    #                                     1.0,
    #                                     0.0
    #                                 ],
    #                                 "graph_offset": [
    #                                     0.0,
    #                                     -100.0
    #                                 ],
    #                                 "graph_position": [
    #                                     0.0,
    #                                     -300.0
    #                                 ],
    #                                 "increment": 0,
    #                                 "length": 20.0,
    #                                 "orient_switch": False,
    #                                 "ribbon": True,
    #                                 "segments": 2,
    #                                 "side": "center",
    #                                 "up_direction": [
    #                                     0.0,
    #                                     0.0,
    #                                     -1.0
    #                                 ],
    #                                 "up_vector": [
    #                                     0,
    #                                     0,
    #                                     -1
    #                                 ]
    #                             }
    #                         },
    #                         {
    #                             "leg": {
    #                                 "add_fk": True,
    #                                 "add_ik": True,
    #                                 "aim_vector": [
    #                                     0,
    #                                     1,
    #                                     0
    #                                 ],
    #                                 "auto_follow": True,
    #                                 "children": [
    #                                     {
    #                                         "foot": {
    #                                             "add_fk": True,
    #                                             "add_ik": True,
    #                                             "aim_vector": [
    #                                                 0,
    #                                                 1,
    #                                                 0
    #                                             ],
    #                                             "auto_follow": True,
    #                                             "children": [
    #                                                 {
    #                                                     "toes": {
    #                                                         "add_fk": True,
    #                                                         "add_ik": True,
    #                                                         "aim_vector": [
    #                                                             0,
    #                                                             1,
    #                                                             0
    #                                                         ],
    #                                                         "auto_follow": True,
    #                                                         "children": [
    #                                                             {
    #                                                                 "sole": {
    #                                                                     "add_fk": True,
    #                                                                     "add_ik": True,
    #                                                                     "aim_vector": [
    #                                                                         0,
    #                                                                         1,
    #                                                                         0
    #                                                                     ],
    #                                                                     "auto_follow": True,
    #                                                                     "children": [],
    #                                                                     "direction": [
    #                                                                         0.0,
    #                                                                         0.0,
    #                                                                         -1.0
    #                                                                     ],
    #                                                                     "graph_offset": [
    #                                                                         0.0,
    #                                                                         40.0
    #                                                                     ],
    #                                                                     "graph_position": [
    #                                                                         80.0,
    #                                                                         -10.0
    #                                                                     ],
    #                                                                     "increment": 0,
    #                                                                     "length": 7.14,
    #                                                                     "orient_switch": False,
    #                                                                     "ribbon": False,
    #                                                                     "segments": 3,
    #                                                                     "side": "left",
    #                                                                     "up_direction": [
    #                                                                         1.0,
    #                                                                         0.0,
    #                                                                         0.0
    #                                                                     ],
    #                                                                     "up_vector": [
    #                                                                         0,
    #                                                                         0,
    #                                                                         -1
    #                                                                     ]
    #                                                                 }
    #                                                             }
    #                                                         ],
    #                                                         "direction": [
    #                                                             0.0,
    #                                                             -0.5,
    #                                                             1.0
    #                                                         ],
    #                                                         "graph_offset": [
    #                                                             0.0,
    #                                                             40.0
    #                                                         ],
    #                                                         "graph_position": [
    #                                                             80.0,
    #                                                             -50.0
    #                                                         ],
    #                                                         "increment": 0,
    #                                                         "length": 3.0,
    #                                                         "orient_switch": False,
    #                                                         "ribbon": False,
    #                                                         "segments": 1,
    #                                                         "side": "left",
    #                                                         "up_direction": [
    #                                                             0.0,
    #                                                             1.0,
    #                                                             0.0
    #                                                         ],
    #                                                         "up_vector": [
    #                                                             0,
    #                                                             0,
    #                                                             -1
    #                                                         ]
    #                                                     }
    #                                                 }
    #                                             ],
    #                                             "direction": [
    #                                                 0.0,
    #                                                 -0.5,
    #                                                 1.0
    #                                             ],
    #                                             "graph_offset": [
    #                                                 0.0,
    #                                                 70.0
    #                                             ],
    #                                             "graph_position": [
    #                                                 80.0,
    #                                                 -90.0
    #                                             ],
    #                                             "increment": 0,
    #                                             "length": 4.0,
    #                                             "orient_switch": False,
    #                                             "ribbon": False,
    #                                             "segments": 1,
    #                                             "side": "left",
    #                                             "up_direction": [
    #                                                 0.0,
    #                                                 1.0,
    #                                                 0.0
    #                                             ],
    #                                             "up_vector": [
    #                                                 0,
    #                                                 0,
    #                                                 -1
    #                                             ]
    #                                         }
    #                                     }
    #                                 ],
    #                                 "direction": [
    #                                     0.0,
    #                                     -1.0,
    #                                     0.0
    #                                 ],
    #                                 "graph_offset": [
    #                                     80.0,
    #                                     40.0
    #                                 ],
    #                                 "graph_position": [
    #                                     80.0,
    #                                     -160.0
    #                                 ],
    #                                 "increment": 0,
    #                                 "length": 42.5,
    #                                 "orient_switch": False,
    #                                 "ribbon": False,
    #                                 "segments": 2,
    #                                 "side": "left",
    #                                 "up_direction": [
    #                                     0.0,
    #                                     0.0,
    #                                     1.0
    #                                 ],
    #                                 "up_vector": [
    #                                     0,
    #                                     0,
    #                                     -1
    #                                 ]
    #                             }
    #                         }
    #                     ],
    #                     "direction": [
    #                         0.0,
    #                         1.0,
    #                         0.0
    #                     ],
    #                     "graph_offset": [
    #                         0.0,
    #                         -200.0
    #                     ],
    #                     "graph_position": [
    #                         0.0,
    #                         -200.0
    #                     ],
    #                     "increment": 0,
    #                     "length": 1.0,
    #                     "orient_switch": False,
    #                     "ribbon": False,
    #                     "segments": 1,
    #                     "side": "center",
    #                     "up_direction": [
    #                         0.0,
    #                         0.0,
    #                         -1.0
    #                     ],
    #                     "up_vector": [
    #                         0,
    #                         0,
    #                         -1
    #                     ]
    #                 }
    #             }
    #         ],
    #         "direction": [
    #             0.0,
    #             1.0,
    #             0.0
    #         ],
    #         "graph_offset": [
    #             0.0,
    #             0.0
    #         ],
    #         "graph_position": [
    #             0.0,
    #             0.0
    #         ],
    #         "increment": 0,
    #         "length": 100.0,
    #         "orient_switch": False,
    #         "ribbon": False,
    #         "segments": 3,
    #         "side": "center",
    #         "up_direction": [
    #             0.0,
    #             0.0,
    #             -1.0
    #         ],
    #         "up_vector": [
    #             0,
    #             0,
    #             -1
    #         ]
    #     }
    # }
    # dict = {'root': {'children': [{'cog': {'children': [{'spine': {'children': [{'clavicle': {'children': [{'arm': {'children': [{'hand': {'children': [{'indexfinger': {'children': []},
    #                                                                                                                                           'littlefinger': {'children': []},
    #                                                                                                                                           'middlefinger': {'children': []},
    #                                                                                                                                           'ringfinger': {'children': []},
    #                                                                                                                                           'thumbfinger': {'children': []}}]}}]}}]}},
    #                                                                  {'neck': {'children': [{'head': {'children': [{'eye': {'children': []}}]}}]}}]}},
    #                                          {'leg': {'children': [{'foot': {'children': [{'toes': {'children': [{'sole': {'children': []}}]}}]}}]}}]}}]}}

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

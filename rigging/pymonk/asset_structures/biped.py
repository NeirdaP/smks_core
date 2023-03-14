from .base_asset_structure import BaseAssetStructure


class Biped(BaseAssetStructure):
    dict = {
        'root':
            [
                {
                    'cog':
                        [
                            {
                                'spine':
                                    [
                                        {
                                            'clavicle':
                                                [
                                                    {
                                                        'arm':
                                                            [
                                                                {
                                                                    'hand': [
                                                                        {
                                                                            'thumbfinger': [],
                                                                            'indexfinger': [],
                                                                            'middlefinger': [],
                                                                            'ringfinger': [],
                                                                            'littlefinger': []
                                                                        }
                                                                    ]
                                                                }
                                                            ]
                                                    },
                                                ]
                                        },
                                        {
                                            'neck':
                                                [
                                                    {
                                                        'head': [
                                                            {
                                                                'eye': [],
                                                            }
                                                        ],
                                                    }
                                                ]
                                        },
                                    ]
                            },
                            {
                                'leg':
                                    [
                                        {
                                            'foot': [
                                                {
                                                    'toes': [
                                                        {
                                                            'sole': []
                                                        }
                                                    ]
                                                }

                                            ]
                                        }
                                    ]
                            },
                        ]
                },
            ]
    }

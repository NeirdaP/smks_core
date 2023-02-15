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
                                                                            'fingers': []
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

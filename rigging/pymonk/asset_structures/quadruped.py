from .base_asset_structure import BaseAssetStructure


class Quadruped(BaseAssetStructure):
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
                                                                    'hand': []
                                                                }
                                                            ]
                                                    },
                                                ]
                                        },
                                        {
                                            'neck':
                                                [
                                                    {
                                                        'head': []
                                                    }
                                                ]
                                        },
                                    ]
                            },
                            {
                                'leg':
                                    [
                                        {
                                            'foot': []
                                        }
                                    ]
                            },
                            {
                                'tail': []
                            }
                        ]
                },
            ]
    }

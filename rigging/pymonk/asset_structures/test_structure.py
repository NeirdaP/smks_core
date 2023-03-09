from .base_asset_structure import BaseAssetStructure


class TestStructure(BaseAssetStructure):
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
                                                            []
                                                    },
                                                ]
                                        },
                                        {
                                            'neck':
                                                [
                                                    {
                                                        'head': [],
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
                        ]
                },
            ]
    }

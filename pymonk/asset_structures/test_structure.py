from .asset_structure import AssetStructure


class TestStructure(AssetStructure):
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

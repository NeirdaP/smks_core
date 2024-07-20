from .asset_structure import AssetStructure


class Facial(AssetStructure):
    dict = {
        "root": {
            "children": [
                {
                    "mouth": {
                        "children": [
                            {
                                "upperlip": {
                                    "children": []
                                }
                            },
                            {
                                "lowerlip": {
                                    "children": []
                                }
                            }
                        ]
                    }
                },
                {
                    "nose": {
                        "children": [
                            {
                                "nostril": {
                                    "children": []
                                }
                            }
                        ]
                    }
                },
                {
                    "eyebrow": {
                        "children": []
                    }
                },
                {
                    "uppereyelid": {
                        "children": []
                    }
                },
                {
                    "lowereyelid": {
                        "children": []
                    }
                }
            ]
        }
    }

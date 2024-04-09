from .base_asset_structure import BaseAssetStructure


class Facial(BaseAssetStructure):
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

from .base_asset_structure import BaseAssetStructure


class Biped(BaseAssetStructure):
	dict = {
		'root':
		[
			{
				'spine':
				[
					{
						'neck':
						[
							{
								'head': [],
							},
						],
					},
					{
						'arm': [],
					},
				],
			},
			{
				'leg': [],
			},
		],
	}
	# def __init__(self):
	# 	super(Biped, self).__init__()


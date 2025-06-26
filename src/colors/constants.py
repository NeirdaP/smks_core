SRGB_THRESHOLD = 0.03928      # Threshold below which sRGB is scaled linearly (used in gamma correction)
SRGB_LOW_SCALE = 12.92        # Linear scale factor for sRGB values below the threshold
SRGB_A = 0.055                # Constant used in the nonlinear gamma correction formula
SRGB_GAMMA = 2.4              # Gamma exponent used in sRGB to linear RGB conversion

LUMA_R = 0.2126               # Relative luminance weight for red (based on human eye sensitivity)
LUMA_G = 0.7152               # Relative luminance weight for green (most sensitive to human vision)
LUMA_B = 0.0722               # Relative luminance weight for blue (least perceptually impactful)

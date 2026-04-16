from __future__ import annotations

# Standard Libraries
import math
from dataclasses import dataclass
import colorsys

# try:
#     from typing import Self  # Requires Python 3.11
# except ImportError as e:
#     print(str(e))
#     Self = "Color"

# Core - Colors - constants
from .constants import (LUMA_R, LUMA_G, LUMA_B, SRGB_THRESHOLD, SRGB_LOW_SCALE,
                        SRGB_A, SRGB_GAMMA)


@dataclass
class Color:
    """0 to 255 rgb color data class"""
    r: float  # red
    g: float  # green
    b: float  # blue
    a: float = 1.0  # default opaque

    def __post_init__(self):
        # Convert from int to float if needed
        self.r = self._normalize_channel(self.r)
        self.g = self._normalize_channel(self.g)
        self.b = self._normalize_channel(self.b)
        self.a = self._normalize_channel(self.a)

    # region Properties
    @property
    def as_float(self):
        return self.r, self.g, self.b

    @property
    def r_int(self):
        return self._float_to_int(self.r)

    @property
    def g_int(self):
        return self._float_to_int(self.g)

    @property
    def b_int(self):
        return self._float_to_int(self.b)

    @property
    def as_int(self) -> tuple[int, int, int]:
        return self.r_int, self.g_int, self.b_int

    @property
    def _hls(self):
        return colorsys.rgb_to_hls(self.r, self.g, self.b)

    @property
    def h(self):
        return self._rounded_float(self._hls[0])

    @property
    def l(self):
        return self._rounded_float(self._hls[1])

    @property
    def s(self):
        """Saturation"""
        return self._rounded_float(self._hls[2])

    @property
    def h_int(self):
        return self._float_to_int(self.h)

    @property
    def l_int(self):
        return self._float_to_int(self.l)

    @property
    def s_int(self):
        return self._float_to_int(self.s)

    @property
    def css_rgb(self) -> str:
        return f'rgb({self.r_int}, {self.g_int}, {self.b_int})'

    @property
    def css_rgba(self) -> str:
        """
        Returns:
            e.g. 'rgba(255, 0, 0, 0.5)'   /* red at 50% opacity */
        """
        return f'rgba({self.r_int}, {self.g_int}, {self.b_int}, {self.a:.2f})'

    @property
    def relative_luminance(self) -> float:
        # Relative luminance formula using sRGB
        r, g, b = map(self._linearize, (self.r, self.g, self.b))
        return LUMA_R * r + LUMA_G * g + LUMA_B * b

    @property
    def contrast_text_color(self):
        """
        Returns a contrasting text color based on the original color.
        If the background is light, returns a darker variant of the color.
        If the background is dark, returns a lighter variant of the color.
        """
        amount = -0.4 if self.relative_luminance > 0.5 else 0.4
        return self._lighten_or_darken(amount)
    # endregion

    # region Class Methods
    @classmethod
    def _normalize_channel(cls, value: int | float) -> float:
        if isinstance(value, int):
            if not 0 <= value <= 255:
                raise ValueError(f"Integer color values must be in [0, 255], "
                                 f"got {value}")
            return cls._rounded_float(value / 255)
        elif isinstance(value, float):
            if not 0.0 <= value <= 1.0:
                if not math.isclose(value, 1.0) or math.isclose(value, 0.0):
                    raise ValueError(f"Float color values must be in "
                                     f"[0.0, 1.0], got {value}")
            return cls._rounded_float(value)
        else:
            raise TypeError(f"Color channel must be int or float, got "
                            f"{type(value)}")
    # endregion

    # region Static Methods
    @staticmethod
    def _float_to_int(float_value) -> int:
        """
        Returns:
            0-255 int value
        """
        return round(float_value * 255)

    @staticmethod
    def _rounded_float(float_value) -> float:
        return round(float_value, 2)

    @staticmethod
    def _linearize(x):
        """
        Converts an sRGB component to linear RGB using gamma correction.
        Required for accurate luminance and contrast calculations.
        """
        if x <= SRGB_THRESHOLD:
            return x / SRGB_LOW_SCALE
        else:
            return ((x + SRGB_A) / (1 + SRGB_A)) ** SRGB_GAMMA
    # endregion

    # region Public Methods
    def lighter(self, factor: int) -> "Color":
        """
        Simulates QColor.lighter(factor) behavior using HLS lightness.

        Args:
            factor (int): Lightening factor, e.g., 150 means 50% lighter.

        Returns:
            Color: New lighter Color instance.
        """
        if factor <= 0:
            raise ValueError("Lighter factor must be a positive integer")

        h, l, s = self._hls
        new_l = min(1.0, l * factor / 100)
        r, g, b = colorsys.hls_to_rgb(h, new_l, s)
        return Color(r, g, b, self.a)

    def darker(self, factor: int) -> "Color":
        """
        Simulates QColor.darker(factor) behavior using HLS lightness.

        Args:
            factor (int): Darkening factor, e.g., 150 means 50% darker.

        Returns:
            Color: New darker Color instance.
        """
        if factor <= 0:
            raise ValueError("Darker factor must be a positive integer")

        h, l, s = self._hls
        new_l = max(0.0, l * 100 / factor)  # QColor scales down lightness
        r, g, b = colorsys.hls_to_rgb(h, new_l, s)
        return Color(r, g, b, self.a)
    # endregion

    # region Private Methods
    def _lighten_or_darken(self, amount: float) -> "Color":
        l = self.l
        new_l = max(0, min(1, l + amount))
        r, g, b = colorsys.hls_to_rgb(self.h, new_l, self.s)
        return Color(r, g, b, self.a)
    # endregion

    # region Dunders
    def __iter__(self):
        yield from self.as_float

    def __repr__(self):
        int_vals = self.as_int
        return f'Color(r={int_vals[0]}, g={int_vals[1]}, b={int_vals[2]})'
    # endregion

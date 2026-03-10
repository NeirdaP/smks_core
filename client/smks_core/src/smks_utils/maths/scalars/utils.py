import math

Number = int | float


def is_close(a: Number, b: Number,
             rel_tol: float = 1e-9,
             abs_tol: float = 0.0) -> bool:
    """
    TODO - Replace with builtin math.isclose
    Determine whether two numbers are close in value based on relative and
    absolute tolerances.

    Args:
        a (int | float): The first number to compare.
        b (int | float): The second number to compare.
        rel_tol (float, optional): The relative tolerance factor.
        Defaults to 1e-9.
        abs_tol (float, optional): The absolute tolerance threshold.
        Defaults to 0.0.

    Returns:
        bool: True if `a` and `b` are considered close, False otherwise.

    The comparison follows:
        abs(a - b) <= max(rel_tol * max(abs(a), abs(b)), abs_tol)

    - `rel_tol` ensures comparison is proportional to the magnitude of `a` and
    `b`.
    - `abs_tol` acts as a fallback to handle cases where both numbers are near
    zero.
    """
    # return abs(a - b) <= max(rel_tol * max(abs(a), abs(b)), abs_tol)
    return math.isclose(a, b, rel_tol=rel_tol, abs_tol=abs_tol)


def float_range(start: float, end: float, num_values: int) -> list:
    """

    Args:
        start: start float value.
        end: end float value.
        num_values: amount of interpolated in-between values

    Returns:

    """
    # Ensure num_steps is at least 2 to have a start and end value
    num_values = max(num_values, 2)

    # Calculate the step size for interpolation
    step_size = (end - start) / (num_values - 1)

    # Generate interpolated floating-point values within the specified range
    return [start + i * step_size for i in range(num_values)]


def normalize(value, old_range=(0, 10), new_range=(0, 1)) -> float:
    """
    Return a normalized value from old_range to new_range
    Default ranges are:
    Old: [0-10]
    New: [0-1]
    """
    old_min, old_max = old_range
    new_min, new_max = new_range
    old_range_width = old_max - old_min
    new_range_width = new_max - new_min
    return (float(value - old_min) / old_range_width) * new_range_width


def validate_or_initialize_weight_values(
        values: list[float | int] | None) -> list[float]:
    """Make sure to return a list of floats"""
    if values:
        for value in values:
            if not isinstance(value, (float, int)):
                raise ValueError('Expected only values of type float or int, '
                                 f'got: {value} from values: {values}.')
        return [float(v) for v in values]
    return [1.0]


def clamp(value: Number,
          min_value: Number | None = None,
          max_value: Number | None = None) -> Number:
    """
    Clamp a numeric value to an optional minimum and/or maximum bound.

    If `min_value` is provided, the returned value will be no less than it.
    If `max_value` is provided, the returned value will be no greater than it.
    If either bound is None, that bound is ignored.

    Args:
        value: The value to clamp.
        min_value: Optional lower bound.
        max_value: Optional upper bound.

    Returns:
        The clamped value.
    """
    if min_value is not None:
        value = max(value, min_value)
    if max_value is not None:
        value = min(value, max_value)
    return value

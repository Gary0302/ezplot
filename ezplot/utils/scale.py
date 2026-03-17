"""
Axis and tick calculation utilities.
"""
import math
from typing import Tuple, List


def nice_number(value: float, round_: bool = False) -> float:
    exp = math.floor(math.log10(abs(value) + 1e-10))
    frac = value / 10**exp
    if round_:
        if frac < 1.5: nice = 1
        elif frac < 3: nice = 2
        elif frac < 7: nice = 5
        else: nice = 10
    else:
        if frac <= 1: nice = 1
        elif frac <= 2: nice = 2
        elif frac <= 5: nice = 5
        else: nice = 10
    return nice * 10**exp


def nice_ticks(data_min: float, data_max: float, target_ticks: int = 5) -> Tuple[float, float, float, List[float]]:
    if data_min == data_max:
        data_min -= 1
        data_max += 1
    data_range = nice_number(data_max - data_min, round_=False)
    step = nice_number(data_range / (target_ticks - 1), round_=True)
    axis_min = math.floor(data_min / step) * step
    axis_max = math.ceil(data_max / step) * step
    ticks = []
    t = axis_min
    while t <= axis_max + step * 0.001:
        ticks.append(round(t, 10))
        t += step
    return axis_min, axis_max, step, ticks


def linear_scale(value: float, domain_min: float, domain_max: float,
                 range_min: float, range_max: float) -> float:
    if domain_max == domain_min:
        return (range_min + range_max) / 2
    t = (value - domain_min) / (domain_max - domain_min)
    return range_min + t * (range_max - range_min)


def format_tick(value: float) -> str:
    if value == int(value):
        return str(int(value))
    return f"{value:.3g}"

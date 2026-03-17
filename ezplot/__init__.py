"""
ezplot — Simple, beautiful charts with multilingual support.

Usage:
    import ezplot as ez

    a = ez.plot(x=[1,2,3], y=[4,5,6], type="line", title="My Chart")
    ez.show(a)
    a.save("chart.svg")
    a.save("chart.png")  # requires pip install ezplot[png]
"""
from .plot import plot
from .show import show
from .chart import Chart

__version__ = "0.1.0"
__all__ = ["plot", "show", "Chart"]

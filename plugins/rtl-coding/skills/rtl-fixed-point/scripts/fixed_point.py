"""Pure integer and rational reference operations for binary fixed-point RTL."""

from fractions import Fraction
from typing import NamedTuple


class Conversion(NamedTuple):
    rounded: int        # Before saturation or wrap
    raw: int            # Decoded output integer
    bits: int           # Unsigned output bit pattern
    out_of_range: bool  # Rounded integer outside the destination interval


def _integer(n):
    if type(n) is not int:
        raise TypeError("Expected an integer")
    return n


def limits(width: int, *, signed: bool) -> tuple[int, int]:
    """Inclusive range of decoded integers."""
    if _integer(width) < 1 or type(signed) is not bool:
        raise ValueError("Specify a positive width and Boolean signedness")
    extent = 1 << (width - int(signed))
    return (-extent if signed else 0), extent - 1


def decode(bits: int, width: int, *, signed: bool) -> int:
    """Decode a complete port value. Reject accidental truncation."""
    _, hi = limits(width, signed=signed)
    if not 0 <= _integer(bits) < (1 << width):
        raise ValueError("Input bits exceed the port range")
    return bits if bits <= hi else bits - (1 << width)


def width_for(lo: int, hi: int, *, signed: bool) -> int:
    """Minimum positive width covering the supplied closed integer interval."""
    if _integer(lo) > _integer(hi) or type(signed) is not bool:
        raise ValueError("Specify an ordered interval and Boolean signedness")
    if signed:
        return 1 + max(-lo - 1, hi).bit_length()
    if lo < 0:
        raise ValueError("Negative lower bound for unsigned output")
    return max(1, hi.bit_length())


def accumulator_range(lo: int, hi: int, count: int, *, initial: int = 0) -> tuple[int, int]:
    """Bound all exact prefixes for up to count terms in [lo, hi] at one scale."""
    if _integer(lo) > _integer(hi) or _integer(count) < 0:
        raise ValueError("Specify ordered term bounds and a finite nonnegative count")
    _integer(initial)
    return initial + count * min(0, lo), initial + count * max(0, hi)


def quantize_value(value: int | Fraction, fout: int, width: int, *, signed: bool,
                   rounding: str, overflow: str) -> Conversion:
    """Map an exact value to a destination format, rounding before range handling."""
    if not isinstance(value, Fraction):
        _integer(value)
    lo, hi = limits(width, signed=signed)
    scaled = value * Fraction(2) ** _integer(fout)
    q, r = divmod(scaled.numerator, scaled.denominator)
    if rounding == "rne":
        twice = 2 * r
        if twice > scaled.denominator or (twice == scaled.denominator and q % 2):
            q += 1
    elif rounding == "toward_zero":
        if q < 0 and r:
            q += 1
    elif rounding != "floor":
        raise ValueError("Choose rne, toward_zero or floor")

    if overflow == "saturate":
        raw = min(hi, max(lo, q))
    elif overflow == "wrap":
        raw = decode(q % (1 << width), width, signed=signed)
    else:
        raise ValueError("Choose saturate or wrap")
    return Conversion(q, raw, raw % (1 << width), not lo <= q <= hi)


def quantize(n: int, fin: int, fout: int, width: int, *, signed: bool,
             rounding: str, overflow: str) -> Conversion:
    """Convert a decoded input integer at scale 2**(-fin) to a destination format."""
    value = _integer(n) * Fraction(2) ** (-_integer(fin))
    return quantize_value(value, fout, width, signed=signed,
                          rounding=rounding, overflow=overflow)

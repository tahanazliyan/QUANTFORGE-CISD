"""Deterministic, dependency-free CISD reference rules.

This module is a research oracle for unit tests, not an MT5 execution engine.
All inputs must represent completed candles unless explicitly stated otherwise.
"""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from math import isfinite
from typing import Sequence


class RuleViolation(ValueError):
    """Raised when input data cannot form a valid strategy event."""


@dataclass(frozen=True)
class Candle:
    open: float
    high: float
    low: float
    close: float
    tick_size: float
    is_closed: bool = True

    def validate(self) -> None:
        if not all(isfinite(value) for value in (self.open, self.high, self.low, self.close, self.tick_size)):
            raise RuleViolation("INVALID_NUMERIC_INPUT")
        if self.tick_size <= 0:
            raise RuleViolation("INVALID_TICK_SIZE")
        if self.high < max(self.open, self.close):
            raise RuleViolation("INVALID_OHLC_HIGH")
        if self.low > min(self.open, self.close):
            raise RuleViolation("INVALID_OHLC_LOW")
        if self.high < self.low:
            raise RuleViolation("INVALID_OHLC_RANGE")
        quantum = Decimal(str(self.tick_size))
        for price in (self.open, self.high, self.low, self.close):
            normalized = Decimal(_ticks(price, self.tick_size)) * quantum
            if abs(Decimal(str(price)) - normalized) > quantum * Decimal("1e-8"):
                raise RuleViolation("PRICE_NOT_TICK_ALIGNED")


@dataclass(frozen=True)
class DeliveryRun:
    direction: str
    origin: float
    run_extreme: float
    candle_count: int
    tick_size: float


def _require_finite(*values: float) -> None:
    if not all(isfinite(value) for value in values):
        raise RuleViolation("INVALID_NUMERIC_INPUT")


def _ticks(price: float, tick_size: float) -> int:
    _require_finite(price, tick_size)
    if tick_size <= 0:
        raise RuleViolation("INVALID_TICK_SIZE")
    units = Decimal(str(price)) / Decimal(str(tick_size))
    return int(units.to_integral_value(rounding=ROUND_HALF_UP))


def classify_candle(candle: Candle) -> str:
    candle.validate()
    op = _ticks(candle.open, candle.tick_size)
    cl = _ticks(candle.close, candle.tick_size)
    if cl > op:
        return "BULLISH"
    if cl < op:
        return "BEARISH"
    return "DOJI"


def build_delivery_run(candles: Sequence[Candle], max_bars: int = 200) -> DeliveryRun:
    if not candles:
        raise RuleViolation("EMPTY_DELIVERY_RUN")
    if max_bars < 1:
        raise RuleViolation("INVALID_RUN_LIMIT")
    if len(candles) > max_bars:
        raise RuleViolation("RUN_LIMIT_EXCEEDED")
    if any(not candle.is_closed for candle in candles):
        raise RuleViolation("UNCONFIRMED_CANDLE")
    tick_sizes = {Decimal(str(candle.tick_size)) for candle in candles}
    if len(tick_sizes) != 1:
        raise RuleViolation("MIXED_TICK_SIZES_IN_RUN")
    classes = [classify_candle(candle) for candle in candles]
    if classes[0] not in ("BULLISH", "BEARISH"):
        raise RuleViolation("DOJI_CANNOT_START_RUN")
    if any(value != classes[0] for value in classes):
        raise RuleViolation("NON_CONTIGUOUS_DELIVERY_RUN")

    direction = classes[0]
    origin = candles[0].open
    if direction == "BEARISH":
        extreme = min(candle.low for candle in candles)
    else:
        extreme = max(candle.high for candle in candles)
    return DeliveryRun(direction, origin, extreme, len(candles), candles[0].tick_size)


def confirm_cisd(run: DeliveryRun, candle: Candle) -> str | None:
    """Confirm exclusively from a completed candle close crossing the run Origin.

    Confirmation-candle body direction is deliberately irrelevant: the strategy
    rule is a strict close above/below Origin, not a candle-color filter.
    """
    candle.validate()
    if not candle.is_closed:
        raise RuleViolation("UNCONFIRMED_CANDLE")
    if Decimal(str(candle.tick_size)) != Decimal(str(run.tick_size)):
        raise RuleViolation("TICK_SIZE_MISMATCH")
    close_ticks = _ticks(candle.close, candle.tick_size)
    origin_ticks = _ticks(run.origin, candle.tick_size)
    if run.direction == "BEARISH":
        return "BULLISH" if close_ticks > origin_ticks else None
    if run.direction == "BULLISH":
        return "BEARISH" if close_ticks < origin_ticks else None
    raise RuleViolation("INVALID_RUN_DIRECTION")


def qualify_sweep(
    level_price: float,
    liquidity_side: str,
    penetration_extreme: float,
    reclaim_close: float,
    atr: float,
    bars_elapsed: int,
) -> bool:
    _require_finite(level_price, penetration_extreme, reclaim_close, atr)
    if atr <= 0:
        raise RuleViolation("INVALID_ATR")
    if bars_elapsed < 0 or bars_elapsed > 3:
        return False
    minimum = 0.02 * atr
    if liquidity_side == "SELL_SIDE":
        return (level_price - penetration_extreme) >= minimum and reclaim_close > level_price
    if liquidity_side == "BUY_SIDE":
        return (penetration_extreme - level_price) >= minimum and reclaim_close < level_price
    raise RuleViolation("INVALID_LIQUIDITY_SIDE")


def qualify_displacement(
    open_price: float,
    high: float,
    low: float,
    close: float,
    atr: float,
    expected_direction: str,
) -> bool:
    _require_finite(open_price, high, low, close, atr)
    candle_range = high - low
    if atr <= 0:
        raise RuleViolation("INVALID_ATR")
    if candle_range <= 0:
        return False
    body = abs(close - open_price)
    body_ratio = body / candle_range
    if expected_direction == "BULLISH":
        aligned = close > open_price
    elif expected_direction == "BEARISH":
        aligned = close < open_price
    else:
        raise RuleViolation("INVALID_DIRECTION")
    return aligned and body >= 0.8 * atr and body_ratio >= 0.60


def detect_fvg(
    direction: str,
    first_high: float,
    first_low: float,
    third_high: float,
    third_low: float,
    atr: float,
) -> tuple[float, float] | None:
    _require_finite(first_high, first_low, third_high, third_low, atr)
    if atr <= 0:
        raise RuleViolation("INVALID_ATR")
    if direction == "BULLISH":
        if third_low <= first_high:
            return None
        lower, upper = first_high, third_low
    elif direction == "BEARISH":
        if third_high >= first_low:
            return None
        lower, upper = third_high, first_low
    else:
        raise RuleViolation("INVALID_DIRECTION")
    if upper - lower < 0.05 * atr:
        return None
    return (lower, upper)

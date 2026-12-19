import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from reference_model import (
    Candle,
    RuleViolation,
    build_delivery_run,
    classify_candle,
    confirm_cisd,
    detect_fvg,
    qualify_displacement,
    qualify_sweep,
)


class CandleClassificationTests(unittest.TestCase):
    def test_bullish_bearish_and_doji(self):
        self.assertEqual(classify_candle(Candle(100, 103, 99, 102, 1)), "BULLISH")
        self.assertEqual(classify_candle(Candle(100, 101, 97, 98, 1)), "BEARISH")
        self.assertEqual(classify_candle(Candle(100, 102, 98, 100, 1)), "DOJI")

    def test_invalid_ohlc_rejected(self):
        with self.assertRaisesRegex(RuleViolation, "INVALID_OHLC_HIGH"):
            classify_candle(Candle(100, 99, 98, 101, 1))

    def test_prices_must_align_to_tick_size(self):
        with self.assertRaisesRegex(RuleViolation, "PRICE_NOT_TICK_ALIGNED"):
            classify_candle(Candle(100.001, 100.03, 99.99, 100.00, 0.01))

    def test_tick_size_precision(self):
        self.assertEqual(classify_candle(Candle(100.00, 100.03, 99.99, 100.00, 0.01)), "DOJI")


class DeliveryRunTests(unittest.TestCase):
    def setUp(self):
        self.run = build_delivery_run([
            Candle(110, 111, 105, 106, 1),
            Candle(106, 107, 102, 103, 1),
            Candle(103, 104, 99, 100, 1),
        ])

    def test_bearish_run_origin_and_extreme(self):
        self.assertEqual(self.run.direction, "BEARISH")
        self.assertEqual(self.run.origin, 110)
        self.assertEqual(self.run.run_extreme, 99)
        self.assertEqual(self.run.candle_count, 3)

    def test_bullish_run_origin_and_extreme(self):
        run = build_delivery_run([
            Candle(90, 95, 89, 94, 1),
            Candle(94, 99, 93, 98, 1),
        ])
        self.assertEqual(run.origin, 90)
        self.assertEqual(run.run_extreme, 99)

    def test_doji_cannot_be_in_run(self):
        with self.assertRaisesRegex(RuleViolation, "DOJI_CANNOT_START_RUN"):
            build_delivery_run([Candle(100, 102, 98, 100, 1)])

    def test_mixed_direction_is_not_contiguous(self):
        with self.assertRaisesRegex(RuleViolation, "NON_CONTIGUOUS_DELIVERY_RUN"):
            build_delivery_run([
                Candle(100, 101, 97, 98, 1),
                Candle(98, 102, 97, 101, 1),
            ])

    def test_200_bar_bound(self):
        candles = [Candle(300-i, 301-i, 298-i, 299-i, 1) for i in range(200)]
        self.assertEqual(build_delivery_run(candles).candle_count, 200)
        with self.assertRaisesRegex(RuleViolation, "RUN_LIMIT_EXCEEDED"):
            build_delivery_run(candles + [Candle(100, 101, 98, 99, 1)])

    def test_unclosed_candle_rejected(self):
        with self.assertRaisesRegex(RuleViolation, "UNCONFIRMED_CANDLE"):
            build_delivery_run([Candle(100, 101, 97, 98, 1, False)])

    def test_mixed_tick_sizes_rejected(self):
        with self.assertRaisesRegex(RuleViolation, "MIXED_TICK_SIZES_IN_RUN"):
            build_delivery_run([
                Candle(100, 101, 97, 98, 1),
                Candle(98, 99, 95, 96, 0.1),
            ])


class CISDConfirmationTests(unittest.TestCase):
    def setUp(self):
        self.bearish_run = build_delivery_run([
            Candle(110, 111, 105, 106, 1),
            Candle(106, 107, 102, 103, 1),
        ])

    def test_bullish_close_above_origin_confirms(self):
        self.assertEqual(
            confirm_cisd(self.bearish_run, Candle(106, 112, 105, 111, 1)),
            "BULLISH",
        )

    def test_bullish_cisd_does_not_require_bullish_confirmation_body(self):
        # Bearish body, but the completed close is still strictly above Origin.
        self.assertEqual(
            confirm_cisd(self.bearish_run, Candle(115, 116, 110, 111, 1)),
            "BULLISH",
        )

    def test_doji_close_above_origin_can_confirm_cisd(self):
        self.assertEqual(
            confirm_cisd(self.bearish_run, Candle(111, 112, 110, 111, 1)),
            "BULLISH",
        )

    def test_wick_above_origin_without_close_does_not_confirm(self):
        self.assertIsNone(
            confirm_cisd(self.bearish_run, Candle(106, 112, 104, 109, 1))
        )

    def test_close_equal_to_origin_does_not_confirm(self):
        self.assertIsNone(
            confirm_cisd(self.bearish_run, Candle(106, 111, 105, 110, 1))
        )

    def test_unclosed_confirmation_rejected(self):
        with self.assertRaisesRegex(RuleViolation, "UNCONFIRMED_CANDLE"):
            confirm_cisd(self.bearish_run, Candle(106, 112, 105, 111, 1, False))

    def test_invalid_confirmation_ohlc_rejected(self):
        with self.assertRaisesRegex(RuleViolation, "INVALID_OHLC_HIGH"):
            confirm_cisd(self.bearish_run, Candle(106, 109, 105, 111, 1))

    def test_unaligned_confirmation_price_rejected(self):
        with self.assertRaisesRegex(RuleViolation, "PRICE_NOT_TICK_ALIGNED"):
            confirm_cisd(self.bearish_run, Candle(106.1, 112, 105, 111, 1))

    def test_confirmation_tick_size_must_match_run(self):
        with self.assertRaisesRegex(RuleViolation, "TICK_SIZE_MISMATCH"):
            confirm_cisd(self.bearish_run, Candle(106, 112, 105, 111, 0.1))

    def test_bearish_confirmation(self):
        bullish_run = build_delivery_run([
            Candle(90, 95, 89, 94, 1),
            Candle(94, 99, 93, 98, 1),
        ])
        self.assertEqual(confirm_cisd(bullish_run, Candle(97, 98, 88, 89, 1)), "BEARISH")

    def test_bearish_cisd_does_not_require_bearish_confirmation_body(self):
        bullish_run = build_delivery_run([
            Candle(90, 95, 89, 94, 1),
            Candle(94, 99, 93, 98, 1),
        ])
        # Bullish body, but the completed close is strictly below Origin.
        self.assertEqual(confirm_cisd(bullish_run, Candle(85, 91, 84, 89, 1)), "BEARISH")


class SweepTests(unittest.TestCase):
    def test_sell_side_sweep_qualifies(self):
        self.assertTrue(qualify_sweep(100, "SELL_SIDE", 99.7, 100.2, 10, 2))

    def test_buy_side_sweep_qualifies(self):
        self.assertTrue(qualify_sweep(100, "BUY_SIDE", 100.3, 99.8, 10, 3))

    def test_penetration_below_minimum_fails(self):
        self.assertFalse(qualify_sweep(100, "SELL_SIDE", 99.9, 100.2, 10, 1))

    def test_late_reclaim_fails(self):
        self.assertFalse(qualify_sweep(100, "SELL_SIDE", 99.7, 100.2, 10, 4))

    def test_no_reclaim_fails(self):
        self.assertFalse(qualify_sweep(100, "SELL_SIDE", 99.7, 99.9, 10, 1))


class DisplacementAndFVGTests(unittest.TestCase):
    def test_displacement_thresholds(self):
        self.assertTrue(qualify_displacement(100, 111, 99, 110, 10, "BULLISH"))
        self.assertFalse(qualify_displacement(100, 110, 99, 105, 10, "BULLISH"))

    def test_displacement_exact_body_threshold_qualifies(self):
        self.assertTrue(qualify_displacement(100, 110, 100, 108, 10, "BULLISH"))

    def test_displacement_exact_body_ratio_threshold_qualifies(self):
        self.assertTrue(qualify_displacement(100, 110, 100, 106, 7.5, "BULLISH"))

    def test_zero_range_displacement_fails(self):
        self.assertFalse(qualify_displacement(100, 100, 100, 100, 10, "BULLISH"))

    def test_bullish_fvg(self):
        self.assertEqual(detect_fvg("BULLISH", 100, 98, 103, 101, 10), (100, 101))

    def test_bearish_fvg(self):
        self.assertEqual(detect_fvg("BEARISH", 102, 100, 99, 97, 10), (99, 100))

    def test_fvg_below_minimum_width_fails(self):
        self.assertIsNone(detect_fvg("BULLISH", 100, 98, 100.2, 100.1, 10))

    def test_fvg_exact_minimum_width_qualifies(self):
        self.assertEqual(detect_fvg("BULLISH", 100, 98, 100.5, 100.5, 10), (100, 100.5))


class SweepBoundaryAndInputTests(unittest.TestCase):
    def test_sell_side_exact_penetration_threshold_qualifies(self):
        self.assertTrue(qualify_sweep(100, "SELL_SIDE", 99.8, 100.1, 10, 1))

    def test_buy_side_exact_penetration_threshold_qualifies(self):
        self.assertTrue(qualify_sweep(100, "BUY_SIDE", 100.2, 99.9, 10, 1))

    def test_reclaim_on_level_is_not_a_strict_reclaim(self):
        self.assertFalse(qualify_sweep(100, "SELL_SIDE", 99.7, 100, 10, 1))
        self.assertFalse(qualify_sweep(100, "BUY_SIDE", 100.3, 100, 10, 1))

    def test_zero_elapsed_bars_is_within_configured_window(self):
        self.assertTrue(qualify_sweep(100, "SELL_SIDE", 99.7, 100.2, 10, 0))

    def test_negative_elapsed_bars_fails(self):
        self.assertFalse(qualify_sweep(100, "SELL_SIDE", 99.7, 100.2, 10, -1))

    def test_non_positive_atr_is_rejected(self):
        for atr in (0, -1):
            with self.subTest(atr=atr):
                with self.assertRaisesRegex(RuleViolation, "INVALID_ATR"):
                    qualify_sweep(100, "SELL_SIDE", 99.7, 100.2, atr, 1)

    def test_invalid_liquidity_side_is_rejected(self):
        with self.assertRaisesRegex(RuleViolation, "INVALID_LIQUIDITY_SIDE"):
            qualify_sweep(100, "UNKNOWN", 99.7, 100.2, 10, 1)


class DisplacementBoundaryAndInputTests(unittest.TestCase):
    def test_bearish_exact_thresholds_qualify(self):
        self.assertTrue(qualify_displacement(110, 110, 100, 102, 10, "BEARISH"))

    def test_wrong_direction_does_not_qualify(self):
        self.assertFalse(qualify_displacement(100, 110, 99, 110, 10, "BEARISH"))
        self.assertFalse(qualify_displacement(110, 111, 100, 100, 10, "BULLISH"))

    def test_non_positive_atr_is_rejected(self):
        for atr in (0, -1):
            with self.subTest(atr=atr):
                with self.assertRaisesRegex(RuleViolation, "INVALID_ATR"):
                    qualify_displacement(100, 111, 99, 110, atr, "BULLISH")

    def test_invalid_direction_is_rejected(self):
        with self.assertRaisesRegex(RuleViolation, "INVALID_DIRECTION"):
            qualify_displacement(100, 111, 99, 110, 10, "SIDEWAYS")


class FVGBoundaryAndInputTests(unittest.TestCase):
    def test_bearish_exact_minimum_width_qualifies(self):
        self.assertEqual(detect_fvg("BEARISH", 102, 100, 99.5, 98, 10), (99.5, 100))

    def test_bearish_gap_below_minimum_width_fails(self):
        self.assertIsNone(detect_fvg("BEARISH", 102, 100, 99.6, 98, 10))

    def test_touching_gap_boundary_is_not_an_fvg(self):
        self.assertIsNone(detect_fvg("BULLISH", 100, 98, 103, 100, 10))
        self.assertIsNone(detect_fvg("BEARISH", 102, 100, 100, 97, 10))

    def test_non_positive_atr_is_rejected(self):
        for atr in (0, -1):
            with self.subTest(atr=atr):
                with self.assertRaisesRegex(RuleViolation, "INVALID_ATR"):
                    detect_fvg("BULLISH", 100, 98, 103, 101, atr)

    def test_invalid_direction_is_rejected(self):
        with self.assertRaisesRegex(RuleViolation, "INVALID_DIRECTION"):
            detect_fvg("SIDEWAYS", 100, 98, 103, 101, 10)



class NonFiniteInputTests(unittest.TestCase):
    def test_candle_rejects_nan_and_infinite_prices(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=bad):
                with self.assertRaisesRegex(RuleViolation, "INVALID_NUMERIC_INPUT"):
                    classify_candle(Candle(100, 103, 99, bad, 1))

    def test_candle_rejects_non_finite_tick_size(self):
        for bad in (float("nan"), float("inf")):
            with self.subTest(value=bad):
                with self.assertRaisesRegex(RuleViolation, "INVALID_NUMERIC_INPUT"):
                    classify_candle(Candle(100, 103, 99, 102, bad))

    def test_sweep_rejects_non_finite_numeric_inputs(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=bad):
                with self.assertRaisesRegex(RuleViolation, "INVALID_NUMERIC_INPUT"):
                    qualify_sweep(100, "SELL_SIDE", 99.7, 100.2, bad, 1)

    def test_displacement_rejects_non_finite_numeric_inputs(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=bad):
                with self.assertRaisesRegex(RuleViolation, "INVALID_NUMERIC_INPUT"):
                    qualify_displacement(100, 111, 99, 110, bad, "BULLISH")

    def test_fvg_rejects_non_finite_numeric_inputs(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=bad):
                with self.assertRaisesRegex(RuleViolation, "INVALID_NUMERIC_INPUT"):
                    detect_fvg("BULLISH", 100, 98, 103, 101, bad)


if __name__ == "__main__":
    unittest.main(verbosity=2)

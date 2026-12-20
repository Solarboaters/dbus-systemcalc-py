"""Check the clock used by the GPS delegate through the system calculator."""
import datetime
import importlib.util
import math
from pathlib import Path
import unittest
from unittest.mock import patch

import context
import delegates
import patches
from base import TestSystemCalcBase
from mock_gobject import timer_manager


class GpsProductionClockTest(TestSystemCalcBase):
    gps = 'com.victronenergy.gps.ttyX1'

    def setUp(self):
        self.correction = 0

        class WallClock(datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                return timer_manager.datetime + datetime.timedelta(seconds=self.correction)

        # Load a separate class because gps_test replaces Gps._get_time.
        # Let the production delegate choose between the two clocks.
        spec = importlib.util.spec_from_file_location(
            "gps_production_clock", Path(__file__).resolve().parents[1] / "delegates/gps.py")
        module = importlib.util.module_from_spec(spec)
        with patch("time.monotonic", lambda: timer_manager.time / 1000.0), \
                patch("datetime.datetime", WallClock):
            spec.loader.exec_module(module)
        # Propagate timer exceptions to the test runner instead of exiting it.
        with patch.object(delegates, "Gps", module.Gps), \
                patch("dbus_systemcalc.exit_on_error", lambda callback: callback()):
            super().setUp()

        self._set_setting('/Settings/Gui/ElectricPropulsionUI/Enabled', 1)
        self._add_device(self.gps, values={'/Speed': 5, '/Fix': 1})
        self._update_values()
        self._check_values({'/GpsSpeed': 5})
        self._check_settings({'gpsspeedmax': 5})

    def change_speed(self, speed, correction):
        self.correction = correction
        self._monitor.set_value(self.gps, '/Speed', speed)
        self._update_values()

    def test_slowing_down_does_not_inflate_speed_gauge(self):
        # One second elapses, but the wall clock is set back two seconds.
        self.change_speed(3, -2)
        self._check_settings({'gpsspeedmax': 5})
        self._check_values({'/GpsSpeed': 3 + 2 * math.exp(-1)})

    def test_backwards_wall_clock_correction(self):
        self.change_speed(6, -3600)
        self._check_values({'/GpsSpeed': 6 - math.exp(-1)})

    def test_forwards_wall_clock_correction(self):
        self.change_speed(6, 3600)
        self._check_values({'/GpsSpeed': 6 - math.exp(-1)})

    def test_normal_elapsed_interval(self):
        self.change_speed(6, 0)
        self._check_values({'/GpsSpeed': 6 - math.exp(-1)})
        self.assertAlmostEqual(self._system_calc._settings['gpsspeedmax'], 6 - math.exp(-1))


if __name__ == "__main__":
    unittest.main()

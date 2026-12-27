import unittest

from analyse import analyse_readings


class TestAnalyseReadings(unittest.TestCase):
    def test_pump_stopped(self):
        readings = [{"flow_lps": 0.0}, {"flow_lps": 0.0}, {"flow_lps": 0.0}]

        result = analyse_readings(readings, 3)

        self.assertEqual(result["average_recorded_flow"], 0.0)
        self.assertIsNone(result["average_operating_flow"])
        self.assertEqual(result["data_completeness"], 100)

    def test_partial_network_failure(self):
        readings = [
            {"flow_lps": 10.0},
            {"flow_lps": 12.0},
            {"flow_lps": None},
            {"flow_lps": 0.0},
            {"flow_lps": 14.0},
        ]

        result = analyse_readings(readings, 10)

        self.assertEqual(result["average_recorded_flow"], 9.0)
        self.assertEqual(result["average_operating_flow"], 12)
        self.assertEqual(result["data_completeness"], 40)

    def test_invalid_configuration(self):
        with self.assertRaises(ValueError):
            analyse_readings([], 0)

    def test_floating_point_precision(self):
        readings = [{"flow_lps": 0.1}, {"flow_lps": 0.2}, {"flow_lps": 0.3}]

        result = analyse_readings(readings, 3)

        self.assertAlmostEqual(result["average_recorded_flow"], 0.2)

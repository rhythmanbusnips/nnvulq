# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import unittest
import numpy as np
from engine import predict, backtest, observations, analyze


class TimeTests(unittest.TestCase):
    def test_weekly_series(self):
        series=np.tile(np.arange(7),30)
        errors,_=backtest(series,14,'Seasonal naïve')
        self.assertEqual(errors.sum(),0)

    def test_no_future_leak(self):
        _,y=observations([])
        first=backtest(y,7,'Extra trees')[0]
        y[-1]+=10000
        second=backtest(y,7,'Extra trees')[0]
        np.testing.assert_allclose(first[:-1],second[:-1])

    def test_reject_horizon(self):
        with self.assertRaises(ValueError):
            analyze([], '0','Extra trees')

    def test_bounds(self):
        for _,p,lo,hi in analyze([], '7','Extra trees')['rows']:
            self.assertTrue(0<=lo<=p<=hi)

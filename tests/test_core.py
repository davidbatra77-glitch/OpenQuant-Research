from datetime import date,timedelta
from pathlib import Path
import unittest
from openquant.core import Bar, backtest, ema, macd_cross, macd_hist, read_csv, summarize, validate

def bars(rows):
    return [Bar(date(2020,1,1)+timedelta(days=i),*r) for i,r in enumerate(rows)]

class CoreTests(unittest.TestCase):
    def test_ema(self):
        self.assertEqual(ema([10,12,14],3),[10,11,12.5])
    def test_constant_histogram(self):
        self.assertEqual(macd_hist([100]*100),[0]*100)
    def test_signal_prefix_stable(self):
        x=read_csv(Path(__file__).parents[1]/"examples/synthetic_daily.csv")
        self.assertTrue(any(macd_cross(x)))
        for cut in (70,100,160,220):
            self.assertEqual(macd_cross(x[:cut]),macd_cross(x)[:cut])
    def test_gap_stop(self):
        x=bars([(100,101,99,100),(100,101,98,100),(85,90,80,85)])
        t=backtest(x,[True,False,False],hold=2,stop_pct=.08,fee_bps=0)[0]
        self.assertEqual((t.entry,t.exit,t.exit_price,t.reason),(x[1].date,x[2].date,85,"stop"))
    def test_intraday_stop_entry_day(self):
        x=bars([(100,101,99,100),(100,101,90,99)])
        t=backtest(x,[True,False],hold=1,stop_pct=.08,fee_bps=0)[0]
        self.assertAlmostEqual(t.exit_price,92)
        self.assertEqual(t.reason,"stop")
    def test_costs_and_time_exit(self):
        x=bars([(100,101,99,100),(105,110,104,109)])
        t=backtest(x,[True,False],hold=1,fee_bps=5)[0]
        self.assertEqual(t.entry_price,105)
        self.assertAlmostEqual(t.net_return,109*.9995/(105*1.0005)-1)
        self.assertEqual(t.reason,"time")
    def test_no_overlaps_or_exit_bar_signal(self):
        x=bars([(100,101,99,100)]*8)
        t=backtest(x,[True]*8,hold=2)
        self.assertEqual([a.signal for a in t],[x[0].date,x[3].date])
    def test_incomplete_window(self):
        x=bars([(100,101,99,100)]*2)
        self.assertEqual(backtest(x,[True,False],hold=2),[])
    def test_bad_ohlc(self):
        with self.assertRaises(ValueError):
            validate(bars([(100,90,80,100)]))
    def test_duplicate_dates(self):
        x=bars([(100,101,99,100)])
        with self.assertRaises(ValueError):
            validate(x+x)
    def test_invalid_params(self):
        with self.assertRaises(ValueError):
            backtest([],[],hold=0)
    def test_empty_stats(self):
        self.assertIsNone(summarize([])["mean_trade_return"])

if __name__=="__main__":
    unittest.main()

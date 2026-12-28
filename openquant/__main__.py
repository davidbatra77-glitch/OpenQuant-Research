"""Command line entry point."""
import argparse
import csv
import json
from dataclasses import asdict, fields
from .core import Trade, read_csv, macd_cross, backtest, summarize

def main():
    p=argparse.ArgumentParser(description="Run a single-symbol daily MACD baseline")
    p.add_argument("csv",help="Daily OHLC CSV")
    p.add_argument("--hold",type=int,default=63)
    p.add_argument("--stop",type=float,default=.08,help="Stop fraction, e.g. .08")
    p.add_argument("--fee-bps",type=float,default=5)
    p.add_argument("--out",help="Optional trade CSV")
    args=p.parse_args()
    try:
        bars=read_csv(args.csv)
        trades=backtest(bars,macd_cross(bars),hold=args.hold,stop_pct=args.stop,fee_bps=args.fee_bps)
    except (ValueError,OSError) as e:
        p.error(str(e))
    print(json.dumps(summarize(trades),indent=2,allow_nan=False))
    if args.out:
        with open(args.out,"w",newline="",encoding="utf-8") as f:
            writer=csv.DictWriter(f,fieldnames=[x.name for x in fields(Trade)])
            writer.writeheader()
            writer.writerows(asdict(t) for t in trades)

if __name__=="__main__":
    main()

"""Deterministic, long-only daily research engine; no live trading."""
from dataclasses import dataclass
from datetime import date
from math import isfinite
from pathlib import Path
import csv

@dataclass(frozen=True)
class Bar:
    date: date
    open: float
    high: float
    low: float
    close: float

@dataclass(frozen=True)
class Trade:
    signal: date
    entry: date
    exit: date
    entry_price: float
    exit_price: float
    reason: str
    net_return: float

def validate(bars):
    previous = None
    for b in bars:
        if previous is not None and b.date <= previous:
            raise ValueError("Dates must be strictly increasing and unique")
        previous = b.date
        prices = (b.open, b.high, b.low, b.close)
        if not all(isfinite(x) and x > 0 for x in prices):
            raise ValueError("Prices must be finite and positive")
        if not b.low <= min(b.open,b.close) <= max(b.open,b.close) <= b.high:
            raise ValueError("Inconsistent OHLC prices")

def read_csv(path: str | Path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not {"date","open","high","low","close"} <= set(reader.fieldnames or []):
            raise ValueError("CSV requires date,open,high,low,close")
        bars = [Bar(date.fromisoformat(r["date"]), *(float(r[k]) for k in ("open","high","low","close"))) for r in reader]
    validate(bars)
    return bars

def ema(values, span):
    if span < 1:
        raise ValueError("span must be positive")
    out = []
    a = 2/(span+1)
    for v in values:
        out.append(v if not out else a*v+(1-a)*out[-1])
    return out

def macd_hist(values, fast=12, slow=26, signal=9):
    if not 0 < fast < slow or signal < 1:
        raise ValueError("Require 0 < fast < slow and signal > 0")
    line = [a-b for a,b in zip(ema(values,fast),ema(values,slow))]
    return [m-s for m,s in zip(line,ema(line,signal))]

def macd_cross(bars, warmup=60):
    """Signals are generated at daily close, after warmup completed bars."""
    validate(bars)
    if warmup < 1:
        raise ValueError("warmup must be positive")
    hist = macd_hist([b.close for b in bars])
    return [i>=warmup and hist[i]>0 and hist[i-1]<=0 for i in range(len(hist))]

def backtest(bars, signals, *, hold=63, stop_pct=0.08, fee_bps=5):
    """Single-symbol, non-overlapping trades. Next-open entry; gap-aware fixed stop.
    Time exit at the known Nth close. Reject incomplete potential holding windows.
    Stop execution precedes time exit; no same-bar exit/re-entry signal.
    No allocation, market impact, dividends, taxes or options model.
    """
    validate(bars)
    if len(bars)!=len(signals):
        raise ValueError("signals and bars must align")
    if not isinstance(hold,int) or hold<1 or not 0<stop_pct<1 or not 0<=fee_bps<10000:
        raise ValueError("Invalid holding period, stop or fee")
    fee=fee_bps/10000
    trades=[]
    last_exit=-1
    for i, sig in enumerate(signals):
        if not sig or i<=last_exit or i+hold>=len(bars):
            continue
        entry=i+1
        price=bars[entry].open
        stop=price*(1-stop_pct)
        for j in range(entry,entry+hold):
            b=bars[j]
            if b.low<=stop:
                out=min(b.open,stop)
                reason="stop"
                break
            if j==entry+hold-1:
                out=b.close
                reason="time"
                break
        last_exit=j
        trades.append(Trade(bars[i].date,bars[entry].date,bars[j].date,price,out,reason,out*(1-fee)/(price*(1+fee))-1))
    return trades

def summarize(trades):
    r=[t.net_return for t in trades]
    n=len(r)
    gains=sum(x for x in r if x>0)
    losses=-sum(x for x in r if x<0)
    return {"trades":n,"mean_trade_return":sum(r)/n if n else None,
            "win_rate":sum(x>0 for x in r)/n if n else None,
            "profit_factor":gains/losses if losses else None}

"""Rerun archived V10 with a privately supplied original data directory."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
import pandas as pd

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data",type=Path)
    args=parser.parse_args()
    root=Path(__file__).resolve().parent
    data=args.data.resolve()
    with tempfile.TemporaryDirectory() as temp:
        for script in ("checks.py","replay.py"):
            subprocess.run([sys.executable,str(root/"legacy"/script),str(data)],cwd=temp,check=True)
        for name in ("execution.csv","timing.csv"):
            actual=pd.read_csv(Path(temp)/name)
            expected=pd.read_csv(root/name)
            pd.testing.assert_frame_equal(expected,actual,check_exact=False,rtol=1e-10,atol=1e-12)
            print(f"{name}: matched {len(actual)} rows")
if __name__=="__main__":
    main()

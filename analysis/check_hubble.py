"""Run from project root after python analysis/hubble.py."""
import json
from math import hypot, isclose
from pathlib import Path

data = json.loads(Path('data/hubble.json').read_text())
refs = data['measurements'][:3]
# Independent variance form, then numerical bisection instead of algebra.
def check(x, variance, baseline=False):
    lens = 2.35**2
    mu = (x*lens + 71.1*variance)/(variance+lens)
    se = (variance*lens/(variance+lens))**0.5
    print('mean, SE', mu, se)
    if baseline:
        assert data['free'] == dict(h0=round(mu,2),err=round(se,2))
    for ref in refs:
        def z(e):
            return abs(mu-ref['h0'])/hypot(e,ref['err'])
        limit = None
        if z(0)>=3:
            lo,hi = 0,10
            for _ in range(60):
                mid = (lo+hi)/2
                if z(mid)>=3: lo=mid
                else: hi=mid
            limit=lo
        print(ref['name'], 'current',z(se),'at SE=1',z(1),'ceiling',z(0),'threshold',limit)
        if baseline:
            expected=data['three_sigma'][ref['name']]
            assert expected is limit or isclose(expected,limit,abs_tol=1e-12)
check(70.39,1.22**2+1.33**2+.70**2,True)
# Replace the overlapping estimate, never combine the two.
check(68.81,1.79**2+1.32**2)

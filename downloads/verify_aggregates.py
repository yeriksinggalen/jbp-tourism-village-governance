"""Verify derived aggregate arithmetic and empirical median classifications.
Run from ZIP root: python3 verify_aggregates.py; no dependencies required.
"""
import csv, statistics, math
from pathlib import Path
P=Path(__file__).resolve().parent/'data'
rows=list(csv.DictReader((P/'province-aggregates.csv').open()))
assert len(rows)==38 and len({r['province_code'] for r in rows})==38
assert sum(int(r['total']) for r in rows)==6342
assert sum(int(r['mature']) for r in rows)==370
assert sum(int(float(r['id2025_valid'])) for r in rows if r['id2025_valid'])==75261
for r in rows:
 t=int(r['total']);m=int(r['advanced'])+int(r['independent'])
 assert t==sum(int(r[k]) for k in ('pioneering','developing','advanced','independent'))
 assert m==int(r['mature'])
 assert math.isclose(m/t,float(r['mature_share']),abs_tol=1e-12)
 assert math.isclose(100*t/int(r['administrative_units']),float(r['registry_per_100_admin_units']),abs_tol=1e-12)
 if int(r['enumerated_desa']):
  assert int(r['enumerated_desa'])==sum(int(r[k]) for k in ('sid_updated','sid_not_updated','sid_none'))
  assert math.isclose(int(r['sid_updated'])/int(r['enumerated_desa']),float(r['sid_updated_share']),abs_tol=1e-12)
 else: assert not r['sid_updated_share']
defined=[r for r in rows if r['sid_updated_share']]
m=statistics.median(float(r['mature_share']) for r in defined);s=statistics.median(float(r['sid_updated_share']) for r in defined)
for r in rows:
 if not r['sid_updated_share']: q='not_applicable_no_desa'
 elif float(r['mature_share'])<m and float(r['sid_updated_share'])<s:q='dual_need'
 elif float(r['mature_share'])<m:q='tourism_capacity'
 elif float(r['sid_updated_share'])<s:q='digital_governance'
 else:q='potential_peer_learning'
 assert r['policy_quadrant']==q
print('PASS: 38 provinces; 6342 allocated, 370 mature; 37 applicable; all indicator arithmetic and empirical categories checked.')

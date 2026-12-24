"""Build an indicative province geometry reference; requires Shapely 2.x.

Source is the pinned ODbL geometry only, never tourism statistics. Run from
project checkout and retain license, credits and source metadata. No network.
"""
from pathlib import Path
import csv,json,hashlib,gzip,sys
from shapely.geometry import shape,mapping
OUT=Path(__file__).resolve().parent
SRC=Path(sys.argv[1])  # explicit downloaded pinned ODbL source path
CW=OUT/'province-crosswalk.csv'
PIN='c4d208a03a71553a1082f960ebdaa88c1d8e9389'
URL=f'https://raw.githubusercontent.com/ahsa29/kpu-osm-boundaries-2026/{PIN}/data/2026-10-10b/MapNational.geojson'
TOLERANCE=0.01  # degrees, illustrative web map only
source=SRC.read_bytes()
assert hashlib.sha256(source).hexdigest()=='9dd43439b284186c91a2443c9fb9e5eabb885f75597f1ab83221f43a7ef88de7'
raw=json.loads(source)
cross=list(csv.DictReader(CW.open(encoding='utf-8-sig',newline='')))
assert len(cross)==38
bycode={r['osm_code']:r for r in cross};assert len(bycode)==38
assert len({r['province_code'] for r in cross})==38
features=[];component_count=0;source_component_count=0;ratios=[]
def components(g):return len(g.geoms) if g.geom_type=='MultiPolygon' else 1
for f in raw['features']:
 props=f['properties'];code=props['code'];name=props['province']
 row=bycode[code];assert row['source_name']==name
 orig=shape(f['geometry']);assert orig.is_valid and not orig.is_empty
 g=orig.simplify(TOLERANCE,preserve_topology=True)
 assert g.is_valid and not g.is_empty and g.geom_type in ('MultiPolygon','Polygon')
 assert components(g)==components(orig),(code,components(g),components(orig))
 source_component_count+=components(orig);component_count+=components(g)
 ratios.append(g.area/orig.area)
 features.append({'type':'Feature','properties':{'osm_code':code,'source_name':name},'geometry':mapping(g)})
assert len(features)==38 and {f['properties']['osm_code'] for f in features}==set(bycode)
geo={'type':'FeatureCollection','name':'indonesia-provinces-osm-reference','license':'ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/)','attribution':'© OpenStreetMap contributors (https://www.openstreetmap.org/copyright); derivative of pinned October 2026 third-party reference','source':URL,'reference_date':'2026-10-10b','visual_simplification_degrees':TOLERANCE,'features':features}
b=json.dumps(geo,ensure_ascii=False,separators=(',',':')).encode()
f=OUT/'indonesia-provinces-osm-reference.geojson'
f.write_bytes(b)
# Verify serialized geometry, not just in-memory representation.
readback=json.loads(f.read_bytes())
assert len(readback['features'])==38 and all(shape(x['geometry']).is_valid and not shape(x['geometry']).is_empty for x in readback['features'])
qa={
 'geometry_source_sha256': hashlib.sha256(source).hexdigest(),
 'geometry_derivative_sha256':hashlib.sha256(b).hexdigest(),
 'geojson_bytes':len(b),'gzip_bytes_estimate':len(gzip.compress(b)),
 'source_features':len(raw['features']),'derivative_features':len(features),
 'source_polygon_components':source_component_count,'derivative_polygon_components':component_count,
 'valid_nonempty_features':38,'exact_source_name_and_osm_code_joins':38,'distinct_jadesta_province_code_joins':38,
 'reference_crs':'RFC 7946 longitude, latitude WGS84',
 'simplification':'GEOS topology-preserving per feature; 0.01 decimal degrees, display only, not a seamless topology guarantee',
 'planar_polygon_area_ratio_min_max_for_display_qa':[min(ratios),max(ratios)],
 'source_url':URL,'license':'ODbL 1.0; © OpenStreetMap contributors'
}
(OUT/'geometry-qa.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(qa,indent=2))

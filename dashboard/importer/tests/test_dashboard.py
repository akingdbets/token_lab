import hashlib,json,os,unittest
from pathlib import Path
ROOT=Path('/data/grafana-dashboards')
if not ROOT.exists():ROOT=Path(__file__).resolve().parents[3]/'dashboard/grafana/dashboards'
class DashboardContract(unittest.TestCase):
 def test_singleton_configuration_is_unchanged_except_navigation(self):
  d=json.loads((ROOT/'tokenlab-mvp.json').read_text());d.pop('links',None)
  self.assertEqual(hashlib.sha256(json.dumps(d,sort_keys=True).encode()).hexdigest(),'2cc68d829a8380186e8824d5707a7ecc37ab068a8ab0bff7eb500280d8070ddd')
 def test_every_multiturn_visualization_uses_postgres_and_no_external_images(self):
  d=json.loads((ROOT/'tokenlab-multiturn.json').read_text());ids=[]
  for p in d['panels']:
   ids.append(p['id'])
   if p['type']=='row':continue
   self.assertIn(p['type'],['stat','barchart','table','xychart'])
   self.assertEqual(p['datasource']['uid'],'tokenlab-postgres');self.assertTrue(p['targets'])
   for t in p['targets']:
    self.assertTrue('FROM mt_' in t['rawSql'] or 'LEFT JOIN mt_metrics' in t['rawSql'])
    self.assertEqual(t['format'],'table')
  self.assertEqual(len(ids),len(set(ids)))
 def test_scatter_exposes_all_ten_conditions_and_primary_ni_is_used(self):
  d=json.loads((ROOT/'tokenlab-multiturn.json').read_text());xy=next(p for p in d['panels'] if p['type']=='xychart')
  self.assertEqual(len(xy['targets']),10)
  self.assertEqual(xy['pluginVersion'],'12.2.0')
  self.assertEqual(xy['options']['mapping'],'manual')
  self.assertEqual([s['frame']['matcher']['options'] for s in xy['options']['series']],list(range(10)))
  self.assertEqual([s['y']['matcher']['options'] for s in xy['options']['series']],['N','W50','H25','H50','R25','R50','K25','K50','S25','S50'])
  stat=next(p for p in d['panels'] if p['title'].startswith('완료 trial'))
  self.assertEqual(stat['fieldConfig']['defaults']['unit'],'locale')
  retention=next(p for p in d['panels'] if p['title'].startswith('정확도 유지율'))
  self.assertGreater(retention['fieldConfig']['defaults']['max'],101)
  performance=next(p for p in d['panels'] if p['title'].startswith('최종 성능'))
  self.assertIn('non_inferior IS FALSE',performance['targets'][0]['rawSql'])
  self.assertNotIn('non_inferiority_cluster',performance['targets'][0]['rawSql'])

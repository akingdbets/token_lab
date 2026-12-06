import copy,json,os,tempfile,unittest,uuid
from pathlib import Path
from unittest.mock import patch
from src.import_multiturn import inspect_multiturn,import_multiturn,fastapi_facts,REQUIRED,CONDITIONS
from src.import_results import ImportFailure,ImportConflict
from src.migrate import apply_migrations
DOCS=Path(os.environ.get('TEST_DOCS_ROOT','/data/docs'))
if not DOCS.is_dir():DOCS=Path(__file__).resolve().parents[3]/'docs'
SQL=Path(os.environ.get('TEST_SQL_ROOT','/app/sql'))
if not SQL.is_dir():SQL=Path(__file__).resolve().parents[3]/'dashboard/sql'
class MultiturnValidation(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.bundle=inspect_multiturn(DOCS)
 def test_real_sources_all_conditions_and_requested_values(self):
  b=self.bundle;self.assertEqual(len(b.trials),7600);self.assertEqual(set(b.analysis['metrics']),set(CONDITIONS))
  for label,total,retention in [('R25',66.83,98.07),('H50',44.76,99.87)]:
   m=b.analysis['metrics'][label];self.assertEqual(m['total_token_reduction_pct'],total);self.assertEqual(round(m['retention_pct'],2),retention)
  self.assertEqual(b.api_failures,0);self.assertEqual(b.review['human_reviewed_turns'],0)
 def test_real_question_types_are_not_hand_entered(self):
  values={(label,tt):value for label,tt,value,_ in self.bundle.question_types}
  self.assertEqual(values['W50','recall'],.143);self.assertEqual(values['W50','update'],.300)
  self.assertEqual(values['W50','synthesis'],.179)
  m=self.bundle.analysis['metrics'];self.assertEqual(round(m['N']['by_turn_type']['same_doc_new_topic']*100,2),99.38)
  self.assertEqual(round(m['R25']['by_turn_type']['same_doc_new_topic']*100,2),97.71)
  self.assertEqual([(x[0],x[1]) for x in self.bundle.observations],[('H25_update_errors',28),('H25_update_errors_with_overflow',26)])
  self.assertAlmostEqual(self.bundle.domains['domains']['FastAPI']['metrics']['H25']['overflow_rate'],.176)
 def test_missing_empty_bundle_is_safe_but_partial_bundle_is_rejected(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);self.assertIsNone(inspect_multiturn(root))
   legacy=root/'results/multiturn_v2_stage1.md';legacy.parent.mkdir();legacy.write_text('Existing FastAPI report without Wikivoyage')
   self.assertIsNone(inspect_multiturn(root))
   target=root/REQUIRED[3];target.parent.mkdir(parents=True);target.write_text('{}')
   with self.assertRaisesRegex(ImportFailure,'partial'):inspect_multiturn(root)
 def test_changed_trial_hash_and_malformed_tables_are_rejected(self):
  original=Path.read_bytes
  def changed(p):return original(p)+b' ' if p==DOCS/REQUIRED[2] else original(p)
  with patch.object(Path,'read_bytes',new=changed),self.assertRaisesRegex(ImportFailure,'hash mismatch'):inspect_multiturn(DOCS)
  with self.assertRaises(ImportFailure):fastapi_facts('| wrong |','')
 def test_no_input_files_are_written_and_import_is_deterministic(self):
  with patch.object(Path,'write_text',side_effect=AssertionError('sources are read-only')),patch.object(Path,'write_bytes',side_effect=AssertionError('sources are read-only')):
   self.assertEqual(self.bundle,inspect_multiturn(DOCS))
 def test_s50_primary_verdict_is_not_replaced_by_cluster_verdict(self):
  m=self.bundle.analysis['metrics']['S50'];self.assertFalse(m['non_inferiority']['non_inferior']);self.assertTrue(m['non_inferiority_cluster']['non_inferior'])

@unittest.skipUnless(os.environ.get('TEST_PGDATABASE'),'isolated PostgreSQL test DB required')
class MultiturnDatabase(unittest.TestCase):
 def test_existing_singleton_migration_reimport_rollback_and_empty_queries(self):
  import psycopg
  from test_import_results import make_current_run
  from src.import_results import inspect_run,import_run
  db=os.environ['TEST_PGDATABASE'];self.assertNotEqual(db,os.environ.get('PGDATABASE'))
  schema='mt_test_'+uuid.uuid4().hex
  with psycopg.connect(dbname=db,autocommit=True) as conn:
   conn.execute('CREATE SCHEMA '+schema)
   try:
    conn.execute('SET search_path TO '+schema)
    conn.execute((SQL/'001_schema.sql').read_text())
    with tempfile.TemporaryDirectory() as folder:
     root=Path(folder);run=inspect_run(make_current_run(root),root/'evalsets')
     self.assertEqual(import_run(conn,run,'singleton-fixture'),'IMPORTED')
     before=conn.execute('SELECT row_to_json(runs)::text FROM runs').fetchall()
     self.assertEqual(apply_migrations(conn,SQL),['001_schema.sql','002_multiturn.sql'])
     self.assertEqual(apply_migrations(conn,SQL),[])
     with tempfile.TemporaryDirectory() as migrations:
      modified=Path(migrations)
      for path in SQL.glob('*.sql'):(modified/path.name).write_bytes(path.read_bytes())
      path=modified/'002_multiturn.sql';path.write_text(path.read_text()+'\n-- changed applied migration\n')
      with self.assertRaisesRegex(ValueError,'Applied migration changed'):apply_migrations(conn,modified)
     self.assertEqual(conn.execute('SELECT count(*) FROM mt_metrics').fetchone()[0],0)
     dashboards=Path('/data/grafana-dashboards')
     if not dashboards.is_dir():dashboards=Path(__file__).resolve().parents[3]/'dashboard/grafana/dashboards'
     config=json.loads((dashboards/'tokenlab-multiturn.json').read_text())
     queries=[t['rawSql'].replace('${mt_namespace:sqlstring}',"'fixture'") for p in config['panels'] for t in p.get('targets',[])]
     for query in queries:
      result=conn.execute(query).fetchall()  # Empty study: actual Grafana queries, no fabricated zeros.
      if 'no_data_guard' in query:self.assertEqual(result,[(None,None)])
     b=inspect_multiturn(DOCS)
     self.assertEqual(import_multiturn(conn,b,'fixture'),'IMPORTED');self.assertEqual(import_multiturn(conn,b,'fixture'),'SKIPPED')
     for query in queries:conn.execute(query).fetchall()
     self.assertEqual(conn.execute('SELECT count(*) FROM mt_trials').fetchone()[0],7600)
     self.assertEqual(conn.execute('SELECT count(*) FROM mt_metrics').fetchone()[0],60)
     self.assertEqual(conn.execute("SELECT total_reduction_pct FROM mt_metrics WHERE domain='Wikivoyage' AND condition='R25'").fetchone()[0],66.83)
     altered=copy.deepcopy(b);altered.digest='0'*64
     with self.assertRaises(ImportConflict):import_multiturn(conn,altered,'fixture')
     broken=copy.deepcopy(b);broken.analysis['metrics']['R25']['accuracy']='invalid database number'
     with self.assertRaises(psycopg.Error):import_multiturn(conn,broken,'rollback-fixture')
     self.assertEqual(conn.execute("SELECT count(*) FROM mt_studies WHERE namespace='rollback-fixture'").fetchone()[0],0)
     self.assertEqual(conn.execute('SELECT row_to_json(runs)::text FROM runs').fetchall(),before)
   finally:conn.execute('DROP SCHEMA '+schema+' CASCADE')

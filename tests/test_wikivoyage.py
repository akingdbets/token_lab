import hashlib
import json
import socket
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import wikivoyage as w

class StructureTest(unittest.TestCase):
    def test_nested_headings_roundtrip(self):
        text='Lead [[Paris|City]] and [https://example.test hotel].\n== Get in ==\n'+'a '*40+'\n=== Rail ===\n'+'b '*40+'\n== Sleep ==\n{{listing|name=Hotel}}\n'
        chunks=w.source_chunks(text,len,70)
        w.validate_chunks(text,chunks,len)
        self.assertEqual(''.join(text[c['start']:c['end']] for c in chunks),text)
        self.assertGreater(len(chunks),3)
        self.assertTrue(any(c['over_target'] for c in chunks))
        self.assertEqual(len(w.INTERNAL_LINK.findall(text)),1)
        self.assertEqual(len(w.EXTERNAL_LINK.findall(text)),1)

    def test_literal_and_comment_headings_ignored(self):
        text='<nowiki>\n== Fake ==\n</nowiki>\n<!--\n== Hidden ==\n-->\n== Real ==\nText\n'
        self.assertEqual([h['title'] for h in w.headings(text)],['Real'])

    def test_self_closing_literal_does_not_hide_later_headings(self):
        text='<nowiki/>\n== Real ==\n<nowiki>== Literal ==</nowiki>\n== Still real ==\n'
        self.assertEqual([h['title'] for h in w.headings(text)],['Real','Still real'])

    def test_all_heading_levels_and_unicode(self):
        text='앞말\n= One =\nα\n== Two ==\nβ\n=== Three ===\nγ\n==== Four ====\nδ\n===== Five =====\nε\n====== Six ======\n끝\n'
        self.assertEqual([h['level'] for h in w.headings(text)],[1,2,3,4,5,6])
        chunks=w.source_chunks(text,len,8)
        self.assertEqual(''.join(text[c['start']:c['end']] for c in chunks).encode(),text.encode())

    def test_gap_overlap_and_corruption_rejected(self):
        text='lead\n== Topic ==\nbody'
        chunks=w.source_chunks(text,len)
        for field,value in [('start',1),('end',1),('sha256','wrong'),('tokens',999)]:
            broken=[dict(c) for c in chunks]
            broken[0][field]=value
            with self.subTest(field=field), self.assertRaises(ValueError):
                w.validate_chunks(text,broken,len)

    def test_long_unsectioned_content_is_retained(self):
        text='Long body. '*100
        chunks=w.source_chunks(text,len,10)
        self.assertEqual(len(chunks),1)
        self.assertTrue(chunks[0]['over_target'])
        self.assertEqual(chunks[0]['end'],len(text))

    def test_invalid_split_target(self):
        with self.assertRaises(ValueError):
            w.source_chunks('body',len,0)

class FetchTest(unittest.TestCase):
    def payload(self,text='== Sleep ==\n[[Paris]] {{listing|name=Hotel}}'):
        return {'query':{'pages':[{'pageid':1,'ns':0,'title':'Paris','revisions':[{
            'revid':7,'parentid':6,'timestamp':'2026-12-01T00:00:00Z',
            'sha1':hashlib.sha1(text.encode()).hexdigest(),
            'slots':{'main':{'contentmodel':'wikitext','content':text}}}]}]}}

    def response(self,payload,status=200):
        r=Mock(status_code=status,headers={})
        r.json.return_value=payload
        return r

    def test_revision_pinning_and_unmodified_source(self):
        session=Mock()
        payload=self.payload()
        session.get.return_value=self.response(payload)
        page,rev,text,_,_=w.fetch_revision(session,revision=7)
        self.assertEqual(text,payload['query']['pages'][0]['revisions'][0]['slots']['main']['content'])
        self.assertEqual(session.get.call_args.kwargs['params']['revids'],'7')
        self.assertEqual(rev['revid'],7)
        self.assertIn('User-Agent',session.get.call_args.kwargs['headers'])

    def test_rate_and_maxlag_retry(self):
        session=Mock()
        session.get.side_effect=[self.response({},429),self.response({'error':{'code':'maxlag'}}),self.response(self.payload())]
        sleep=Mock()
        self.assertEqual(w.fetch_revision(session,title='Paris',sleep=sleep)[0]['pageid'],1)
        self.assertEqual(sleep.call_count,2)

    def test_reject_missing_and_errors(self):
        for payload in [{'query':{'pages':[{'missing':True}]}},{'error':{'code':'badvalue'}}]:
            session=Mock()
            session.get.return_value=self.response(payload)
            with self.assertRaises(ValueError): w.fetch_revision(session,title='Missing')

    def test_hash_mismatch_and_wrong_revision(self):
        for mode in ['hash','revision','redirect']:
            payload=self.payload('#REDIRECT [[Paris]]' if mode=='redirect' else 'body')
            if mode=='hash': payload['query']['pages'][0]['revisions'][0]['sha1']='bad'
            session=Mock()
            session.get.return_value=self.response(payload)
            with self.subTest(mode=mode),self.assertRaises(ValueError):
                w.fetch_revision(session,revision=8 if mode=='revision' else 7)

class SnapshotTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=ROOT/'data/wikivoyage/en'
        with patch.object(socket.socket,'connect',side_effect=AssertionError('network forbidden')):
            cls.result=w.analyze(cls.root)
        cls.manifest=w.read_json(cls.root/'manifest.json')

    def test_actual_snapshot_complete_and_attributed(self):
        self.assertEqual(len(self.result['rows']),50)
        for p in self.manifest['pages']:
            self.assertTrue(p['revision_url'].endswith(str(p['revid'])))
            self.assertEqual(p['license'],w.LICENSE)
            self.assertIn('action=history',p['history_url'])
            self.assertTrue(p['collected_at'])
            self.assertTrue(p['timestamp'])
        self.assertTrue(all(r['reconstruction_verified'] for r in self.result['rows']))

    def test_committed_measurements_reproduce(self):
        self.assertEqual(self.result,w.read_json(ROOT/'docs/analysis/wikivoyage/analysis.json'))

    def test_actual_snapshot_has_links_and_headings(self):
        self.assertTrue(all(r['internal_links']>0 for r in self.result['rows']))
        self.assertTrue(all(r['headings']>0 or r['article_kind']=='extra_region_overview' for r in self.result['rows']))
        self.assertEqual(sum(r['article_kind']=='disambiguation' for r in self.result['rows']),1)

    def test_source_tampering_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/'selection.json').write_bytes((self.root/'selection.json').read_bytes())
            (root/'manifest.json').write_bytes((self.root/'manifest.json').read_bytes())
            (root/'raw').mkdir()
            p=self.manifest['pages'][0]
            (root/p['raw_path']).write_bytes(b'corrupted')
            with self.assertRaisesRegex(ValueError,'source hash mismatch'): w.analyze(root)

    def test_missing_duplicate_and_selection_change_rejected(self):
        for mode in ['missing','duplicate','selection']:
            with tempfile.TemporaryDirectory() as folder:
                root=Path(folder)
                (root/'selection.json').write_bytes((self.root/'selection.json').read_bytes())
                m=json.loads(json.dumps(self.manifest))
                if mode=='missing': m['pages'].pop()
                elif mode=='duplicate': m['pages'][1]['pageid']=m['pages'][0]['pageid']
                else: m['selection_sha256']='bad'
                w.write_json(root/'manifest.json',m)
                with self.subTest(mode=mode),self.assertRaises(ValueError): w.analyze(root)

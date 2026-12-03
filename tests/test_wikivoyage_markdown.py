import json
from pathlib import Path
import re
import socket
import sys
import tempfile
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import mwparserfromhell as mw
import wikivoyage_markdown as m
from wikivoyage import read_json,token_counter,digest
from wikivoyage_markdown_validate import validate,corpus_at

class ConversionTest(unittest.TestCase):
    def convert(self,text):
        r=m.Renderer(text,read_json(m.POLICY),token_counter())
        output=m.tidy(r.render(mw.parse(text)))
        for atom in r.atoms:
            self.assertEqual(m.normalize(text[atom['start']:atom['end']]),m.normalize(atom['text']))
            self.assertIn(m.normalize(atom['text']),m.normalize(output))
        return output,r

    def test_headings_lists_and_emphasis(self):
        output,r=self.convert("== Get in ==\n* Rail\n** Express\n# Buy a ticket\n'''Do not''' enter. ''Closed'' on Sunday.")
        self.assertIn('## Get in',output)
        self.assertIn('- Rail\n  - Express',output)
        self.assertIn('1. Buy a ticket',output)
        self.assertIn('**Do not**',output)
        self.assertIn('*Closed*',output)
        self.assertNotIn('\ufff0',output)

    def test_links_labels_destinations_and_captions(self):
        output,r=self.convert('[[Paris|the city]] [https://hotel.test/a_(b) book] [[File:Hotel.jpg|thumb|Near [[Paris]] station]]')
        self.assertIn('[the city](https://en.wikivoyage.org/wiki/Paris)',output)
        self.assertIn('https://hotel.test/a_%28b%29',output)
        self.assertIn('Near [Paris]',output)
        self.assertEqual(len(r.links),4)

    def test_core_listing_fields_and_negative_conditions(self):
        text='{{sleep|name=Harbour Inn|address=42 Bay Road|price=€50–70; not refundable|hours=09:00–18:00, closed Mondays|phone=+12345|url=https://hotel.test|lat=12.3|long=-4.5|group=family|content=No pets; children under 12 stay free.}}'
        output,r=self.convert(text)
        for value in ['Harbour Inn','42 Bay Road','€50–70; not refundable','closed Mondays','+12345','12.3','-4.5','family','No pets','under 12']:
            self.assertIn(value,output)
        self.assertIn('Website: [https://hotel.test](https://hotel.test)',output)
        self.assertNotIn('[[https',output)
        self.assertFalse(r.excluded)

    def test_display_geometry_separated_without_suppressing_names(self):
        text='{{Mapmask|-27.5,152.7|-27.6,152.8|caption=Important park}} {{Mapshape|fill=#ff0000|title=[[Park]]|description=Open dawn to dusk}}'
        output,r=self.convert(text)
        self.assertNotIn('-27.5',output)
        self.assertIn('Important park',output)
        self.assertIn('Open dawn to dusk',output)
        self.assertIn('[Park]',output)
        for item in r.excluded:
            self.assertEqual(digest(text[item['start']:item['end']].encode()),item['sha256'])

    def test_unknown_templates_preserve_values_and_flag(self):
        output,r=self.convert('{{Unfamiliar|fee=100 USD|rule=Do not swim after sunset|width=two travellers}}')
        self.assertIn('Unexpanded template Unfamiliar',output)
        self.assertIn('Do not swim after sunset',output)
        self.assertIn('width: two travellers',output)
        self.assertEqual(r.templates[0]['disposition'],'unexpanded_preserved')

    def test_table_cells_and_spans(self):
        output,r=self.convert('{| class="wikitable"\n! Service !! Fare\n|-\n| rowspan="2" | Express || €20\n|-\n| Local || €10\n|}')
        for value in ['Service','Fare','Express','€20','Local','€10','rowspan="2"']:
            self.assertIn(value,output)
        self.assertIn('| --- |',output)
        self.assertEqual(len(r.tables),1)

    def test_large_table_preserves_rows_and_paragraphs(self):
        text='{|\n! Notes\n|-\n| '+('Do not swim after sunset.\n\n'*600)+'\n|}'
        output,r=self.convert(text)
        self.assertIn('Table row 2, column 1',output)
        self.assertEqual(output.count('Do not swim after sunset.'),600)
        parts=m.rendered_intervals(output,token_counter(),2200)
        self.assertEqual(''.join(output[a:b] for a,b in parts),output)

    def test_source_and_render_partitions(self):
        text='Lead.\n\n== Eat ==\n* {{eat|name=Cafe|content=Fresh bread.\n\nNo nuts.}}\n* Other cafe\n'
        spans=m.source_intervals(text)
        self.assertEqual(''.join(text[a:b] for a,b in spans),text)
        template_start=text.index('{{')
        template_end=text.index('}}')+2
        self.assertFalse(any(template_start<a<template_end for a,b in spans))

    def test_embedded_dead_link_annotation_is_not_put_in_url(self):
        output,r=self.convert('Visit https://hotel.test/{{Dead link|date=January 2023|bot=ArchiveBot}} today.')
        self.assertIn('[https://hotel.test/](https://hotel.test/)',output)
        self.assertIn('January 2023',output)
        self.assertNotIn('https://hotel.test/{{',output)

    def test_html_attribute_and_body_offsets(self):
        text='<span title="hello">hello</span> and <b>bold</b>'
        output,r=self.convert(text)
        atom=next(a for a in r.atoms if a['text']=='hello')
        self.assertEqual(atom['start'],text.index('>hello')+1)
        self.assertIn('hello',output)

    def test_comment_and_status_remain_auditable(self):
        text='Safe before 9 pm.<!--editor-only note-->{{usablecity}}{{isPartOf|Asia}}'
        output,r=self.convert(text)
        self.assertNotIn('editor-only note',output)
        self.assertIn('Asia',output)
        self.assertEqual(len(r.excluded),2)
        self.assertIn('Safe before 9 pm.',output)

    def test_rendered_heading_context_resets_at_new_topic(self):
        text='## Transport\n\nRail information.\n\n## Safety\n\nDo not walk alone.\n'
        at=text.index('Do not')
        context=m.rendered_context([dict(level=2,title='Old topic')],text,at)
        self.assertEqual(context,[dict(level=2,title='Safety')])
        spans=m.rendered_intervals(text,token_counter(),2200)
        self.assertTrue(any(a==text.index('## Safety') for a,b in spans))
        self.assertEqual(''.join(text[a:b] for a,b in spans),text)

    def test_prompt_is_only_domain_variant(self):
        from multiturn.prompt import load_mt_prompt
        original=load_mt_prompt('v2');travel=load_mt_prompt('v2_wikivoyage')
        self.assertEqual(travel.system,original.system.replace('questions about FastAPI','questions about Wikivoyage'))
        for field in ['format','user_with_docs','user_no_docs']:self.assertEqual(getattr(original,field),getattr(travel,field))

class CorpusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(socket.socket,'connect',side_effect=AssertionError('network forbidden')):
            cls.result=validate()
        cls.manifest=read_json(m.AUDIT/'manifest.json')

    def test_actual_all_source_and_pipeline_checks(self):
        self.assertEqual(self.result['checks']['source_reconstruction'],50)
        self.assertEqual(self.result['checks']['render_reconstruction'],50)
        self.assertEqual(self.result['checks']['pipeline_pages'],self.manifest['eligible_pages'])
        self.assertEqual(self.result['checks']['negative_grounding_rejected'],1)
        self.assertTrue(all(n>0 for n in self.result['topic_retained_atoms'].values()))

    def test_every_page_length_and_policy_hash(self):
        self.assertEqual(self.manifest['oversized_pages'],0)
        for p in self.manifest['pages']:
            self.assertLessEqual(p['body_tokens'],read_json(m.POLICY)['page_soft_max_body_tokens'])
        self.assertEqual(self.manifest['policy_sha256'],digest(m.POLICY.read_bytes()))

    def test_two_quality_rejections_are_preserved_and_isolated(self):
        for doc_id,reason in [('39','extra_region_overview'),('47','disambiguation')]:
            audit=m.read_audit(m.AUDIT/(doc_id+'.json.gz'))
            self.assertFalse(audit['eligible']);self.assertIn(reason,audit['quality_reasons'])
            self.assertTrue((m.SOURCE/audit['source_record']['raw_path']).exists())
            for p in audit['pages']:
                self.assertFalse((m.DEST/p['doc_id']).exists())
                self.assertTrue((m.AUDIT/'quarantine'/p['doc_id']).exists())

    def test_committed_validation_reproduces(self):
        self.assertEqual(self.result,read_json(ROOT/'docs/analysis/wikivoyage-markdown/validation.json'))

    def test_modified_markdown_is_rejected(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/'corpus'
            shutil.copytree(m.DEST,dest)
            p=next(p for p in self.manifest['pages'] if p['eligible'])
            path=dest/p['doc_id'];path.write_text(path.read_text()+'\nINVENTED_FACT_7F5A\n')
            with self.assertRaisesRegex(ValueError,'Markdown hash mismatch'):
                validate(dest=dest)

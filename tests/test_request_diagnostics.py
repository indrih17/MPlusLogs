"""Real-response logging, fan-out suppression, redaction and append safety."""
import concurrent.futures
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.error import HTTPError, URLError
from unittest.mock import patch
from test_addon import ROOT
sys.path.insert(0,str(ROOT/'tools'))
import build_database as builder
import clipboard_companion as bridge
import request_diagnostics as diagnostics
import wcl_sync as wcl


class Response(io.BytesIO):
    status=200
    headers={'Content-Type':'application/json','X-Request-ID':'upstream-request-123'}


class RequestDiagnosticsTests(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory(prefix='.test-request-log-',dir=ROOT)
        self.addCleanup(folder.cleanup)
        self.directory=Path(folder.name)
        self.log=self.directory/'logs'/'wcl-errors.jsonl'
        self.client=bridge.Client(token_provider=lambda:'private-token',error_log_path=self.log,error_log_version='test-version')
        self.addCleanup(self.client.budget.close)
        self.entries=[dict(name=name,realm='Gordunni',server_slug='gordunni',region='eu') for name in ('Alice','Bob','Carol')]

    def response(self,data):return Response(json.dumps(data).encode('utf-8'))
    def rows(self):return [json.loads(line) for line in self.log.read_text(encoding='utf-8').splitlines()] if self.log.exists() else []
    def build(self,**kw):return builder.build(self.entries,self.directory/'cache',fetcher=self.client,**kw)

    def test_one_failed_query_not_three_propagated_errors_or_cached_repeats(self):
        data={'errors':[{'message':'Cannot query field "brokenField" on type "Character".',
                         'extensions':{'code':'GRAPHQL_VALIDATION_FAILED'},'locations':[{'line':4,'column':6}]}]}
        with patch.object(wcl,'urlopen',side_effect=lambda *a,**k:self.response(data)) as fetch:
            _,report=self.build()
            self.build()
        self.assertEqual(fetch.call_count,1)
        self.assertEqual(len(report['errors']),3)
        rows=self.rows()
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['request']['variables']['name'],'Alice')
        self.assertEqual(rows[0]['companion_version'],'test-version')
        self.assertIn('brokenField',rows[0]['errors'][0]['message'])
        self.assertEqual(rows[0]['errors'][0]['locations'],[dict(line=4,column=6)])
        self.assertIn('query_sha256',rows[0]['request'])
        self.assertEqual(rows[0]['response']['x-request-id'],'upstream-request-123')

    def test_local_damage_failures_append_one_record_per_actual_request(self):
        data={'errors':[{'message':'An internal resolver failed','path':['characterData','character','damage']}]}
        with patch.object(wcl,'urlopen',side_effect=lambda *a,**k:self.response(data)) as fetch:
            self.build(max_workers=3)
        self.assertEqual(fetch.call_count,3)
        self.assertEqual(len(self.rows()),3)
        self.assertEqual({row['request']['variables']['name'] for row in self.rows()},{'Alice','Bob','Carol'})

    def test_no_offline_quota_hidden_missing_or_local_cooldown_entries(self):
        for code in ('RATE_LIMITED','THROTTLED','CHARACTER_NOT_FOUND','FORBIDDEN'):
            data={'errors':[{'extensions':{'code':code},'path':['characterData','character','damage']}]}
            with diagnostics.request_scope(self.log),patch.object(wcl,'urlopen',return_value=self.response(data)):
                wcl.request_json(wcl.ROOT+'/api/v2/user',b'{}',{})
        for error in (URLError('offline'),TimeoutError('timeout'),HTTPError(wcl.ROOT+'/api/v2/user',429,'quota',{},None)):
            with diagnostics.request_scope(self.log),patch.object(wcl,'urlopen',side_effect=error):
                with self.assertRaises(wcl.APIError):wcl.request_json(wcl.ROOT+'/api/v2/user',b'{}',{})
        self.assertEqual(self.rows(),[])

    def test_secrets_arbitrary_extensions_and_oauth_bodies_are_not_captured(self):
        data={'errors':[{'message':'Bearer private-token; client_secret="hidden-value"; failed resolver',
                         'extensions':{'code':'INTERNAL_SERVER_ERROR','exception':{'secret':'never-include-this'}}}]}
        body=json.dumps({'query':'query { characterData { character { name } } }','variables':{'name':'Alice','access_token':'unapproved-variable'}}).encode()
        with diagnostics.request_scope(self.log),patch.object(wcl,'urlopen',return_value=self.response(data)):
            wcl.request_json(wcl.ROOT+'/api/v2/user',body,{'Authorization':'Bearer private-token'})
        content=self.log.read_text(encoding='utf-8')
        for secret in ('private-token','hidden-value','never-include-this','unapproved-variable'):
            self.assertNotIn(secret,content)
        self.assertIn('failed resolver',content)
        error=HTTPError(wcl.ROOT+'/oauth/token',500,'server',{},io.BytesIO(b'{}'))
        with diagnostics.request_scope(self.log),patch.object(wcl,'urlopen',side_effect=error):
            with self.assertRaises(wcl.APIError):
                wcl.request_json(wcl.ROOT+'/oauth/token',b'client_secret=oauth-secret&refresh_token=refresh-secret',{})
        content=self.log.read_text(encoding='utf-8')
        self.assertNotIn('oauth-secret',content)
        self.assertNotIn('refresh-secret',content)

    def test_http_500_invalid_json_and_invalid_profile_shapes_are_logged(self):
        failures=[HTTPError(wcl.ROOT+'/api/v2/user',500,'server',{},io.BytesIO(b'{}'))]
        with diagnostics.request_scope(self.log),patch.object(wcl,'urlopen',side_effect=failures):
            with self.assertRaises(wcl.APIError):wcl.request_json(wcl.ROOT+'/api/v2/user',b'{}',{})
        with diagnostics.request_scope(self.log),patch.object(wcl,'urlopen',return_value=Response(b'<html>bad gateway</html>')):
            with self.assertRaises(wcl.APIError):wcl.request_json(wcl.ROOT+'/api/v2/user',b'{}',{})
        with patch.object(wcl,'urlopen',return_value=self.response({'data':{}})):
            self.build()
        self.assertEqual([r['errors'][0]['category'] for r in self.rows()],['http_error','invalid_json','invalid_response_shape'])

    def test_concurrent_append_and_rotation_remain_valid_json_lines(self):
        data={'errors':[{'message':'resolver failed','path':['characterData','character','damage']}]}
        def record(_):
            with diagnostics.request_scope(self.log):
                diagnostics.note_response(wcl.ROOT+'/api/v2/user',b'{}',{},data)
        with patch.object(diagnostics,'MAX_BYTES',1800),patch.object(diagnostics,'BACKUPS',20):
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(record,range(16)))
        rows=[]
        for file in self.log.parent.glob('wcl-errors.jsonl*'):
            rows.extend(json.loads(line) for line in file.read_text(encoding='utf-8').splitlines())
        self.assertEqual(len(rows),16)
        self.assertEqual(len({row['id'] for row in rows}),16)

    def test_unwritable_log_does_not_replace_upstream_error(self):
        self.log.parent.mkdir(parents=True)
        self.log.mkdir()
        data={'errors':[{'path':['characterData','character','damage']}]}
        with patch.object(wcl,'urlopen',return_value=self.response(data)):
            with self.assertRaises(wcl.APIError) as caught:self.client(builder.arguments(self.entries[0]))
        self.assertEqual(caught.exception.code,'retry')

    def test_schema_field_named_rate_limit_is_not_mistaken_for_exhausted_quota(self):
        data={'errors':[{'message':'Cannot query field "rateLimitData" on type "Query".',
                         'extensions':{'code':'GRAPHQL_VALIDATION_FAILED'}}]}
        with patch.object(wcl,'urlopen',return_value=self.response(data)):
            self.build()
        self.assertEqual(len(self.rows()),1)

    def test_response_keys_and_values_are_redacted_in_diagnostic_snapshot(self):
        data={'private-token':'private-token','data':{'access_token':'unknown-response-token'},
              'errors':[{'message':'Resolver failed','path':['characterData','character','damage']}]}
        with diagnostics.request_scope(self.log),patch.object(wcl,'urlopen',return_value=self.response(data)):
            wcl.request_json(wcl.ROOT+'/api/v2/user',b'{}',{'Authorization':'Bearer private-token'})
        content=self.log.read_text(encoding='utf-8')
        self.assertNotIn('private-token',content)
        self.assertNotIn('unknown-response-token',content)
        self.assertIn('body_preview',content)

    def test_hidden_lookup_alias_is_not_logged(self):
        data={'errors':[{'path':['characterData','c0','damage'],'extensions':{'code':'FORBIDDEN'}}]}
        with diagnostics.request_scope(self.log),patch.object(wcl,'urlopen',return_value=self.response(data)):
            wcl.request_json(wcl.ROOT+'/api/v2/user',b'{}',{})
        self.assertEqual(self.rows(),[])

    def test_fresh_malformed_metadata_response_is_logged_once(self):
        with patch.object(wcl,'urlopen',return_value=self.response([])):
            with self.assertRaises(wcl.APIError):self.client.query_metadata('query { characterData { character { id } } }')
        self.assertEqual(len(self.rows()),1)
        self.assertEqual(self.rows()[0]['stage'],'realm_lookup')


if __name__=='__main__':unittest.main()

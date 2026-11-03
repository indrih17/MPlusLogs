"""Local transient errors return immediately; another fetch requires user action."""
import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from test_addon import ROOT, api_fixture
sys.path.insert(0, str(ROOT / 'tools'))
import build_database as builder
import clipboard_companion as bridge
import wcl_sync as wcl


class ManualGraphQLRetryTests(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory(prefix='.test-manual-retry-',dir=ROOT)
        self.addCleanup(folder.cleanup)
        self.cache=Path(folder.name)
        self.now=1000
        self.entry=dict(name='Alice',realm='Gordunni',server_slug='gordunni',region='eu')
        self.client=bridge.Client(token_provider=lambda:'test-token')
        self.client.budget.clock=lambda:self.now
        self.addCleanup(self.client.budget.close)
        self.sleep=self.enterContext(patch.object(bridge.time,'sleep'))

    def build(self):
        return builder.build([self.entry],self.cache,fetcher=self.client,now=self.now)

    def test_transient_failure_returns_without_sleep_or_automatic_retry(self):
        error={'errors':[{'path':['characterData','character','damage']}]}
        raw=copy.deepcopy(api_fixture())
        raw['data']['characterData']['character']['name']='Alice'
        with patch.object(wcl,'request_json',side_effect=[error,raw]) as request:
            profiles,report=self.build()
            self.assertEqual(profiles,[])
            self.assertEqual(report['errors'][0]['error_code'],'retry')
            self.assertEqual(report['errors'][0]['retry_at'],1015)
            self.assertEqual(request.call_count,1)
            self.sleep.assert_not_called()
            # An early manual click reuses the failure without another API call.
            self.now=1014
            self.build()
            self.assertEqual(request.call_count,1)
            # Only a new manual request after the deadline fetches again.
            self.now=1015
            profiles,report=self.build()
            self.assertEqual(len(profiles),1,report['errors'])
            self.assertEqual(request.call_count,2)
        self.assertNotIn('refresh_error',builder.read_cache(builder.cache_path(self.cache,self.entry)))


if __name__=='__main__':unittest.main()

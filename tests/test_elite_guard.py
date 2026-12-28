import unittest
from scripts.elite_guard import decide


class GuardTests(unittest.TestCase):
    def test_guard(self):
        report=dict(checked=9900,jobs={'elite_publish':dict(id=100,status='failure')})
        job=dict(status='completed',conclusion='failure',head_branch='main',run_attempt=1,
                 path='.github/workflows/elite_publish.yml',id=100,event='workflow_run',
                 updated_at='1970-01-01T02:30:00Z')
        runs={'elite_publish':job}
        self.assertEqual(decide(report,runs,10000),100)
        for key,value in [('run_attempt',2),('id',101),('head_branch','fork'),('event','pull_request'),
                          ('status','queued'),('conclusion','success'),('conclusion','cancelled'),('path','other')]:
            self.assertIsNone(decide(report,{'elite_publish':{**job,key:value}},10000))
        self.assertIsNone(decide(report,dict(runs,elite_monthly={'status':'in_progress'}),10000))
        self.assertIsNone(decide(report,runs,20000))

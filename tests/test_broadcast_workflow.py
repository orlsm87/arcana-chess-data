from pathlib import Path
import re
import unittest


class BroadcastWorkflowTests(unittest.TestCase):
    def test_deploy_matches_unique_batch_upload(self):
        workflow = Path('.github/workflows/lichess_broadcasts.yml').read_text()
        upload = workflow.split('uses: actions/upload-pages-artifact@')[1]
        config, deploy = upload.split('uses: actions/deploy-pages@')
        name = re.search(r'^ +name: (.+)$', config, re.M).group(1)
        self.assertIn('matrix.batch', name)
        self.assertIn('github.run_attempt', name)
        self.assertIn('artifact_name: ' + name, deploy)
        self.assertIn('fail-fast: false', workflow)
        self.assertIn('max-parallel: 1', workflow)

"""Cross-check Hostinger's public observation against GitHub before a single retry."""
from datetime import datetime, timezone
import json
import subprocess
import time
import urllib.request

URL = 'https://wivent.mx/apps/arcanachess/estado/status.json'
WORKFLOWS = ('elite_monthly','elite_publish')


def decide(observation, runs, now):
    if not 0 <= now - observation['checked'] <= 6300:
        return None
    if any(run['status'] != 'completed' for run in runs.values()):
        return None
    for name in WORKFLOWS:
        run = runs.get(name)
        if not run or run['conclusion'] != 'failure':
            continue
        signal = observation['jobs'].get(name,{})
        updated = datetime.fromisoformat(run['updated_at'].replace('Z','+00:00')).timestamp()
        if (signal.get('id') == run['id'] and signal.get('status') == 'failure'
                and run['head_branch']=='main' and run['run_attempt']==1
                and run['event'] in ('schedule','workflow_dispatch','workflow_run')
                and run['path']==f'.github/workflows/{name}.yml'
                and 600 <= now-updated <= 86400):
            return int(run['id'])
    return None


def main():
    with urllib.request.urlopen(URL,timeout=20) as response:
        signal = json.loads(response.read(16384))
    runs = {}
    for name in WORKFLOWS:
        result = json.loads(subprocess.check_output(['gh','api',
            f'repos/{{owner}}/{{repo}}/actions/workflows/{name}.yml/runs?branch=main&per_page=1']))
        if result['workflow_runs']:
            runs[name] = result['workflow_runs'][0]
    target = decide(signal, runs, time.time())
    if target:
        print('Retrying GitHub-confirmed failure',target)
        subprocess.run(['gh','run','rerun',str(target),'--failed'],check=True)
    else:
        print('No eligible failure at',datetime.now(timezone.utc))


if __name__=='__main__':
    main()

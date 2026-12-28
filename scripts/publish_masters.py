"""Publish the verified November Masters pilot as a non-latest GitHub release."""
import json
from pathlib import Path
import subprocess
import sys
from scripts.masters_build import PREFIX, audit
from scripts.verify_elite import require, verify_file
from src.elite import SHA, SIZE, GAMES, URL, LICENSE

TAG = 'elite-masters-2026-11'
REPO = 'orlsm87/arcana-chess-data'


def publish(folder):
    source = json.loads((folder/'source.json').read_text())
    require((source['sha256'],source['bytes'],source['stats']['raw']) == (SHA,SIZE,GAMES), 'Input mismatch')
    catalog = dict(source='lichess_elite_masters', month='2026-11', origin=URL,
                   source_sha256=SHA, license='CC0-1.0', license_url=LICENSE, editions={})
    files = []
    for key,suffix in [('all',''),('study','_180s')]:
        name = PREFIX+suffix
        db, packed, bundle = [folder/(name+ext) for ext in ['.db','.db.zst','.pgn.zip']]
        report = json.loads((folder/(name+'.json')).read_text())
        require(report['source_sha256']==SHA and report['stats']['raw']==source['stats']['both'], 'Selection')
        for path in [db,packed,bundle]:
            verify_file(path,report)
        fresh = audit(db,bundle,report['stats'],bool(suffix))
        require(fresh['pairs']==report['pairs'] and sum(fresh['pairs'].values())==report['included'], 'Audit')
        files.extend([packed,bundle])
        catalog['editions'][key] = report
    notes = ('Lichess standard rated · November 2026 · CC0 1.0\n'+URL+'\n'+LICENSE+
             '\nBoth players have FIDE or national player titles in the export. No rating floor. '
             'Files marked _180s are a subset with at least 180 estimated seconds per player and 20 plies. '
             'Choose one edition to avoid duplicates.')
    cmd = ['gh','release']
    if subprocess.run(cmd+['view',TAG,'-R',REPO],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:
        subprocess.run(cmd+['create',TAG,'-R',REPO,'--draft','--latest=false','--title',
                            'Arcana Elite Masters · 2026-11','--notes',notes,*files],check=True)
    def remote():
        return json.loads(subprocess.check_output(cmd+['view',TAG,'-R',REPO,'--json','assets,isDraft']))
    release = remote()
    for file in files:
        asset = next(x for x in release['assets'] if x['name']==file.name)
        item = catalog['editions']['study' if '_180s.' in file.name else 'all']['files'][file.name]
        require(asset['size']==item['bytes'] and asset['digest']=='sha256:'+item['sha256'], 'GitHub checksum')
        item['download_url'] = f'https://github.com/{REPO}/releases/download/{TAG}/{file.name}'
    if release['isDraft']:
        subprocess.run(cmd+['edit',TAG,'-R',REPO,'--draft=false','--latest=false'],check=True)
    require(not remote()['isDraft'], 'Draft')
    Path('web/masters.json').write_text(json.dumps(catalog,indent=2,sort_keys=True)+'\n')


if __name__ == '__main__':
    publish(Path(sys.argv[1]))

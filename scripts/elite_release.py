"""Build all three editions, then publish one audited, non-latest release per month."""
import json
from pathlib import Path
import subprocess

from scripts.elite_month import Month, discover
from scripts.masters_build import package
from scripts.verify_elite import audit, require, verify_file
from src.elite import LICENSE, build, SHA, GAMES, SIZE
from src.api.generate_manifest import calculate_sha256

REPO = 'orlsm87/arcana-chess-data'
EDITIONS = {'elite':'arcana_lichess_elite_{}', 'all':'arcana_elite_masters_{}',
            'study':'arcana_elite_masters_{}_180s'}


def prepare(folder, source):
    data = json.loads((folder/'source.json').read_text())
    require(Month(**data['source']) == source and
            (data['sha256'], data['bytes'], data['stats']['raw']) ==
            (source.sha256, source.size, source.games), 'Unexpected month or source')
    high = folder/'trabajo'/'elite.pgn.zst'
    with high.open('rb') as stream:
        elite = build(stream, folder, data['elite_sha256'], data['stats']['candidate'],
                      high.stat().st_size, month=source.month, origin=source.url, selection=data)
    audit(folder, source.month, source.sha256, source.size, source.games)
    db = folder/(EDITIONS['elite'].format(source.month)+'.db')
    verify_file(db, elite)
    editions = {'elite':elite}
    for key in ('all','study'):
        editions[key] = package(folder, key=='study', db, month=source.month, checksum=source.sha256,
                                size=source.size, games=source.games, origin=source.url)
    require(0 < editions['study']['included'] <= editions['all']['included'], 'Invalid subset')
    require(editions['study']['checks'].get('overlap',0) ==
            editions['all']['checks'].get('overlap',0), 'Inconsistent overlap')
    if source.month == '2026-11':
        require((source.sha256,source.size,source.games)==(SHA,SIZE,GAMES), 'Unexpected pilot')
        require([v['included'] for v in editions.values()] == [302822,60953,18058], 'Pilot counts')
        require(elite['files']['arcana_lichess_elite_2026-11.pgn']['sha256'] ==
                'da0a88edf08f3fdf1f8477e1d3118a80eaba7c2a1d07fa1f99704a3f2782681f', 'Pilot PGN')
        previous = json.loads(Path('web/masters.json').read_text())
        if previous['month'] == source.month:
            for key in ('all','study'):
                name = EDITIONS[key].format(source.month)+'.pgn'
                require(editions[key]['files'][name] == previous['editions'][key]['files'][name], name)
    return dict(month=source.month, origin=source.url, source_sha256=source.sha256,
                source_bytes=source.size, source_games=source.games, license='CC0-1.0',
                license_url=LICENSE, editions=editions)


def assets(entry):
    for key, pattern in EDITIONS.items():
        for ext in ('.db.zst','.pgn.zip'):
            name = pattern.format(entry['month'])+ext
            yield name, entry['editions'][key]['files'][name]


def check_remote(entry, remote, tag):
    actual = {a['name']:a for a in remote['assets']}
    for name, file in assets(entry):
        require(actual[name]['size'] == file['bytes'] and
                actual[name]['digest'] == 'sha256:'+file['sha256'], 'Invalid GitHub asset '+name)
        file['download_url'] = f'https://github.com/{REPO}/releases/download/{tag}/{name}'


def release(folder, entry):
    month = entry['month']
    tag = 'elite-'+month
    cmd = ['gh','release']
    def view():
        return json.loads(subprocess.check_output(cmd+['view',tag,'--json','assets,isDraft']))
    notes = ('Lichess standard rated · CC0 1.0\n'+entry['origin']+'\n'+LICENSE+
             '\nElite 2400+ · both ratings ≥2400, 180s+, 20 plies. '
             'Masters · two titled players, all speeds. Masters _180s · 180s+, 20 plies. '
             'Collections overlap. Choose one format per selection.')
    path = folder/'catalog.json'
    path.write_text(json.dumps(entry,sort_keys=True)+'\n')
    files = [folder/name for name,_ in assets(entry)] + [path]
    if subprocess.run(cmd+['view',tag],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:
        subprocess.run(cmd+['create',tag,'--draft','--latest=false','--title',
                            'Arcana Elite & Elite Masters · '+month,'--notes',notes],check=True)
    remote = view()
    if remote['isDraft']:
        subprocess.run(cmd+['upload',tag,'--clobber',*files],check=True)
        remote = view()
        check_remote(entry, remote, tag)
        require(any(a['name']==path.name and a['digest']=='sha256:'+calculate_sha256(str(path))
                    for a in remote['assets']), 'Invalid release metadata')
        subprocess.run(cmd+['edit',tag,'--draft=false','--latest=false'],check=True)
        remote = view()
    else:
        # A previous attempt published successfully but the Git push failed.
        stored = json.loads(subprocess.check_output(cmd+['download',tag,'-p','catalog.json','-O','-']))
        require(stored['source_sha256']==entry['source_sha256'] and stored['month']==month, 'Release conflict')
        for key, pattern in EDITIONS.items():
            name = pattern.format(month)+'.pgn'
            require(stored['editions'][key]['files'][name]==entry['editions'][key]['files'][name],name)
        entry = stored
    require(not remote['isDraft'], 'Draft')
    check_remote(entry, remote, tag)
    return entry


def record(web, entry):
    path = web/'elite.json'
    catalog = json.loads(path.read_text()) if path.exists() else dict(source='lichess_elite',months={})
    months = catalog['months']
    require(entry['month'] not in months, 'Already published')
    months[entry['month']] = entry
    catalog['latest'] = max(months)
    latest = months[catalog['latest']]
    masters = dict(latest, source='lichess_elite_masters',
                   editions={k:latest['editions'][k] for k in ('all','study')})
    for file, obj in [(path,catalog),(web/'masters.json',masters)]:
        file.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')


if __name__ == '__main__':
    folder = Path('dist/month')
    current = discover()
    if current:
        record(Path('web'), release(folder, prepare(folder, current)))
    else:
        print('Already published')

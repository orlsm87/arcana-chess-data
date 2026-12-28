<?php
declare(strict_types=1);
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
const REPO = 'orlsm87/arcana-chess-data';

function requestData(string $url): string {
    $c = curl_init($url);
    curl_setopt_array($c, [CURLOPT_RETURNTRANSFER=>true, CURLOPT_CONNECTTIMEOUT=>5,
        CURLOPT_TIMEOUT=>15, CURLOPT_FAILONERROR=>true, CURLOPT_ENCODING=>'',
        CURLOPT_USERAGENT=>'Arcana-Status/1.0', CURLOPT_HTTPHEADER=>['Cache-Control: no-cache']]);
    $body = curl_exec($c);
    if ($body === false || curl_getinfo($c,CURLINFO_HTTP_CODE)!==200)
        throw new RuntimeException('Unavailable '.parse_url($url,PHP_URL_HOST).' '.curl_getinfo($c,CURLINFO_HTTP_CODE));
    return $body;
}
function decoded(string $url): array {
    return json_decode(requestData($url),true,64,JSON_THROW_ON_ERROR);
}
function catalog(string $name): array {
    return decoded('https://raw.githubusercontent.com/'.REPO.'/main/web/'.$name.'.json');
}
function job(string $name): array {
    $response=decoded('https://api.github.com/repos/'.REPO.'/actions/workflows/'.$name.'.yml/runs?branch=main&per_page=1');
    $run=$response['workflow_runs'][0] ?? null;
    if (!$run) return ['status'=>'waiting'];
    return ['status'=>$run['conclusion'] ?? $run['status'],'id'=>(int)$run['id'],'updated'=>$run['updated_at']];
}
function snapshot(): array {
    $elite=catalog('elite');
    $masters=isset($elite['latest']) ? $elite['months'][$elite['latest']] : catalog('masters');
    $twic=catalog('manifest');
    $broadcast=catalog('broadcasts');
    $result=['checked'=>time(),'collections'=>[
        'elite'=>[$masters['editions']['elite']['included'] ?? null, $elite['latest'] ?? null],
        'all'=>[$masters['editions']['all']['included'],$masters['month']],
        'study'=>[$masters['editions']['study']['included'],$masters['month']],
        'broadcast'=>[$broadcast['total_games'],$broadcast['latest']],
        'twic'=>[$twic['total_games'],'#'.$twic['latest_issue']]]];
    foreach ($result['collections'] as $key=>[$n,$label]) {
        if ($key==='elite' && $n===null && !$label) continue;
        if (!is_int($n) || $n<1 || !$label) throw new RuntimeException('Invalid catalog '.$key);
    }
    foreach (['elite_monthly','elite_publish','lichess_broadcasts','broadcast_master','twic_weekly_sync'] as $workflow) {
        try { $result['jobs'][$workflow]=job($workflow); }
        catch(Throwable $e) { $result['jobs'][$workflow]=['status'=>'unknown']; echo $e->getMessage(),PHP_EOL; }
    }
    return $result;
}
$path=__DIR__.'/status.json';
$lock=fopen(__DIR__.'/sync.lock','c');
if (!$lock || !flock($lock, LOCK_EX|LOCK_NB)) exit;
if (is_file($path) && time()-filemtime($path)<2990) exit;
try {
    $json=json_encode(snapshot(),JSON_THROW_ON_ERROR|JSON_UNESCAPED_SLASHES)."\n";
    if (file_put_contents($path.'.tmp',$json)!==strlen($json) || !rename($path.'.tmp',$path))
        throw new RuntimeException('Cannot update snapshot');
    echo 'OK ',gmdate('c'),PHP_EOL;
} catch(Throwable $e) { fwrite(STDERR,$e->getMessage().PHP_EOL); exit(1); }

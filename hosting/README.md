# Estado de Arcana Chess Data

[Panel bilingüe](https://wivent.mx/apps/arcanachess/estado/) · [Estado JSON](https://wivent.mx/apps/arcanachess/estado/status.json)

Hostinger ejecuta `estado/sync.php` con PHP CLI y cURL cada cinco minutos. Un bloqueo local evita solapamientos y el archivo de estado limita los accesos a GitHub a uno cada 50 minutos aproximadamente. El servidor lee catálogos y ejecuciones públicas. Solo reemplaza el archivo tras validar los catálogos. Si falla la API de ejecuciones aparece «Sin datos». El panel señala lecturas de más de 105 minutos.

Cada tres horas GitHub compara ese informe con las últimas ejecuciones de Elite y Masters en main. Solo reintenta una vez un fallo confirmado de entre 10 minutos y 24 horas si ninguno de los dos procesos sigue activo. Un estado ausente, vencido o discrepante no autoriza reintentos. Una cancelación o un tiempo agotado requieren la próxima comprobación mensual o intervención. TWIC y Broadcasts son de solo lectura para este supervisor.

El calendario mensual de GitHub sigue funcionando si el sitio está caído. La página es pública y no incorpora controles de escritura, tokens ni datos privados. El proceso se puede probar en una carpeta temporal con una copia de sync.php y PHP CLI.

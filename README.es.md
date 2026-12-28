# Forgia: hosting gestionado para Odoo

[Italiano](README.it.md) · [English](README.md) · **Español** · [Français](README.fr.md)

**Versión actual: 1.2.0** · [Novedades](CHANGELOG.es.md) · [Releases](https://github.com/Forgiash/Forgia/releases)

Backend de una plataforma al estilo de Odoo.sh / EasyInstance: crea instancias de Odoo en
contenedores Docker, las conecta a un repositorio de GitHub, las reconstruye en cada push, gestiona
producción, staging y desarrollo, y se ocupa de las copias de seguridad y las restauraciones.

Forgia es una alternativa autoalojada a Odoo.sh: funciona en tu propio servidor o NAS, con tus
propias copias de seguridad y tus propios datos.

## Forgia y Odoo.sh comparados

| Aspecto | Odoo.sh | Forgia | Diferencias principales (ventajas / inconvenientes) |
|---|---|---|---|
| Infraestructura y datos | Nube gestionada por Odoo en centros de datos de Google Cloud (Europa: Bélgica). La región se elige al crear el proyecto y no se puede cambiar. | Tu propio servidor con Docker: VPS Linux, NAS Synology (x86_64 o arm64) o máquina local. | **Ventaja de Forgia:** control total y soberanía de los datos, tú eliges dónde están. **Inconveniente de Forgia:** el mantenimiento del servidor, la red, el dominio y el sistema operativo corre de tu cuenta. |
| Modelo de coste | Dos partes: licencia de Odoo Enterprise (plan Custom, por usuario y mes) más el hosting de Odoo.sh según el uso: workers, GB de almacenamiento, entornos de staging adicionales, servidor dedicado opcional. | Sin cuota de hosting, nada por worker ni por staging: pagas el servidor que tienes o alquilas, más una segunda VPS si quieres la reserva, y pones el tiempo para gestionarlo. La licencia de Odoo por usuario sigue siendo necesaria para Enterprise; Community no necesita licencia. | **Ventaja de Forgia:** coste de hosting fijo y previsible, staging y workers sin coste adicional. **Inconveniente de Forgia:** el tiempo de gestión corre de tu cuenta. **Igual:** la licencia Enterprise por usuario se paga en ambos casos. |
| Copias de seguridad: ubicación y duración | Producción: diarias, se conservan 7 diarias, 4 semanales y 3 mensuales (hasta 3 meses), en 3 servidores de copia en lugares distintos; las mensuales solo a través del soporte. Copia automática "Update" cuando un merge sube la versión de un módulo o cambia las dependencias de Python. Las copias manuales (producción y staging) duran 3 días, como máximo 5 al día. Staging solo manuales, desarrollo nunca. | Locales (/srv/forgia/backups/) más copias externas opcionales en tantos destinos como quieras, SFTP/NAS o S3 incluso mezclados (cada copia va a todos los activos; si uno no responde, los demás la reciben igualmente). Programadas (cada 6 h, 12 h, día o semana; producción y, si quieres, staging) y previas a cada build de producción, con conservación por proyecto (14 días por defecto) aplicada también en cada destino externo. Las copias manuales no se borran nunca, ni en local ni fuera. Las copias previas a un cambio de nombre no se borran nunca en local, pero fuera siguen la conservación. Al eliminar un proyecto, los archivos de copia quedan en el servidor (salvo que marques "Eliminar también las copias de seguridad") y las copias externas no se tocan, pero salen de la consola: recupéralos a mano o elimínalos en Sistema › Limpieza. | **Ventaja de Forgia:** las copias manuales no caducan nunca, tampoco fuera; frecuencia y conservación a tu elección; copias automáticas de staging; copias en tu propio almacenamiento y en varios destinos a la vez; importación directa de los zip de Odoo.sh. **Inconveniente de Forgia:** la redundancia geográfica la configuras tú (destinos externos); no hay copia inmutable de terceros. |
| Actualizaciones del núcleo de Odoo y lista de cambios | Automáticas cada semana en odoo, enterprise y themes (más ejecuciones extra para correcciones de seguridad urgentes), producción incluida. Una rama de desarrollo puede fijar una revisión, que caduca a los 3 meses. Sin lista de cambios. | Por versión de Odoo: manual, diaria o semanal (desactivada por defecto). Eliges si actualizar Enterprise y/o la imagen Community y qué reconstruir: nada, desarrollo, o desarrollo y staging. Producción no se reconstruye nunca automáticamente. Ventana "Qué ha cambiado" con los nuevos commits agrupados en Seguridad, Correcciones de errores, Mejoras y Otros cambios, con los importantes señalados. | **Ventaja de Forgia:** decides cuándo ponerte al día y ves qué cambia antes de reconstruir producción. **Inconveniente de Forgia:** las correcciones de seguridad llegan solo cuando programas o ejecutas la actualización. |
| Documentación y ayuda en la aplicación | Documentación y FAQ en odoo.com / odoo.sh. | Botón ? junto a las funciones y en cada página de la consola: abre el manual PDF en la página de esa función, en italiano, inglés, español o francés. | **Ventaja de Forgia:** ayuda contextual integrada en el idioma de la consola. |
| Idioma de la interfaz | Inglés. | Consola en italiano, inglés, español y francés, elegido en el menú de arriba (la primera vez, el idioma del navegador). | **Ventaja de Forgia:** interfaz y manual en cuatro idiomas. |
| Módulos Enterprise | Fuentes Enterprise proporcionadas y actualizadas por la plataforma; la licencia no está incluida en el precio del hosting (hace falta una suscripción de Odoo). | Se descargan de GitHub (odoo/enterprise) con el token de GitHub de un proyecto que tenga acceso al repositorio. | **Ventaja de Odoo.sh:** sin configuración. **Inconveniente de Forgia:** necesita acceso al repositorio Enterprise y un token. **Igual:** en ambos casos hace falta una suscripción de Odoo. |
| Alta disponibilidad (HA) | Replicación del almacenamiento en tiempo real, copias en 3 servidores, supervisión 24/7, servidores gestionados y migrados por Odoo. No es un clúster activo-activo declarado. | Servidor de reserva opcional en un segundo VPS: réplica en streaming de la base de datos, copia de los archivos cada pocos minutos, botón **Promover** en la consola. Sin reserva: un solo servidor y un solo PostgreSQL compartido por todas las instancias. | **Igual:** copia de los datos en otro centro de datos, si conectas una reserva. **Ventaja de Odoo.sh:** conmutación gestionada y supervisión 24/7. **Inconveniente de Forgia:** la promoción y el cambio de DNS los haces tú. |
| Entornos y despliegue | Producción, staging (neutralizado, con mail catcher) y desarrollo (datos de demostración y tests), actualizados en cada push a GitHub. El staging que supera el incluido se paga; las bases de datos de staging se borran al cabo de un mes, las de desarrollo al cabo de unos 3 días. | Producción, staging neutralizado (sin acciones programadas ni pagos reales) y desarrollo (datos de demostración, tests opcionales), actualizados en cada push mediante un webhook de GitHub firmado (HMAC SHA-256). Mail catcher (Mailpit) en staging y desarrollo: los correos se leen en la pestaña Email de la rama, con las reglas del rol. Staging gratuito y sin límite de número (cuentan la RAM y el disco del servidor); las bases de datos no se borran nunca automáticamente. Cada branch de desarrollo elige qué módulos instalar (todos los del repositorio o una lista), si ejecutar los tests y con qué test tags. Un branch de desarrollo puede usar otra versión de Odoo (para preparar una migración) y fijar la revisión de Odoo durante 3 meses. Cada branch puede responder también en dominios tuyos, con certificado de Let's Encrypt automático (Forgia necesita los puertos 80 y 443). | **Igual:** flujo por ramas, merge a producción, neutralización y mail catcher. **Ventaja de Forgia:** staging sin coste adicional, mientras alcancen la RAM y el disco, y bases de datos persistentes. |
| Acceso y seguridad | Solo cuenta de GitHub (con su verificación en dos pasos); SSH a las builds con una clave personal. | Usuario y contraseña locales con verificación en dos pasos (TOTP), inicio de sesión con GitHub opcional, token de emergencia (también para scripts). El botón Abrir entra en Odoo como administrador de la base de datos, como Connect en Odoo.sh, según el rol y en el registro; Abrir como… entra como cualquier otro usuario de la base de datos (Connect as). | **Ventaja de Forgia:** los colaboradores no necesitan una cuenta de GitHub. |
| Herramientas de desarrollo | Web shell interactivo (varias pestañas), SSH, editor en línea (IDE), profiler, mail catcher, logs en directo (odoo, install, update, consultas lentas, webshell, editor), pestaña Upgrade. | SSH al servidor (VPS o NAS) con acceso root: desde ahí `docker exec -it` da un shell interactivo en cualquier contenedor y `psql` en todas las bases de datos. En la consola: shell del contenedor, un comando no interactivo cada vez (psql ya configurado), dentro de los límites del rol y con cada comando registrado; SSH para cada colaborador con su propia clave y los permisos del rol, con los comandos de Odoo listos (`odoo-shell`, `odoo-update`, `odoo-restart`…) y cada sesión registrada; logs de build y del servidor, que se copian al portapapeles con un clic; explorador de bases de datos para los Administradores de Forgia (Adminer o pgAdmin, elegido en la instalación); descarga de copias; log de consultas lentas por branch con umbral, búsqueda y resumen; profiler con flame graph y funciones más pesadas, también en producción; editor online JupyterLab en los branches de desarrollo y de staging (código editable, terminal interactivo con git, notebooks con la shell de Odoo) y botón Reiniciar Odoo; prueba de la migración a una versión nueva con el servicio de Odoo (upgrade.odoo.com) en un branch de desarrollo, con informe descargable, y después el paso guiado de la producción a la nueva versión (sitio parado, migración repetida con los datos más recientes, vuelta atrás automática si algo falla). | **Ventaja de Forgia:** acceso root completo al servidor, explorador web de bases de datos. **Ventaja de Odoo.sh:** editor en línea también en producción (con el código de solo lectura), shell web interactivo multipestaña. **A tener en cuenta:** en Forgia todavía no se ha probado en vivo una migración completa con el servicio de Odoo. |
| Auditoría, supervisión y API | Registro de auditoría para los Admin del proyecto y log del webshell; Monitor con memoria, CPU, almacenamiento, peticiones HTTP, tiempos de respuesta y correo (datos antiguos agregados). API: solo la XML-RPC de Odoo, sin API de la plataforma; PostgreSQL externo de solo lectura solo en hosting dedicado. | Registro de actividad (inicios de sesión e intentos fallidos, cada comando del shell, builds, copias, usuarios, sistema) conservado 1 año. CPU y memoria por rama y por servidor, peticiones, errores y tiempos de respuesta por rama: por minuto durante 35 días, por hora durante 400 días. API REST completa de la plataforma más WebSocket (logs de build y shell). | **Ventaja de Forgia:** API de la plataforma para scripts y automatización, historial de métricas más largo, registro de cada comando. **Inconveniente de Forgia:** sin gráfico de correos. |
| Avisos | Correos a los Admin del proyecto (por ejemplo una revisión que caduca o un cambio de IP). | Correos desde tu propio servidor SMTP cuando falla una build, una copia de seguridad, una copia externa o una actualización de Odoo, cuando un sitio no responde, el disco se llena o un certificado está a punto de caducar; eventos, destinatarios e idioma a elegir (Sistema › Notificaciones). | **A favor de Forgia:** avisos de copias de seguridad, builds, sitios y disco. |
| Ayuda sobre la plataforma | Documentación en línea en odoo.com para consultar. | **Asistente del manual** en la consola: preguntas en lenguaje natural, respuestas sacadas solo del manual de Forgia en el idioma de la consola, con las secciones citadas que abren el PDF en la página correcta. El modelo lo eliges tú: API nativas de Claude, ChatGPT, Gemini y DeepSeek, agregadores como OpenRouter y OpenCode Zen/Go, modelos gratuitos o cualquier servicio compatible con OpenAI, incluso un Ollama en casa (Sistema › Asistente). | **A favor de Forgia:** respuestas inmediatas sobre cómo funciona la plataforma. **En contra de Forgia:** hace falta la clave de un proveedor de modelos, normalmente de pago por uso (los modelos gratuitos tienen límites de uso). |
| Roles y permisos | Admin, Tester, Developer por proyecto; solo los Admin ven los ajustes y la auditoría. | Los mismos roles con los mismos límites por etapa, más el Administrador de Forgia, que gestiona el servidor, todos los proyectos y los usuarios. | **Ventaja de Forgia:** nivel de administración global y gestión central de usuarios. |
| Acceso público y enlaces de demostración | Ajuste Allow public access: la página de builds pasa a ser pública y los visitantes pueden abrir los builds de desarrollo con sus logs, shell y correos. De producción y staging solo ven el estado. | Enlace público para los clientes en desarrollo y staging: abre Odoo como el usuario de la base de datos que elijas, con caducidad (de 1 a 90 días o ninguna), límite de aperturas y cada acceso en el registro. Producción nunca tiene enlace público y los logs de los builds siguen siendo privados. | **Depende:** son funciones distintas. Odoo.sh abre los builds de desarrollo a quien quiera examinarlos; Forgia da al cliente un acceso controlado a Odoo. |
| Ciclo de vida de las versiones de Odoo | Correcciones de seguridad durante unos 3 años (soporte estándar). Pasados 3,5 años, +25 % en la suscripción; a los 6 años la versión se retira y las bases de datos se bloquean. | Sin bloqueo: mantienes la versión que quieras, bajo tu responsabilidad, porque al terminar el soporte estándar Odoo ya no publica correcciones de seguridad. Con una suscripción Enterprise, el recargo del 25 % de Odoo se aplica también en tu propio servidor. | **Depende:** Forgia no impone actualizaciones, pero una versión fuera de soporte se queda sin correcciones de seguridad. |

Fuentes sobre Odoo.sh: documentación oficial ([Branches](https://www.odoo.com/documentation/20.0/administration/odoo_sh/getting_started/branches.html), [Settings](https://www.odoo.com/documentation/20.0/administration/odoo_sh/getting_started/settings.html)), [precios](https://www.odoo.sh/pricing), [FAQ](https://www.odoo.sh/faq), [soporte estándar y extendido](https://www.odoo.com/documentation/20.0/administration/standard_extended_support.html) y [contrato Enterprise](https://github.com/odoo/documentation/blob/20.0/content/legal/terms/enterprise.rst), consultadas en diciembre de 2026.

## Cómo funciona

```
GitHub ──push──▶ /api/webhooks/github ──▶ build ──▶ Odoo container ──▶ Traefik ──▶ https://project.domain
                                              │
                         shared Postgres ◀────┘──▶ backups in /srv/forgia/backups
```

Cada **proyecto** tiene un repositorio de módulos y varias **ramas**. Cada rama es una instancia
de Odoo con su propia base de datos, filestore y dirección:

| Tipo | Dirección | Qué ocurre en cada build |
|---|---|---|
| Producción | `proyecto.dominio` | copia de seguridad y luego actualización de módulos (`-u`). Si la actualización falla, se restauran automáticamente la copia y el código anterior |
| Staging | `proyecto-rama.dominio` | en la primera build (o cuando se pide) una copia de la base de datos de producción, **neutralizada** (sin correo, cron ni pagos reales), y luego actualización de módulos |
| Desarrollo | `proyecto-rama.dominio` | una base de datos nueva con datos de demostración, instalación de los módulos del repositorio, tests automáticos |

Cada push a una rama nueva crea automáticamente una rama de desarrollo. Para cada rama de desarrollo eliges la base de datos entre builds: nueva con datos de demostración (como Odoo.sh), mantenida con solo la actualización de los módulos, o una copia neutralizada de la producción que después se mantiene (`dev_db`: `new`, `keep`, `prod`). Los submódulos de Git se descargan en cada build; los privados en GitHub con el token del proyecto (que debe tener acceso también a sus repositorios), como la deploy key de Odoo.sh. Como en Odoo.sh, el resultado de cada build aparece en GitHub junto al commit (permiso del token "Commit statuses: read and write", se desactiva en los ajustes del proyecto), y el botón "Comprobar el webhook" comprueba, prueba con un ping y corrige el webhook del repositorio (permiso "Webhooks: read and write"). Para pasar una rama a
producción usa `POST /api/branches/{id}/merge`, que hace el merge en GitHub y lanza el despliegue,
como en Odoo.sh.

Una build termina como `success`, `warning` (Odoo arrancó pero el log contiene errores, por
ejemplo tests fallidos) o `failed`.

## Pruébalo ya, sin Docker

El modo simulado finge contenedores y bases de datos: sirve para desarrollar la interfaz o probar
la API.

```bash
pip install -r requirements-dev.txt
FORGIA_RUNTIME=fake FORGIA_API_TOKEN=prova FORGIA_DATA_DIR=./data FORGIA_CERT_RESOLVER= \
  uvicorn app.main:app --reload
```

La consola se abre en http://localhost:8000 (token `prova`); la documentación de la API en
http://localhost:8000/docs. Para ejecutar los tests: `pytest -q`.

## Instalación con un solo comando en un VPS (por ejemplo Aruba Cloud)

Necesitas un VPS Linux con IP pública y los puertos 22, 80 y 443 abiertos. Entra en el
servidor y ejecuta estos comandos, que descargan Forgia desde GitHub y la instalan:

```bash
ssh root@IP-DEL-VPS
mkdir -p forgia-backend
curl -L https://github.com/Forgiash/Forgia/archive/refs/heads/main.tar.gz \
  | tar xz --strip-components=1 --exclude='*/video' -C forgia-backend
cd forgia-backend
sh install-vps.sh tu@correo.com
```

Sin un dominio propio, el script usa `<ip-con-guiones>.sslip.io`, con un certificado HTTPS
válido. Para usar tu dominio, añade `--dominio=odoo.tudominio.com` después del correo y crea antes el registro DNS comodín
(ver más abajo). Al final el script muestra la dirección de la consola y el token.

Los puertos son 80 y 443 por defecto; otros se eligen con `--porta-http=` y `--porta-https=` (el script los recuerda). Let's Encrypt llama siempre al puerto 80 público: con otro puerto HTTP el certificado es el privado de Forgia, salvo que el puerto 80 se reenvíe a ese (`--certificato=le`). Ver el manual, 2.6.

## Instalación manual en un servidor

Requisitos: un servidor Linux con Docker (al menos 4 GB de RAM para unas pocas instancias) y un
dominio.

1. **DNS:** crea un registro comodín `*.odoo.tudominio.com` que apunte a la IP del servidor.
2. **Descarga:** descarga Forgia desde GitHub:
   ```bash
   mkdir -p forgia-backend
   curl -L https://github.com/Forgiash/Forgia/archive/refs/heads/main.tar.gz \
     | tar xz --strip-components=1 --exclude='*/video' -C forgia-backend
   cd forgia-backend
   ```
3. **Configuración:**
   ```bash
   sudo mkdir -p /srv/forgia/backups
   cp .env.example .env   # luego cambia token, dominio, contraseña y correo
   ```
4. **Arranque:**
   ```bash
   docker compose up -d --build
   ```
   La consola (interfaz + API) responde en `https://console.odoo.tudominio.com`: inicia sesión con
   el valor de `FORGIA_API_TOKEN`. Traefik obtiene los certificados HTTPS de Let's Encrypt.

Para probarlo en tu ordenador sin HTTPS: en `.env` pon `FORGIA_BASE_DOMAIN=forgia.localhost` y
deja vacío `FORGIA_CERT_RESOLVER`, luego
`docker compose -f docker-compose.yml -f docker-compose.local.yml up -d --build`.
La API está en http://localhost:8000 y las instancias en http://nombreproyecto.forgia.localhost.

## Instalación en un NAS Synology (red doméstica)

Funciona en Synology con procesador x86_64 o ARM de 64 bits y al menos 4 GB de RAM. Los puertos
80 y 443 siguen siendo de DSM: Forgia usa el **8000** para la consola y el **8080** para las
instancias de Odoo.

1. En DSM, instala **Container Manager** desde el Centro de paquetes.
2. También en DSM, abre Panel de control → Terminal y SNMP y activa **SSH**. El usuario con el que
   entras debe ser administrador.
3. Desde tu ordenador abre un terminal y ejecuta:
   ```bash
   ssh tuusuario@IP-DEL-NAS
   cd /volume1/docker
   mkdir -p forgia-backend
   curl -L https://github.com/Forgiash/Forgia/archive/refs/heads/main.tar.gz \
     | tar xz --strip-components=1 --exclude='*/video' -C forgia-backend
   cd forgia-backend
   sudo sh install-nas.sh
   ```
   El script comprueba el NAS, crea `.env` con un token y una contraseña aleatorios, construye y
   arranca los contenedores y al final muestra la dirección de la consola y el token.
4. Abre `http://IP-DEL-NAS:8000` e inicia sesión con el token.

Las instancias responden en `http://<proyecto>.<ip-con-guiones>.sslip.io:8080`, por ejemplo
`http://acme.192-168-1-10.sslip.io:8080`. sslip.io es un DNS público que responde con la IP
escrita en el nombre, así que no hay nada que configurar.

**Si las instancias no se abren:** algunos routers (por ejemplo FRITZ!Box) bloquean los nombres
públicos que apuntan a direcciones domésticas: se llama protección contra DNS rebinding. En los
ajustes DNS del router añade `sslip.io` a las excepciones. Como alternativa, en el ordenador añade
una línea por instancia al archivo hosts, por ejemplo `192.168.1.10 acme.192-168-1-10.sslip.io`.

**Conviene saber en un NAS:**
- **Push desde GitHub:** GitHub no puede llegar a un NAS doméstico, así que los push no lanzan
  builds solos. Después de un push pulsa "Reconstruir" en la consola.
- **Rendimiento:** producción funciona sin workers (`FORGIA_PROD_WORKERS=0`) para ahorrar memoria.
  Con 4 GB mantén como mucho dos o tres instancias en marcha y elimina las ramas de desarrollo que
  no uses.
- **Cortafuegos:** si el cortafuegos de DSM está activo, abre los puertos 8000 y 8080 para la red
  local.
- **Comandos útiles**, desde la carpeta `forgia-backend`:
  - logs: `sudo docker compose -f docker-compose.nas.yml logs -f api`
  - parar: `sudo docker compose -f docker-compose.nas.yml down`
  - reiniciar tras una actualización: `sudo sh install-nas.sh`

## Primer proyecto

```bash
TOKEN=tu-token; API=https://console.odoo.tudominio.com/api

# crea el proyecto: la build de producción arranca enseguida (rama main)
curl -X POST $API/projects -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name":"acme-erp","repo":"acme/odoo-addons","odoo_version":"18.0","git_token":"ghp_..."}'
```

La respuesta contiene `webhook_secret`. En GitHub abre el repositorio y ve a
**Settings → Webhooks → Add webhook**, luego indica:

- Payload URL: `https://console.odoo.tudominio.com/api/webhooks/github`
- Content type: `application/json`
- Secret: el valor de `webhook_secret`
- Events: solo `push`

Desde ese momento cada push lanza una build. El `git_token` hace falta para los repositorios
privados y para hacer merge a producción. Usa un token "fine-grained" con
*Contents: read and write* solo en ese repositorio.

¿Aún no tienes el repositorio? Añade `"create_repo": true` (y `"repo_private": false` si lo quieres público): Forgia lo crea en GitHub con un primer commit, el branch de producción y el webhook de push ya configurado, así que los pasos anteriores no hacen falta. En la consola es la casilla **Crear el repositorio en GitHub** del nuevo proyecto. El token debe poder crear repositorios: permiso clásico `repo`, o fine-grained con *Administration*, *Contents* y *Webhooks* en escritura. Detalles en la sección 4.1 del manual.

## API principal

Todas las llamadas requieren `Authorization: Bearer <FORGIA_API_TOKEN>`.

| Método | Ruta | Uso |
|---|---|---|
| GET/POST | `/api/projects` | listar y crear proyectos |
| GET/PATCH/DELETE | `/api/projects/{id}` | detalle, modificación (versión, repositorio...), eliminación |
| POST | `/api/projects/{id}/branches` | nueva rama (`dev` o `staging`) |
| PATCH/DELETE | `/api/branches/{id}` | cambiar el tipo, `refresh_from_prod`, módulos y tests de desarrollo (`install_mode`, `install_modules`, `test_mode`, `test_tags`), dominios personalizados (`domains`), versión y revisión de Odoo de desarrollo (`odoo_version`, `pin_odoo`), eliminar |
| POST | `/api/branches/{id}/builds` | reconstruir |
| POST | `/api/branches/{id}/merge` | pasar la rama a producción |
| GET | `/api/projects/{id}/webhook` | comprobación del webhook de GitHub del proyecto |
| POST | `/api/projects/{id}/webhook/ping` · `/webhook/fix` | ping del webhook; corrección o creación con dirección y secret de Forgia |
| POST | `/api/branches/{id}/upgrade` | prueba la migración de la producción a la versión del branch con el servicio de Odoo (`{"contract": ...}` opcional), como la pestaña Upgrade de Odoo.sh |
| GET | `/api/builds/{id}/upgrade-report` | informe de la migración |
| POST | `/api/branches/{id}/upgrade-production` | lleva la producción a la versión y al código del branch de desarrollo probado (`{"confirm": "<nombre del proyecto>", "contract": ...}`), con vuelta atrás automática |
| POST | `/api/branches/{id}/connect` | abrir Odoo ya conectado como administrador, o como el usuario de `{"login": ...}` (enlace de un minuto, como Connect / Connect as en Odoo.sh) |
| POST | `/api/branches/{id}/connect/warm` | prepara en segundo plano la sesión de Odoo y carga su interfaz, así Abrir es inmediato (la sesión se crea sin odoo shell) |
| GET | `/api/branches/{id}/domains/check` | adónde apuntan en el DNS los dominios personalizados del branch |
| GET | `/api/branches/{id}/odoo-users` | usuarios activos de la base de datos, para Abrir como… |
| GET / PUT | `/api/branches/{id}/public` | enlace público para los clientes: estado, activación (`enabled`, `login`, `days`, `new_link`) |
| GET | `/api/branches/{id}/builds` · `/api/builds/{id}` | historial y log de las builds |
| GET | `/api/branches/{id}/logs` · `/metrics` | log del servidor Odoo, CPU y memoria |
| GET | `/api/branches/{id}/metrics/history` | historial de CPU, memoria, peticiones, errores y tiempos de respuesta |
| POST | `/api/branches/{id}/ide` | inicia el editor online de un branch de desarrollo o de staging (la primera vez prepara la imagen: vuelve a pedirlo mientras `state` sea `preparing`); cuando está en marcha devuelve el enlace de un minuto que abre JupyterLab. `GET` da el estado, `DELETE` lo cierra |
| POST | `/api/branches/{id}/restart` | reinicia el Odoo del branch tal como está, para volver a leer el código Python cambiado en el editor |
| GET | `/api/branches/{id}/slow-queries` | consultas lentas de la base de datos del branch y resumen (`hours` de 1 a 168); umbral con `PATCH /api/branches/{id}` y `slow_ms` (0 = desactivado) |
| GET / POST | `/api/branches/{id}/profiles`, `/profiles/stop` | grabaciones del profiler: lista, inicio (`seconds` de 5 a 300), parada; `/{n}` da el gráfico, `/{n}/raw` el archivo para speedscope, `DELETE` la elimina |
| GET/POST | `/api/projects/{id}/backups` | listar y hacer una copia manual |
| POST | `/api/backups/{id}/restore` | restaurar (también en otra rama, por ejemplo staging) |
| WS | `/api/ws/builds/{id}?token=` | log de la build en tiempo real |
| GET/PUT | `/api/system/notify` | notificaciones por correo (Admin de Forgia) |
| POST | `/api/system/notify/test` | envía un correo de prueba |
| POST | `/api/assistant/ask` | pregunta al asistente del manual: respuesta y secciones citadas |
| GET/PUT | `/api/system/assistant` | proveedor, claves, direcciones y modelos del asistente (Admin de Forgia) |
| GET | `/api/system/assistant/models?provider=…` | catálogo de modelos de un proveedor (Admin de Forgia) |
| GET/POST/DELETE | `/api/system/register` | registro opcional para las actualizaciones: estado, envío con consentimiento, retirada (Admin de Forgia) |
| POST | `/api/system/register/skip` | `later` (otra vez a los 30 días) o `never` |
| GET | `/api/ssh` | SSH para colaboradores: activo o no, puerto, huella del servidor |
| GET/POST/DELETE | `/api/auth/ssh-keys` · `/api/auth/ssh-keys/{id}` | claves SSH de la propia cuenta |
| POST | `/api/auth/ssh-keys/github` | importa las claves públicas de la cuenta de GitHub vinculada |
| WS | `/api/ws/branches/{id}/shell?token=` | comandos dentro del contenedor de la rama |

Las copias de producción son **automáticas cada día** (después de `FORGIA_BACKUP_HOUR`), más una
antes de cada despliegue. Se conservan `FORGIA_BACKUP_RETENTION_DAYS` días; las manuales no se
borran nunca.

## Acceso SSH para colaboradores

Como en Odoo.sh, cada colaborador entra por SSH en el contenedor de un branch con **su propia clave** y **los permisos de su rol** (Admin en todas partes, Tester en desarrollo y staging, Developer en desarrollo): una shell de verdad, con programas interactivos. Las claves públicas se añaden en **Tu cuenta** (o se importan de la cuenta de GitHub vinculada); el comando para copiar está en la pestaña **Shell** del branch:

```
ssh -p 2222 forgia-acme-feat-1a2b@console.tudominio.es
ssh -p 2222 forgia-acme-feat-1a2b@console.tudominio.es odoo-update mi_modulo
```

Comandos listos: `odoo-shell`, `odoo-update` y `odoo-install` MÓDULOS, `odoo-restart`, `odoo-test` (solo desarrollo), `odoo-log`, `psql`. Solo claves, sin contraseñas, reenvío de puertos ni SFTP; cada sesión queda en el registro y Forgia vuelve a comprobar usuario y rol cada 30 segundos. El puerto (2222 por defecto) se elige con `--porta-ssh=N` o se apaga con `--porta-ssh=no`; si el proveedor de la VPS tiene un firewall propio, ábrelo también allí. Detalles en la sección 6.14 del manual.

## Enlace público para los clientes

Para que un cliente pruebe una demo sin darle una cuenta: en la pestaña **Branch** de un branch de desarrollo o de staging, un Admin del proyecto activa **Enlace público para los clientes** y elige el usuario de Odoo con el que entra el visitante y la caducidad (1, 7, 30, 90 días o ninguna). El enlace, del tipo `https://<branch>/__forgia/connect/demo/<código>`, abre Odoo ya conectado; **Enlace nuevo** invalida el anterior. La producción nunca tiene enlace público, cada apertura queda en el registro de actividad con la IP del visitante y se permiten como máximo 20 aperturas cada 10 minutos. Usa un usuario de Odoo con pocos permisos: el staging contiene una copia neutralizada de los datos reales. Detalles en la sección 6.15 del manual.

## Odoo Enterprise

Los módulos Enterprise no están incluidos: necesitas una suscripción de Odoo y acceso a su
repositorio. Pon los módulos en `/srv/forgia/enterprise/<versión>` (por ejemplo `18.0/`), define
`FORGIA_ENTERPRISE_DIR=/srv/forgia/enterprise` y crea el proyecto con `"edition":"enterprise"`.

## Temas de la consola

Arriba, junto al idioma, se elige el tema de colores: **automático** (claro u oscuro como el sistema), **oscuro**, **claro**, **azul noche** o **celeste**. La elección se queda en el navegador y se aplica al momento; en el móvil el selector está en **Tu cuenta**. Detalles en la sección 1.8 del manual.

## Asistente del manual

El botón con el bocadillo arriba en la consola abre un asistente que responde a las preguntas sobre Forgia usando **solo el manual**, en el idioma de la consola, y cita las secciones de las que saca la respuesta (un clic abre el PDF en la página correcta). Forgia busca las secciones más cercanas a la pregunta y envía al modelo solo esas, la pregunta y los últimos intercambios: nunca datos de proyectos, branches, logs o bases de datos.

El modelo lo proporciona un servicio a elegir, que un Admin de Forgia configura en Sistema › Asistente: [OpenRouter](https://openrouter.ai) (una clave para cientos de modelos, también gratuitos con `:free` en el nombre), las API nativas de Anthropic (Claude), OpenAI (ChatGPT), Google Gemini (con nivel gratuito) y DeepSeek, los agregadores OpenCode Zen y OpenCode Go, o cualquier servicio compatible con OpenAI en la dirección que elijas (Groq, Mistral, Together, un Ollama o LM Studio en tu red). Cada proveedor guarda su clave, su modelo y su dirección, así que se pasa de uno a otro sin volver a escribirlos; el modelo se elige de un catálogo con filtro y, donde el proveedor los publica, los precios. Predeterminados: `~anthropic/claude-sonnet-latest` en OpenRouter, `claude-opus-5-5` en Anthropic. Todo se cambia cuando quieras, sin tocar el código; sin clave el asistente está apagado. Detalles en la sección 8.12 del manual.

## Registro para recibir actualizaciones

En el primer acceso de un Admin la consola propone, una sola vez, **Regístrate para recibir actualizaciones**: correo (obligatorio), nombre y empresa (opcionales) y un consentimiento de privacidad explícito. Se puede responder **Más tarde** (vuelve a preguntar a los 30 días) o **No volver a preguntar**. Sin el consentimiento no se envía nada: Forgia envía una sola solicitud, al pulsar Registrarse, con exactamente los datos del formulario y el idioma de la consola, nunca información sobre el servidor, los proyectos o los usuarios. Los datos llegan al autor de Forgia a través de [Formspree](https://formspree.io) y solo sirven para los correos sobre nuevas versiones y novedades. En Sistema › Registro se ve el estado y se puede retirar el consentimiento: Forgia envía la solicitud de eliminación y quita los datos del servidor. La dirección es `FORGIA_REGISTER_URL` en el archivo `.env`; vacía, el registro está desactivado. Detalles en la sección 8.13 del manual.

## Servidor de reserva

Un segundo VPS, mejor en otro centro de datos, guarda una copia al día de todo y está listo para sustituir al servidor principal.

- **Base de datos:** replicación en streaming de Postgres a través de un túnel SSH; el puerto de Postgres sigue cerrado hacia Internet.
- **Archivos:** cada 2 a 60 minutos (se elige en la consola) la reserva copia con rsync la carpeta de Forgia, la base de datos de la consola y los adjuntos de cada instancia.
- **Clave limitada:** la clave SSH de la reserva solo puede leer esas carpetas, abrir el túnel y enviar su estado.
- **Instalación:** en Sistema → Servidor de reserva escribes la IP del nuevo VPS y la contraseña de root (o pegas una clave SSH) y pulsas **Instalar la reserva**. La consola entra una vez con la contraseña, pone allí su propia clave SSH y después usa solo esa: la contraseña no se guarda. Tras una actualización de Forgia pulsa **Actualizar la reserva**. Como alternativa sigue disponible `installa-riserva.cmd` en el PC, con un código de conexión válido 24 horas.
- **Promoción:** si el principal se detiene, pulsa **Promover** en la consola de la reserva (o ejecuta `promuovi-riserva.cmd`). En pocos minutos la reserva aísla el antiguo principal si responde, promueve Postgres y reinicia todas las instancias; después apuntas el DNS a su IP.

Necesitas un dominio propio con TTL bajo (60-300 segundos): con sslip.io la dirección contiene la IP y cambia para todos tras una promoción. Detalles en la sección 8.10 del manual.

## Antes de pasar a producción

- **Seguridad:** la API tiene acceso al socket de Docker, así que quien tiene el token controla el
  servidor. Usa un token largo, mantén la API detrás de HTTPS y, si puedes, limita las IP que
  pueden alcanzarla. El shell ejecuta comandos dentro de los contenedores de Odoo.
- **Un solo servidor:** todas las instancias funcionan en la misma máquina con un único Postgres.
  Muchos clientes necesitan más nodos y un Postgres separado (por ejemplo gestionado).
- **Copias fuera del servidor:** en la pestaña Proyecto de la consola añade uno o más destinos
  externos (NAS por SFTP, almacenamiento S3), sin límite de número: cada copia se copia en todos. Una copia en la misma máquina no te protege de un fallo del disco.
- **Datos de la plataforma:** por defecto están en SQLite (`/srv/forgia/forgia.db`). Para más
  seguridad usa Postgres: `FORGIA_DATABASE_URL=postgresql+psycopg://...`.
- **Notificaciones:** en Sistema › Notificaciones configura un servidor SMTP y los destinatarios,
  para que una build, una copia de seguridad o una copia externa fallida, un sitio que no responde o un disco casi lleno no pasen desapercibidos. Si cae toda la VPS Forgia no puede escribirte: añade un control externo, por ejemplo UptimeRobot (manual, 8.11).
- **Actualizaciones de Forgia:** instalar una actualización reinicia Forgia. Las builds en curso o en cola quedan interrumpidas, pero la más reciente de cada branch (un push o Reconstruir) vuelve a empezar sola, una vez. Restauraciones, importaciones y migraciones hay que relanzarlas a mano.
- **Usuarios:** hay un único token de administrador. Varias cuentas, roles y facturación son el
  siguiente paso.

## Estructura

`web/index.html` es la consola: la sirve el backend en la misma dirección que la API. Abierta por
sí sola, sin servidor, arranca en modo demo con datos simulados.

```
app/
  main.py      arranque, tablas, planificador de copias
  api.py       API REST y websocket
  webhooks.py  webhook de GitHub (firma HMAC, push → build)
  builder.py   pipeline de build para producción / staging / desarrollo
  odoo.py      comandos de Odoo, volúmenes, etiquetas de Traefik
  backups.py   volcado de la base de datos + filestore, restauración, copias diarias
  runtime.py   Docker real o simulado
  gitops.py    clone / fetch / checkout
  standby.py   servidor de reserva: instalación, estado, código, promoción
  notify.py    notificaciones por correo (builds, copias, copias externas, actualizaciones fallidas)
  watch.py     avisos de sitios que no responden, disco casi lleno y certificados
  assistant.py asistente del manual (busqueda en las secciones, modelos de varios proveedores)
  register.py  registro opcional para las actualizaciones (solo con consentimiento)
  sshgate.py   SSH para colaboradores (claves, roles, comandos de Odoo listos)
  version.py   número de versión (la consola lo muestra junto al logotipo)
tests/         tests de extremo a extremo en modo simulado
```

## Documentación

En `docs/` hay cuatro manuales de usuario completos, de 64-69 páginas cada uno:

- `docs/Forgia-Manual-ES.pdf`: español
- `docs/Forgia-Manual-EN.pdf`: inglés
- `docs/Forgia-Manuale-IT.pdf`: italiano
- `docs/Forgia-Manuel-FR.pdf`: francés

Cubren la instalación en VPS, en NAS y en local, proyectos y ramas, builds y logs, copias de
seguridad y restauración (incluida la importación desde Odoo.sh), supervisión, seguridad y la
referencia completa de la API.

## Licencia

Forgia es software libre, distribuido bajo la **GNU Affero General Public License v3.0 (solo la versión 3)**
(AGPL-3.0-only), © 2026 Maurizio Girometti: el texto completo está en el archivo [`LICENSE`](LICENSE) y cada archivo
fuente lleva la cabecera `SPDX-License-Identifier`.

En la práctica:

- puedes usar Forgia gratis, para ti o para tus clientes, modificarla y redistribuirla;
- si distribuyes una versión modificada, o dejas que otros la usen a través de la red (por ejemplo
  como servicio de hosting), debes ofrecerles su código fuente con la misma licencia;
- Forgia se ofrece sin ninguna garantía.

Odoo no forma parte de Forgia. **Odoo Community** lo distribuye Odoo S.A. con licencia LGPLv3 y
Forgia solo lo ejecuta en contenedores separados, con las imágenes oficiales. **Odoo Enterprise**
es software propietario de Odoo S.A.: sus módulos no están incluidos en este repositorio y no se
distribuyen con Forgia. Forgia los descarga solo en tu servidor, con tu token de GitHub, y para
usarlos hace falta una suscripción válida de Odoo Enterprise.

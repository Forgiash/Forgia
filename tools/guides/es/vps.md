nav: Instalar Odoo en un VPS con Docker
title: Instalar Odoo en un VPS con Docker: guía completa
description: Cómo instalar Odoo 19 en un VPS Ubuntu con Docker Compose, PostgreSQL y HTTPS automático: requisitos, archivos listos, comandos probados y errores comunes.
keywords: instalar Odoo VPS, Odoo Docker, Odoo docker compose, Odoo 19 Ubuntu, Odoo HTTPS
h1: Instalar Odoo en un VPS con Docker.
intro: De un VPS vacío a Odoo 19 con PostgreSQL y HTTPS. Primero a mano con Docker Compose y después con Forgia, si también necesitas staging, despliegues desde GitHub y copias de seguridad.

## Qué necesitas
- Un VPS con Ubuntu 24.04, acceso root y una IP pública. Para una sola instancia empieza con 2 CPU, 4 GB de RAM y 40 GB de disco; con 4 CPU, 8 GB y 80 GB irás cómodo.
- Un dominio, por ejemplo `odoo.tuodominio.it`, con un registro DNS de tipo A que apunte a la IP del VPS. Créalo antes de empezar: lo necesita el certificado HTTPS.
- Los puertos 22, 80 y 443 abiertos, también en el firewall del panel de tu proveedor si lo tiene.

> note ¿Community o Enterprise? | La imagen Docker oficial contiene Odoo Community, que es gratis. Los módulos Enterprise requieren una suscripción de Odoo también en tu servidor.

## Método 1: Docker Compose a mano
Sirve para una sola instancia que gestionas tú. Usa las imágenes oficiales de Odoo y PostgreSQL, más Caddy, que obtiene y renueva solo el certificado HTTPS.

### 1. Instala Docker
{{code:vps-docker}}

### 2. Prepara la carpeta y la contraseña de la base de datos
{{code:vps-folder}}
El archivo `.env` contiene una contraseña aleatoria: no lo subas a un repositorio público. Tus módulos van en la carpeta `addons`.

### 3. Crea compose.yaml
Guarda este texto en `/opt/odoo/compose.yaml`. `azienda` es el nombre de la base de datos: si lo cambias, cámbialo en todos los comandos.
{{code:vps-compose}}
Odoo y PostgreSQL no publican puertos: desde Internet solo se llega a Caddy. La opción `--no-database-list` apaga la página que permite crear, descargar y borrar bases de datos.

### 4. Crea el Caddyfile
En la misma carpeta, un archivo llamado `Caddyfile` con tu dominio:
{{code:vps-caddy}}

### 5. Crea la base de datos y arranca
Escribe una contraseña de verdad en lugar de `UNA-PASSWORD-LUNGA`. Así el usuario `admin` nunca queda en línea con la contraseña predeterminada.
{{code:vps-start}}
Abre `https://odoo.tuodominio.it` y entra como `admin`. Los idiomas se añaden en los Ajustes de Odoo y las aplicaciones desde el menú Aplicaciones.

> warn El firewall de Ubuntu no basta | Docker abre los puertos que publicas aunque ufw los bloquee. Por eso el archivo publica solo 80 y 443: no añadas `ports` a `db`.

## Método 2: Forgia, con un comando
El método manual te deja a ti los entornos de prueba, los despliegues, las copias y las actualizaciones. [Forgia](page:index) es gratis y open source y los gestiona desde una consola web, con un flujo parecido al de Odoo.sh. En un VPS nuevo:
{{code:forgia-vps}}
El script instala Docker si falta, prepara PostgreSQL, HTTPS y el firewall y al final muestra la dirección de la consola y el token para entrar. Sin dominio usa un nombre sslip.io con la IP del VPS, también con HTTPS. Después pulsa **Nuevo proyecto** en la consola, elige la versión de Odoo de 16.0 a 20.0 y, si quieres, un repositorio de GitHub.

> warn Usa un VPS dedicado | Para liberar los puertos 80 y 443 el script puede detener Apache, nginx o contenedores que ya existan. No lo lances en el VPS del método 1 sin haber leído el [capítulo de instalación](man:2.1).

| Qué | Compose a mano | Forgia |
| Odoo y PostgreSQL | Sí | Sí |
| HTTPS | Con Caddy | Automático |
| Varias instancias en el mismo VPS | Por configurar | Desde la consola |
| Staging con copia neutralizada de los datos | A mano | Desde la consola |
| Despliegue con cada push a GitHub | No | Sí |
| Copias de seguridad y copias externas | Con un script | Desde la consola |

## Si algo va mal
- **El certificado no llega.** El DNS aún no apunta al VPS o el puerto 80 está cerrado. Mira `docker compose logs caddy`.
- **Error de contraseña con la base de datos.** PostgreSQL usa la contraseña solo la primera vez, al crear el volumen. Si cambiaste `.env` después, vuelve a poner la anterior.
- **El VPS se bloquea al instalar aplicaciones.** Casi siempre se ha acabado la RAM: 2 GB no bastan.
- **Tu módulo no aparece.** Tiene que estar en `addons`; después reinicia Odoo y actualiza la lista de aplicaciones con el modo desarrollador activo.

## Antes de usarlo de verdad
Con Odoo en tu servidor, las actualizaciones y las copias son cosa tuya. El siguiente paso es [la copia en S3](page:guida-s3): hazla antes de introducir datos reales.

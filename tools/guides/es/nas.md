nav: Odoo en un NAS Synology
title: Odoo en NAS Synology: instalar con Container Manager
description: Cómo instalar Odoo en un NAS Synology con Container Manager: modelos aptos, RAM, comandos por SSH, puertos, DNS rebinding, copias y límites que conviene saber.
keywords: Odoo NAS Synology, Odoo Container Manager, Odoo Docker Synology, Odoo en casa, Odoo DSM
h1: Odoo en un NAS Synology.
intro: Un NAS que ya está encendido en la oficina puede alojar Odoo para pruebas, desarrollo o una empresa pequeña en red local. Aquí tienes qué modelos sirven, cómo se instala y dónde están los límites.

## ¿Sirve tu NAS?
- **Procesador de 64 bits**, x86_64 o ARM. La imagen oficial de Odoo 19 existe para los dos.
- **Container Manager** disponible en el Centro de paquetes de DSM. Si no lo encuentras, tu modelo no es compatible.
- **Al menos 4 GB de RAM**, mejor 8. Una instancia pequeña usa de 300 a 600 MB de RAM y 1 o 2 GB de disco; con 4 GB ten activas dos o tres instancias.
- Un usuario de DSM **administrador**.

## Método 1: Forgia en el NAS
[Forgia](page:index) instala Odoo y PostgreSQL y te da una consola web para proyectos, entornos de prueba y copias. Es gratis y open source.
1. En DSM instala **Container Manager** desde el Centro de paquetes. Comprueba que existe la carpeta compartida `docker`.
2. Activa SSH en **Panel de control → Terminal y SNMP**.
3. Desde el terminal de tu ordenador lanza los comandos de abajo. El último pide la contraseña del usuario de DSM.
4. Abre `http://IP-DEL-NAS:8000` y entra con el token que aparece al final.
5. Pulsa **Nuevo proyecto**, elige el nombre y la versión de Odoo y después **Crear e iniciar**.
{{code:nas-forgia}}
DSM se queda los puertos 80 y 443: por eso la consola está en el 8000 y las instancias en el 8080, con una dirección como `http://proyecto.192-168-1-50.sslip.io:8080`. Terminada la instalación puedes volver a apagar SSH.

## Método 2: una sola instancia con Container Manager
Si te basta un Odoo para probar, en Container Manager abre **Proyecto → Crear**, elige una carpeta dentro de `docker` y pega este archivo, con la misma contraseña en los dos sitios:
{{code:nas-compose}}
Cuando el proyecto esté en marcha abre `http://IP-DEL-NAS:8069`, elige una contraseña maestra larga y crea la base de datos. Aquí las actualizaciones y las copias quedan a mano.

## Problemas típicos del NAS
- **La consola se abre, las instancias no.** Muchos routers bloquean los nombres públicos que apuntan a direcciones privadas (DNS rebinding). Añade `sslip.io` a las excepciones del router, o escribe una línea por instancia en el archivo hosts del ordenador.
- **No responde nada desde los otros PC.** Si el firewall de DSM está activo, abre los puertos 8000 y 8080 para la red local.
- **El push a GitHub no inicia la build.** GitHub no puede llegar a un NAS detrás de tu router. Después del push pulsa **Reconstruir** en la consola.
- **Va lento.** En el NAS Odoo funciona sin workers para ahorrar memoria. Borra los branches de desarrollo que no uses o añade RAM.

> warn No abras el NAS a Internet | Esta instalación responde en HTTP simple y está pensada para la red local. Si la necesitas desde fuera, entra con una VPN o usa [un VPS con HTTPS](page:guida-vps).

## El RAID no es una copia de seguridad
El RAID protege de un disco averiado, no de un robo, un ransomware o un borrado por error. Envía copias también fuera del NAS: Forgia lo hace a [un bucket S3](page:guida-s3) o a un segundo NAS por SFTP.

## ¿NAS o VPS?
| Situación | Elección |
| Pruebas, cursos, desarrollo | NAS |
| Pocos usuarios, todos en la oficina | NAS, con copias externas |
| Web, e-commerce, acceso desde fuera | VPS |
| Despliegue automático con cada push | VPS |

Los detalles están en el [apartado del manual sobre el NAS](man:2.4).

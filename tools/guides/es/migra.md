nav: Pasar de Odoo.sh a tu propio servidor
title: Pasar de Odoo.sh a tu propio servidor: guía paso a paso
description: Cómo mover Odoo de Odoo.sh a un servidor tuyo: descargar la copia, importar base de datos y adjuntos, comprobarla y lo que queda por hacer a mano.
keywords: migrar desde Odoo.sh, dejar Odoo.sh, Odoo.sh self-hosted, importar copia Odoo.sh, alternativa a Odoo.sh
h1: Pasar de Odoo.sh a tu propio servidor.
intro: El código ya es tuyo en GitHub y la copia se descarga desde Odoo.sh. Aquí tienes cómo llevarlo todo a tu servidor con Forgia, qué hace el programa y qué te queda a ti.

## ¿Se puede hacer?
Sí. Las [preguntas frecuentes de Odoo.sh](https://www.odoo.sh/faq) dicen que puedes dejarlo cuando quieras, descargar un volcado de la base de datos e importarlo en tu servidor. Antes de empezar comprueba tres cosas:
- **Las licencias.** Si usas módulos Enterprise, la suscripción de Odoo hace falta también en tu servidor. En la [página de precios](https://www.odoo.com/pricing) vista desde Italia el 23 de diciembre de 2026, la instalación on-premise figura en el plan Personalizado con pago anual. Sin suscripción solo puedes usar Community, y este procedimiento no convierte una base de datos Enterprise en Community.
- **La versión.** El servidor debe tener la misma versión de Odoo. Cambiar de versión es un trabajo aparte: primero mueve, después actualiza.
- **El trabajo de más.** Servidor, actualizaciones, seguridad y guardias pasan a ser cosa tuya.

## 1. Prepara el servidor
En un VPS nuevo con Ubuntu 24.04 instala Forgia. Como disco libre calcula al menos dos veces y media el tamaño del zip, además del espacio para los datos y las copias.
{{code:forgia-vps}}
En la consola pulsa **Nuevo proyecto** y elige **el mismo repositorio de GitHub** y **la misma versión** que usas en Odoo.sh, con edición Enterprise si la usas. Los submódulos y `requirements.txt` funcionan como antes.

## 2. Descarga la copia desde Odoo.sh
Abre la pestaña **Backups** de producción, elige una copia y pulsa **Download**, con la opción de prueba (For testing purposes). Obtienes un zip con la base de datos y los adjuntos.

## 3. Impórtala en un branch de prueba
Crea un branch de desarrollo o staging y después:
1. abre **Sistema → Importar desde Odoo.sh** y elige proyecto y branch;
2. pulsa **Subir un zip e importar…**. Si se corta la conexión, la subida continúa desde donde se quedó;
3. sigue la build: Forgia comprueba el zip, restaura la base de datos y los adjuntos, actualiza los módulos y arranca Odoo.

> warn La importación sustituye el destino | La base de datos y los archivos del branch elegido se reemplazan. Comprueba dos veces el branch antes de confirmar.

## 4. Comprueba la copia
- Entra con tu usuario y abre clientes, pedidos y facturas recientes.
- Abre algún adjunto e imprime un PDF.
- Prueba las funciones de tus módulos y lee el log de la build.
- Compara algún total con Odoo.sh, por ejemplo la facturación del mes.

## 5. El día del cambio
> warn La copia importada está neutralizada | Forgia apaga siempre el correo, las acciones planificadas y los pagos en la base de datos importada, porque la producción de Odoo.sh sigue viva. Para usarla como producción real tienes que reactivarlos tú.

1. Avisa a los usuarios y páralos en Odoo.sh: lo que escriban después de la copia no llega al servidor nuevo.
2. Haz una copia manual en Odoo.sh, descárgala e impórtala en el branch de producción de Forgia.
3. En Odoo reactiva a mano lo que la neutralización ha apagado (tabla de abajo).
4. Apunta el DNS al servidor nuevo y añade el dominio al branch, en **Dominios personalizados**.
5. Activa las [copias fuera del servidor](page:guida-s3) y lanza enseguida la primera.
6. Mantén Odoo.sh activo unas semanas más antes de darlo de baja.

| Qué se apaga | Qué hacer |
| Servidores de correo saliente | Volver a escribir usuario y contraseña y borrar el servidor ficticio de la neutralización |
| Servidores de correo entrante | Reactivarlos y probarlos |
| Acciones planificadas | Reactivar solo las que estaban activas en Odoo.sh |
| Pagos | Devolver los proveedores de desactivado a activado |
| Transportistas | Reactivarlos y ponerlos en el entorno de producción |
| Sitio web | Volver a escribir el dominio y corregir robots.txt, que bloquea los buscadores |
| Webhooks salientes | Volver a escribir las direcciones |
| Aviso de base de datos neutralizada | Quitar el parámetro `database.is_neutralized` y desactivar las vistas del banner |

La lista sale de los scripts de neutralización de Odoo 19. Otros módulos pueden tener los suyos: haz antes un ensayo completo y escribe tu propia lista. Si tu empresa no puede parar, pide ayuda a un partner de Odoo.

## Qué cambia después
Sigues teniendo producción, staging, desarrollo y una build con cada push. Ganas la libertad de elegir copias y número de stagings, sin cuota de alojamiento por Forgia. Pierdes un servicio gestionado y un soporte que responda por el servidor. La [comparación completa](page:confronto) lo pone todo en fila, y [cuánto cuesta Odoo.sh](page:guida-costi) te ayuda a hacer cuentas. La importación se describe en el [manual](man:7.8).

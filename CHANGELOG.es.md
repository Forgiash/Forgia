# Novedades de Forgia

[English](CHANGELOG.md) · [Italiano](CHANGELOG.it.md) · **Español** · [Français](CHANGELOG.fr.md)

Números de versión: la tercera cifra cambia con las correcciones, la segunda con las funciones nuevas y la primera con los cambios que requieren una intervención al actualizar.

## 1.3.0 - 2026-12-28

**Peticiones, errores y profiler**

### Novedades

- **Peticiones, errores y tiempos de respuesta**: la pestaña Monitorización de cada branch tiene tres gráficos nuevos junto a CPU y memoria, desde las últimas 24 horas hasta un intervalo de fechas.
- **Errores reales**: Forgia cuenta también los que el usuario ve en una ventana de Odoo, no solo las páginas con error 500.
- **Profiler**: la nueva pestaña Profiler de cada branch registra durante unos minutos lo que hace Odoo y muestra en qué se va el tiempo, con un flame graph y las funciones más pesadas: en tu código, en el de Odoo o esperando a la base de datos. Funciona también en producción y sin reiniciar la instancia.

### Actualización

Los nuevos gráficos se llenan solos desde el momento de la actualización: no hace falta reconstruir las instancias ni cambiar ajustes.

## 1.2.0 - 2026-12-28

**Avisos sobre sitios, disco y certificados**

### Novedades

- **Sitios que no responden**: Forgia controla cada minuto los sitios de producción y, si quieres, los de staging. Tras unos 3 minutos sin respuesta te envía un correo con el motivo, y otro cuando el sitio vuelve.
- **Disco casi lleno**: un correo cuando el espacio usado supera el umbral que elijas, 90 % si no lo cambias.
- **Certificados HTTPS**: un correo si un certificado caduca en 14 días o no se emite.
- **Problemas en curso**: en Sistema › Notificaciones ves los que están abiertos ahora. El manual explica también cómo recibir un aviso desde fuera si se para toda la VPS.

### Actualización

Si las notificaciones por correo ya están activas, los nuevos avisos empiezan solos para producción, disco y certificados. Se cambian en Sistema › Notificaciones.

## 1.1.3 - 2026-12-23

**Consola más ligera y guardado fiable**

### Correcciones

- **Memoria del servidor**: con la consola abierta, Forgia releía continuamente los logs completos de todas las builds y, con un historial largo, podía agotar la memoria del servidor. Ahora solo lee la última build de cada branch.
- **Guardado**: si la base de datos de Forgia está ocupada, el guardado espera hasta 15 segundos en lugar de 5. Si no basta, la consola explica el motivo en vez de mostrar solo 500.
- **Base de datos bloqueada**: un guardado fallido ya no bloquea las solicitudes siguientes.

### Actualización

Actualización recomendada para todos. Al actualizar no hay que cambiar ningún ajuste.

## 1.1.2 - 2026-12-22

**Primera versión numerada de Forgia**

### Novedades

- **Número de versión**: está junto al logotipo en la barra superior y en la página Sistema.
- **Ventana Novedades**: un clic en el número de versión muestra qué ha cambiado, en italiano, inglés, español y francés.
- **Manuales 1.1.2**: los cuatro manuales PDF llevan el mismo número de versión que la consola.

### Qué incluye Forgia 1.1.2

- Producción, staging y desarrollo por branch, con una build en cada push a GitHub.
- Backups automáticos, copias en varios destinos SFTP/NAS o S3 y servidor de reserva.
- Importación desde Odoo.sh y migración guiada a una versión más reciente de Odoo.
- Roles, verificación en dos pasos, SSH para los colaboradores y registro de actividad.
- Editor online, asistente del manual y enlaces públicos para los clientes.

### Actualización

Hasta ahora Forgia no tenía número de versión: la API indicaba siempre 0.1.0. Al actualizar no hay que cambiar ningún ajuste.

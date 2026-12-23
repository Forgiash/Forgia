nav: Cuánto cuesta Odoo.sh
title: Cuánto cuesta Odoo.sh: precios, ejemplos y alternativas
description: Precios de Odoo.sh leídos el 23 de diciembre de 2026: workers, espacio, staging, servidor dedicado y licencia. Con ejemplos para 10, 25 y 50 usuarios.
keywords: cuánto cuesta Odoo.sh, precio Odoo.sh, coste Odoo.sh, precio hosting Odoo, precio licencia Odoo Enterprise
h1: Cuánto cuesta Odoo.sh.
intro: Odoo.sh se paga en dos partes: el alojamiento y la licencia de Odoo de cada usuario. Aquí tienes los precios oficiales, tres ejemplos ya calculados y qué cambia con tu propio servidor.

> note Precios leídos el 23 de diciembre de 2026 | Vienen de las páginas oficiales de [Odoo.sh](https://www.odoo.sh/pricing) y [Odoo](https://www.odoo.com/pricing), vistas desde Italia. Pueden cambiar y varían según el país: vuelve a comprobarlos antes de decidir.

## Los precios del alojamiento
| Concepto, al mes | Pago anual | Pago mensual |
| Worker (alojamiento compartido) | 48,00 € | 60,00 € |
| Espacio, por GB | 0,16 € | 0,20 € |
| Entorno de staging | 12,00 € | 15,00 € |
| Alojamiento dedicado, desde 8 workers | desde 400,00 € | desde 500,00 € |

En dólares, con pago anual, son 57,60 $ por worker, 0,20 $ por GB, 14,40 $ por staging y desde 480 $ el dedicado. Los branches de desarrollo no se pagan aparte.

### Cuántos workers y cuánto espacio
Odoo aconseja un worker más por cada 25 usuarios internos y otro más por cada 5000 visitantes al día en la web. Para el espacio aconseja empezar con 1 GB por usuario; cuentan producción, staging y tres copias de seguridad.

## La licencia se paga aparte
El precio del alojamiento **no incluye la licencia Enterprise**. Odoo.sh requiere el plan Personalizado: en Italia, con pago anual, 22,90 € por usuario al mes los primeros 12 meses y después 27,90 €. Con pago mensual son 27,90 € y después 33,90 €. En otros países los precios son distintos.

## Tres ejemplos
Cálculo nuestro con los precios de arriba, pago anual y la licencia con descuento del primer año. Son importes al mes; comprueba si hay que añadir impuestos.
| Empresa | Alojamiento | Licencias | Total al mes |
| 10 usuarios: 1 worker, 10 GB, 1 staging | 61,60 € | 229,00 € | 290,60 € |
| 25 usuarios: 2 workers, 25 GB, 1 staging | 112,00 € | 572,50 € | 684,50 € |
| 50 usuarios: 3 workers, 50 GB, 2 stagings | 176,00 € | 1.145,00 € | 1.321,00 € |

Desde el segundo año, con los mismos precios, las licencias pasan a 279,00 €, 697,50 € y 1.395,00 €. Como ves, **la partida más grande es la licencia**, no el alojamiento.

## ¿Y con tu propio servidor?
Con [Forgia](page:index) no hay cuota de alojamiento: pagas el VPS a tu proveedor, más el espacio para las copias externas. El programa es gratis y open source, y los stagings y branches no tienen precio.
| Concepto | Odoo.sh | Forgia en tu servidor |
| Alojamiento | Workers, espacio y staging | Solo el VPS, a precio fijo |
| Licencia con Enterprise | Sí | Sí, la misma |
| Licencia con Community | No previsto: hace falta la suscripción | Ninguna |
| Gestión del servidor | Incluida | A tu cargo |
| Monitorización y actualizaciones del sistema | Incluidas | A tu cargo |

> tip Cuándo compensa de verdad | Si usas Enterprise ahorras solo en el alojamiento, y el tiempo dedicado al servidor vale dinero. El ahorro es grande si te basta Community, o si tienes varios clientes o muchos stagings en el mismo VPS.

## Cuándo Odoo.sh sigue siendo la mejor opción
- Nadie en la empresa puede ocuparse de un servidor Linux.
- Quieres un único proveedor responsable del alojamiento y del programa.
- Tienes pocos usuarios Enterprise: la diferencia en alojamiento es pequeña.

Si prefieres hacer el cálculo con tus números, empieza por la [comparación entre Forgia y Odoo.sh](page:confronto) y después lee [cómo pasar a tu propio servidor](page:guida-migra).

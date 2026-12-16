# Hoja de ruta

[← Volver al README](https://github.com/AIAYN-creator/E1vsE2) · **Castellano** · [Valencià](../va/roadmap.md) · [English](../en/roadmap.md)

- [0. Decisiones previas](#0-decisiones-previas)
- [1. Que funcione](#1-que-funcione)
- [2. La web](#2-la-web)
- [3. Los QR](#3-los-qr)
- [4. Lanzamiento](#4-lanzamiento)
- [Más adelante](#más-adelante)

## 0. Decisiones previas

- [x] El motor se escribe en Python, sin dependencias.
- [x] La web se aloja en Vercel hasta febrero de 2027 y después en un servidor propio. Hace falta un servidor porque el navegador no puede leer el panel de Metrovalencia (sus cabeceras CORS están mal), y en Python es el mismo motor de la CLI. Cloudflare se descarta porque LaLiga bloquea sus IP durante los partidos.
- [ ] Confirmar que **todos** los tranvías a **Vicent Andrés Estellés** salen de Empalme 1. Un usuario habitual lo confirma, y la primera tarde de grabación también (3 de 3), pero hacen falta más días.
- [ ] Ver de qué andén salen los tranvías **Beterò → Lloma Llarga** que pasan por Empalme sin empezar allí (a las 05:50 y a las 07:09 en días laborables). Lo más probable es que sea Empalme 1, porque vienen de atrás. Hasta saberlo, la app dice «no lo sé» cuando son los siguientes.

Las dos se comprueban con [`tools/check.py`](development.md#comprobar-las-suposiciones-con-datos).

## 1. Que funcione

- [x] Empalme 1 desde el panel en vivo; Empalme 2 desde el horario oficial de la lanzadera.
- [x] `EMPALME 1` o `EMPALME 2` en la CLI, con salida JSON.
- [x] Ante la duda, decirlo: andén sin confirmar, o dos tranvías casi a la vez desde andenes distintos.
- [x] Tests con respuestas reales del panel guardadas, sin tocar la red.
- [x] Responder también de noche, cuando los tranvías pasan cada 20 minutos o más.
- [ ] Comprobar con unos días de grabación que la lanzadera cumple el horario. La primera tarde: 3 viajes, uno con unos 3 minutos de retraso.
- [ ] Si la lanzadera se retrasa a menudo, corregir su hora con los paneles en vivo (de vuelta sale en el de Empalme; parada, el de La Granja se queda clavado).
- [ ] Una semana de prueba en el andén, apuntando cada fallo y grabando tomas para el vídeo.

## 2. La web

- [x] `/` con el andén en grande y [`/api/anden`](usage.md#la-api-json) con el JSON. Sin JavaScript; se recarga sola cada 30 s.
- [x] Diseño para móvil, en modo claro y oscuro.
- [x] Logo, favicons e imagen para compartir.
- [x] Publicada en Vercel: <https://e1vse2.vercel.app>
- [ ] Comprar `e1vse2.com` antes de imprimir ningún QR, y apuntarlo a la web.
- [ ] En febrero de 2027, mudarla a un servidor propio (Ubuntu Server) con su propia IP, sin pasar por Cloudflare. Antes, comprobar que el operador da IP pública (sin CGNAT).

## 3. Los QR

- [ ] Que apunten a una ruta del dominio propio (como `e1vse2.com/qr`), para poder redirigirla si algún día cambia la web. Nunca a `vercel.app`.
- [ ] Decidir dónde ponerlos: carteles en la universidad, grupos de clase o, con permiso, FGV o la universidad. Sin permiso, nada pegado en la estación.

## 4. Lanzamiento

- [ ] Lanzamiento discreto en círculos cercanos (amigos, clase) para cazar los fallos que quedan.
- [ ] Montar el vídeo con las tomas reales del andén.
- [ ] Gran lanzamiento: vídeo y publicación en los grupos de la universidad, redes y comunidades de proyectos abiertos.

## Más adelante

- Un servidor MCP para que un asistente de IA responda «¿voy a E1 o a E2?».
- Si FGV pone un luminoso en Empalme 2 y lo publica en su web, leerlo directamente. La herramienta seguirá siendo útil, porque desde Empalme 1 no se ve el luminoso de Empalme 2.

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
- [ ] Confirmar que **todos** los tranvías a **Vicent Andrés Estellés** salen de Empalme 1. Un usuario habitual lo confirma, y las grabaciones de antes de la avería del panel también: 169 de 170 del 16 al 20 de diciembre, y el que falta coincide con un rato en que el panel de Empalme se quedó congelado. Desde el 21 ese panel ya no sirve para comprobarlo; ahora se graba Palau de Congressos, la parada anterior, por donde pasan los de Empalme 1: del 27 de diciembre al 1 de enero, los 163 que se pudieron comprobar habían pasado por allí.
- [ ] Ver de qué andén salen los tranvías **Beterò → Lloma Llarga** que pasan por Empalme sin empezar allí (a las 05:50 y a las 07:09 en días laborables, a las 05:47 en los laborables de Navidad, a las 05:45 los sábados y a las 08:06 los domingos y festivos). Las grabaciones confirman que pasan, pero no el andén. En Palau de Congressos, la parada anterior, los cuatro que coincidieron con sus grabaciones aparecen justo antes de Empalme: hacia las 05:46 el 28, el 30 y el 31 de diciembre, y a las 08:04 el 1 de enero. La lanzadera nunca aparece allí. Así que vienen de atrás, como los de Empalme 1, y lo más probable es que ese sea su andén. **Falta verlo en el andén** antes de quitar el «no lo sé» de [`rule.py`](../../src/e1vse2/rule.py); hasta entonces, la app lo dice cuando son los siguientes.

Las dos se comprueban con [`tools/check.py`](development.md#comprobar-las-suposiciones-con-datos).

## 1. Que funcione

- [x] Empalme 1 desde el panel en vivo de La Granja, porque el de Empalme a veces da el horario; Empalme 2 desde el horario oficial de la lanzadera.
- [x] `EMPALME 1` o `EMPALME 2` en la CLI, con salida JSON.
- [x] Ante la duda, decirlo: andén sin confirmar, o dos tranvías casi a la vez desde andenes distintos.
- [x] Tests con respuestas reales del panel guardadas, sin tocar la red.
- [x] Responder también de noche, cuando los tranvías pasan cada 20 minutos o más.
- [x] Comprobar con unos días de grabación que la lanzadera cumple el horario. Del 16 de diciembre al 1 de enero: 515 viajes, y el 9 % llegó a La Granja 2 minutos o más tarde de lo normal (lo normal son 2,5 desde su hora de salida; el que más, 9).
- [ ] Si la lanzadera se retrasa a menudo, corregir su hora con datos en vivo. Con el panel de La Granja no se puede: la deja clavada en «2 min» mientras espera en Empalme, pero también cuando ya ha salido. Tratarla como «aún en Empalme» empeoró los aciertos o los dejó igual con todos los márgenes probados.
- [x] Ver con el panel de Campus qué andén deja antes allí: el del tranvía que sale primero. Desde La Granja, los dos [tardan más o menos lo mismo](how-it-works.md#lo-que-sabemos-de-los-datos).
- [x] Comprobar si los 3 minutos de Empalme 1 a La Granja cambian según la hora: no hay diferencias claras, así que se quedan. Falta repetirlo con Palau de Congressos en laborables normales, porque de momento solo se ha grabado en Navidad.
- [ ] Medir los aciertos con Palau de Congressos como referencia independiente de La Granja.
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

- Publicar las grabaciones cada mes, como archivos de una *release* de GitHub, para que cualquiera pueda estudiar la puntualidad sin grabar semanas. Fuera del historial de git, que no pare de crecer.
- Un servidor MCP para que un asistente de IA responda «¿voy a E1 o a E2?».
- Si FGV pone un luminoso en Empalme 2 y lo publica en su web, leerlo directamente. La herramienta seguirá siendo útil, porque desde Empalme 1 no se ve el luminoso de Empalme 2.

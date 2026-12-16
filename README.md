<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="src/e1vse2/static/icon-512.png">
    <img src="src/e1vse2/static/icon-512-light.png" width="112" alt="Logo de E1vsE2: un tranvía de frente">
  </picture>
</p>

<h1 align="center">¿Empalme 1 o Empalme 2?</h1>

<p align="center">
  Te dice a qué andén ir en Empalme para subir hacia Campus (Burjassot) en Metrovalencia.
</p>

<p align="center">
  <a href="https://e1vse2.vercel.app"><img src="https://img.shields.io/badge/web-e1vse2.vercel.app-000?logo=vercel" alt="Web: e1vse2.vercel.app"></a>
  <a href="https://github.com/AIAYN-creator/E1vsE2/actions/workflows/ci.yml"><img src="https://github.com/AIAYN-creator/E1vsE2/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/AIAYN-creator/E1vsE2/actions/workflows/timetable.yml"><img src="https://github.com/AIAYN-creator/E1vsE2/actions/workflows/timetable.yml/badge.svg" alt="Horario de la lanzadera"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencias-0-brightgreen" alt="Sin dependencias">
  <a href="LICENSE"><img src="https://img.shields.io/github/license/AIAYN-creator/E1vsE2" alt="Licencia MIT"></a>
</p>

> 🚧 **En pruebas.** La web y la CLI ya funcionan, pero aún se están comprobando en el andén. Ver el [Plan](#plan).

## El problema

Desde que Empalme se dividió en dos andenes, el tranvía de L4 hacia **Lloma Llarga - Terramelar** sale de **Empalme 2**, y el resto (Mas del Rosari, Fira València…) de **Empalme 1**.

Si vas a Campus te vale cualquiera. Pero el luminoso de Empalme 1 no anuncia los de Empalme 2, así que bajas del metro sin saber a qué andén ir y, muchas veces, eliges mal.

La web de Metrovalencia tiene el mismo punto ciego: el panel de "próximos trenes" de Empalme solo muestra el tranvía de Lloma Llarga un rato antes, mientras vuelve hacia Empalme, y deja de mostrarlo cuando ya espera en el andén.

## Cómo lo resuelve

Compara **cuándo sale de Empalme** el próximo tranvía de cada andén, cada uno con su mejor fuente:

| Andén | Fuente | Por qué es fiable |
|---|---|---|
| **Empalme 1** | El panel de "próximos trenes" de Empalme, en tiempo real | Muestra cada tranvía de Empalme 1 hasta que sale |
| **Empalme 2** | El [horario oficial](https://www.metrovalencia.es/google_transit_feed/google_transit.zip) (GTFS) de la lanzadera de Lloma Llarga | La lanzadera **empieza** su recorrido en Empalme, así que no arrastra retrasos y sale a su hora. Muchas veces se la ve esperando su turno |

El primero al que todavía te da tiempo a llegar decide:

```
E1: Fira València, sale a las 20:22   (panel en vivo)
E2: Lloma Llarga, sale a las 20:28    (horario)
→ EMPALME 1
```

Ante la duda, no apuesta. Dice "no lo sé" si el próximo tranvía es uno cuyo andén nadie ha confirmado, y "cualquiera te vale" si salen de los dos andenes con menos de un minuto de diferencia.

Solo importa a la ida. A la vuelta, los dos andenes llevan al mismo transbordo con las líneas 1, 2 y 7.

Si algún día FGV pone un luminoso en Empalme 2 y lo publica en su web, se leerá de ahí directamente. La herramienta seguirá siendo útil, porque desde Empalme 1 no se ve el luminoso de Empalme 2.

### Lo que sabemos de los datos

El panel de Empalme también muestra la lanzadera, pero solo mientras vuelve de Lloma Llarga: de unos 14 a 8 minutos antes de su salida. Cuando llega a Empalme 2 y se queda esperando su turno, desaparece del panel. Por eso la app la reconoce como Empalme 2 si coincide con una salida del horario.

Según el horario, en un día laborable la lanzadera sale de Empalme a **:08, :28 y :48**, de 06:22 a 22:33. Los fines de semana, cada 30 minutos. El horario se descarga una vez por semana y se guarda en la caché del usuario (unos 12 KB).

En el GTFS, Empalme es una sola parada: no separa los dos andenes. La lanzadera se reconoce porque sus viajes empiezan en Empalme y acaban en Lloma Llarga. El GTFS no sirve para Empalme 1: los tranvías a Fira València, por ejemplo, no aparecen en él. Por eso Empalme 1 sale del panel en vivo.

## Uso

```sh
pip install git+https://github.com/AIAYN-creator/E1vsE2
e1vse2
```

```
EMPALME 2
```

Para scripts y agentes de IA, `--json`:

```sh
e1vse2 --json
```

```json
{"outcome": "platform", "platform": 1, "message": "EMPALME 1", "walk_minutes": 1,
 "first": {"destination": "Fira Val\u00e8ncia", "leaves": "20:22", "minutes": 4.0, "source": "panel"},
 "empalme_1": {"destination": "Fira Val\u00e8ncia", "leaves": "20:22", "minutes": 4.0, "source": "panel"},
 "empalme_2": {"destination": "Ll. Llarga - Terramelar", "leaves": "20:28", "minutes": 9.6, "source": "timetable"}}
```

Un tranvía que el panel marca a "0 min" ya se está yendo y no cuenta. No hay nada más que ajustar: si se te escapa la lanzadera en la cara, el siguiente es seguro de Empalme 1, porque la lanzadera pasa cada 20 minutos; y si se te escapa el de Empalme 1, vuelves a preguntar.

`outcome` puede ser `platform` (hay andén), `tie` (salen casi a la vez de los dos), `unknown_platform`, `no_trams` o `error`. El código de salida es 0 con andén, 1 sin respuesta clara y 3 si falta el panel de Empalme o el horario.

### La web

```sh
python -m e1vse2.web
```

Abre http://localhost:8000. La misma respuesta está en JSON en `/api/anden`, con el formato de `--json` más la hora de la comprobación.

Es una app WSGI con la librería estándar, así que funciona igual en un portátil, en Vercel o en un servidor propio. Metrovalencia se consulta como mucho una vez cada 20 s, y las respuestas llevan `s-maxage=20` para que una CDN delante sirva a todos los demás desde su caché.

**Publicarla en Vercel** (gratis, plan Hobby):

1. Crea una cuenta en Vercel con tu GitHub.
2. *Add New → Project*, e importa este repositorio.
3. *Deploy*. No hace falta configurar nada: Vercel encuentra la app en `app.py`, en la raíz.

O desde la terminal, con la [Vercel CLI](https://vercel.com/docs/cli): `vercel login` y `vercel deploy --prod`.

Cada `push` a `main` vuelve a publicarla, y eso incluye la actualización semanal del horario.

**El horario** viaja dentro del paquete (`src/e1vse2/data/lloma-llarga.json`). Lo actualiza cada lunes el workflow *Horario de la lanzadera* de GitHub Actions, que se puede lanzar también a mano. En local: `python tools/update_timetable.py`.

### Las tres caras

La idea es que tenga tres caras sobre el mismo motor:

- **CLI**, para la terminal, scripts y agentes de IA (con salida JSON).
- **Web móvil**, que se abre con un QR y se lee en dos segundos mientras bajas las escaleras.
- Más adelante, quizá, un **servidor MCP** para que un asistente responda "¿voy a E1 o a E2?".

## Plan

- [x] Licencia, estructura del paquete, tests y CI

**0. Decisiones previas**

- [ ] Confirmar que **todos** los tranvías a **Vicent Andrés Estellés** salen de Empalme 1. Un usuario habitual lo confirma y la primera tarde de grabación también (3 de 3), pero hacen falta más días: `tools/check.py`.
- [ ] Mirar de qué andén salen los tranvías **Beterò → Lloma Llarga** que pasan por Empalme sin empezar allí (a las 05:50 y a las 07:09 en días laborables). Lo más probable es que sea Empalme 1, porque vienen de atrás. Hasta saberlo, la app dice "no lo sé" cuando son los siguientes. `tools/check.py` lo dirá si salen en el panel de Empalme.
- [x] El motor se escribe en Python.
- [x] Dónde se aloja la web: en Vercel hasta febrero y después en un servidor propio. El navegador no puede leer el panel de Metrovalencia (sus cabeceras CORS están mal), así que hace falta un backend, y en Python es el mismo motor de la CLI. Cloudflare se descarta porque LaLiga bloquea sus IPs durante los partidos.

**1. Que funcione**

- [x] Empalme 1 desde el panel en vivo de Empalme; Empalme 2 desde el horario oficial de la lanzadera.
- [x] Decir `EMPALME 1` o `EMPALME 2` en la CLI (`--json` incluido).
- [x] Ante la duda, decirlo: andén sin confirmar o dos tranvías casi a la vez desde andenes distintos.
- [x] Tests con respuestas reales del panel guardadas, sin tocar la red.
- [ ] Comprobar que la lanzadera cumple el horario, con unos días de grabación (`tools/check.py`). La primera tarde: 3 viajes, uno con unos 3 minutos de retraso.
- [ ] Si la lanzadera se retrasa a menudo, corregir su hora con lo que dicen los paneles en vivo (de vuelta, sale en el de Empalme; parada, el de La Granja se queda clavado).
- [ ] Una semana de prueba en el andén, apuntando cada fallo. Grabar tomas para el vídeo durante esa semana.

**2. La web**

- [x] Backend y página provisional: `/` con el andén en grande y `/api/anden` con el JSON. Sin JavaScript; se recarga sola cada 30 s.
- [ ] El diseño de verdad, a partir de referencias reales (señalética de Metrovalencia, webs que gusten y que no).
- [x] Desplegarla en Vercel: https://e1vse2.vercel.app
- [ ] Comprar `e1vse2.com` antes de imprimir ningún QR, y apuntarlo a la web.
- [ ] En febrero, mudarla a un servidor propio (Ubuntu Server) con su propia IP, sin pasar por Cloudflare. Comprobar antes que el operador da IP pública (sin CGNAT).

**3. Los QR**

- [ ] Que apunten a una ruta del dominio propio (como `e1vse2.com/qr`), para poder redirigirla si algún día cambia la web.
- [ ] Decidir dónde ponerlos: carteles en la universidad, grupos de clase o, con permiso, FGV o la universidad. Sin permiso, nada pegado en la estación.

**4. Lanzamiento**

- [ ] Lanzamiento discreto en círculos cercanos (amigos, clase) para cazar los fallos que quedan, sobre todo si algo de lo que hay que comprobar sigue sin estar claro.
- [ ] Montar el vídeo con las tomas reales del andén.
- [ ] Gran lanzamiento: vídeo y post en los grupos de la universidad, redes y comunidades de proyectos abiertos.

## Comprobar las suposiciones con datos

La regla da por hechas tres cosas que todavía hay que confirmar. Para eso:

```sh
python tools/measure.py   # déjalo grabando días: los paneles de Empalme y La Granja cada 30 s
python tools/check.py     # cuando quieras: lee todo lo grabado y responde
```

`check.py` responde, con todos los días grabados:

1. Si todos los tranvías a Vicent Andrés Estellés salen de Empalme 1. Uno que llega a La Granja sin haber salido antes en el panel de Empalme ha salido de Empalme 2.
2. Qué tranvías a Lloma Llarga aparecen en el panel de Empalme: la lanzadera de vuelta, o uno de paso.
3. Si la lanzadera cumple su horario: su llegada a La Granja frente a su hora de salida, con los retrasos listados.

Las grabaciones se guardan en `data/mediciones/`, un CSV por día, y no se suben a git. Para que grabe semanas, el ordenador tiene que estar encendido. En Windows se puede lanzar al arrancar con el Programador de tareas, o dejarlo en una Raspberry Pi o un servidor barato.

## Desarrollo

```sh
git clone https://github.com/AIAYN-creator/E1vsE2
cd E1vsE2
python -m venv .venv
# Windows: .venv\Scripts\activate · Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

El logo (en negro y en blanco), los favicons y la imagen para compartir están en `src/e1vse2/static/`. Se regeneran con `python tools/make_icons.py --font <fuente muy gruesa>`, que necesita Pillow; la web no.

Para colaborar, mira [CONTRIBUTING.md](CONTRIBUTING.md). Para avisar de un problema de seguridad, [SECURITY.md](SECURITY.md).

## Aviso

Proyecto independiente, sin relación con Metrovalencia ni con FGV. El logo es un pictograma genérico de tranvía, no el de Metrovalencia. Usa los mismos datos públicos que muestra su web, que pueden cambiar sin aviso, llevar retraso o fallar. Tómalo como una ayuda, no como un horario oficial.

## Licencia

[MIT](LICENSE)

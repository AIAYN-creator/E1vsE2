# Desarrollo

[← Volver al README](https://github.com/AIAYN-creator/E1vsE2) · **Castellano** · [Valencià](../va/development.md) · [English](../en/development.md)

- [Preparar el entorno](#preparar-el-entorno)
- [Estructura](#estructura)
- [La web en local](#la-web-en-local)
- [Publicar la web](#publicar-la-web)
- [CI/CD](#cicd)
- [El horario de la lanzadera](#el-horario-de-la-lanzadera)
- [El logo y los iconos](#el-logo-y-los-iconos)
- [Comprobar las suposiciones con datos](#comprobar-las-suposiciones-con-datos)

Para proponer cambios, lee también [CONTRIBUTING.md](../../CONTRIBUTING.md).

## Preparar el entorno

```sh
git clone https://github.com/AIAYN-creator/E1vsE2
cd E1vsE2
python -m venv .venv
# Windows: .venv\Scripts\activate · Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check . && ruff format --check .
```

Los tests no tocan la red: usan respuestas reales del panel guardadas en [`tests/fixtures/`](../../tests/fixtures/). El [CI](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/ci.yml) los pasa con Python 3.10 y 3.13 en cada `push`.

## Estructura

| Ruta | Qué hay |
|---|---|
| [`src/e1vse2/rule.py`](../../src/e1vse2/rule.py) | La regla que decide el andén |
| [`src/e1vse2/metro.py`](../../src/e1vse2/metro.py) | Lectura del panel de «próximos trenes» de Metrovalencia |
| [`src/e1vse2/live.py`](../../src/e1vse2/live.py) | Lectura conjunta de los paneles de Empalme y La Granja |
| [`src/e1vse2/gtfs.py`](../../src/e1vse2/gtfs.py) | Extracción del horario de la lanzadera del GTFS |
| [`src/e1vse2/clock.py`](../../src/e1vse2/clock.py) | La hora de España, corra donde corra el código |
| [`src/e1vse2/cli.py`](../../src/e1vse2/cli.py) | La línea de comandos |
| [`src/e1vse2/web.py`](../../src/e1vse2/web.py) | La web y la API, una app WSGI sin dependencias |
| [`src/e1vse2/evidence.py`](../../src/e1vse2/evidence.py) | El análisis de las grabaciones de los paneles |
| [`app.py`](../../app.py) | El punto de entrada que busca Vercel |
| [`tools/`](../../tools/) | Grabador y su instalador para Windows, análisis de lo grabado, comprobación de la web, actualizador del horario y generador de iconos |

## La web en local

```sh
python -m e1vse2.web
```

Abre <http://localhost:8000>. El puerto se cambia con la variable `PORT`. La API está en <http://localhost:8000/api/anden>.

## Publicar la web

La web está en [Vercel](https://vercel.com) (plan Hobby, gratuito) y se vuelve a publicar con cada `push` a `main`. Para publicarla en otra cuenta:

1. En Vercel, *Add New → Project* e importa el repositorio.
2. *Deploy*. No hace falta configurar nada: Vercel encuentra la app en [`app.py`](../../app.py).

O desde la terminal, con la [Vercel CLI](https://vercel.com/docs/cli):

```sh
vercel login
vercel deploy --prod
```

Como es una app WSGI normal, también funciona en cualquier servidor con Gunicorn, uWSGI o similar apuntando a `app:app`.

## CI/CD

`main` está protegida: los cambios entran por *pull request*, con el CI en verde, sin `push --force` y con un historial lineal.

| Workflow | Cuándo | Qué hace |
|---|---|---|
| [CI](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/ci.yml) | Cada *pull request* y cada `push` a `main` | Lint y tests con Python 3.10 y 3.13; construye el paquete, lo instala en un entorno limpio y comprueba que lleva el horario y los iconos |
| Vercel | Cada `push` a `main` (y una vista previa por *pull request*) | Publica la web |
| [Despliegue](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/deploy.yml) | Cuando Vercel termina de publicar `main`, y cada mañana | Comprueba que la web publicada responde: [`tools/smoke.py`](../../tools/smoke.py) |
| [Horario de la lanzadera](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/timetable.yml) | Cada lunes | Si el horario ha cambiado, abre un *pull request* que se fusiona solo con el CI en verde |
| [Dependabot](../../.github/dependabot.yml) | Cada mes | Propone actualizar las versiones de las Actions |

La comprobación de la web también se puede lanzar a mano: `python tools/smoke.py https://e1vse2.vercel.app`.

## El horario de la lanzadera

El horario va dentro del paquete, en [`src/e1vse2/data/lloma-llarga.json`](../../src/e1vse2/data/lloma-llarga.json). El workflow [Horario de la lanzadera](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/timetable.yml) lo comprueba cada lunes. Si ha cambiado, abre un *pull request* que se fusiona solo cuando el CI está en verde. Se puede lanzar a mano desde GitHub Actions, o en local:

```sh
python tools/update_timetable.py
```

## El logo y los iconos

El logo (en negro y en blanco), los favicons y la imagen para compartir están en [`src/e1vse2/static/`](../../src/e1vse2/static/). El logo se dibuja solo con rectángulos, sin fuentes. Para regenerarlos hace falta Pillow y una fuente muy gruesa para el texto de la imagen para compartir:

```sh
pip install pillow
python tools/make_icons.py --font C:/Windows/Fonts/seguibl.ttf
```

La web enlaza cada icono con una huella de su contenido (`?v=…`), así que los navegadores ven el dibujo nuevo en cuanto cambia.

## Comprobar las suposiciones con datos

La regla da por hechas algunas cosas que todavía hay que confirmar (están en la [hoja de ruta](roadmap.md#0-decisiones-previas)). Para eso se graban los paneles de cuatro paradas: Empalme, la anterior (Palau de Congressos), la siguiente (La Granja) y Campus:

```sh
python tools/measure.py   # déjalo grabando días: los cuatro paneles cada 30 s, de 5 a 23 h
python tools/check.py     # cuando quieras: lee todo lo grabado y responde
```

`check.py` responde, con todos los días grabados:

1. **Si todos los tranvías a Vicent Andrés Estellés salen de Empalme 1.** Uno que llega a La Granja sin haber salido antes en el panel de Empalme ha salido de Empalme 2. Desde el 21 de diciembre de 2026 esto da falsos Empalme 2, porque el panel de Empalme borra los tranvías que van tarde.
2. **Qué tranvías a Lloma Llarga aparecen en el panel de Empalme:** la lanzadera de vuelta, o uno de paso.
3. **Si la lanzadera cumple su horario:** su llegada a La Granja frente a su hora de salida, con los retrasos listados.

Las grabaciones se guardan en `data/mediciones/`, un CSV por día, y no se suben a git.

Para grabar semanas seguidas, lo mejor es que el grabador no dependa de una terminal abierta. En Windows, este script lo deja como tarea programada: arranca al iniciar sesión, sin ventana, y se vuelve a lanzar cada 10 minutos si se ha parado (si ya está grabando, no abre otro):

```powershell
powershell -ExecutionPolicy Bypass -File tools\install_recorder.ps1           # instalar o actualizar
powershell -ExecutionPolicy Bypass -File tools\install_recorder.ps1 -Quitar   # pararlo y borrarlo
```

Solo graba con el ordenador encendido y con internet: si se suspende o se queda sin conexión, el hueco se nota en `check.py` como «sin datos suficientes».

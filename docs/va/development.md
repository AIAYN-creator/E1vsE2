# Desenvolupament

[← Tornar al README](../../README.va.md) · [Castellano](../es/development.md) · **Valencià** · [English](../en/development.md)

- [Preparar l'entorn](#preparar-lentorn)
- [Estructura](#estructura)
- [La web en local](#la-web-en-local)
- [Publicar la web](#publicar-la-web)
- [CI/CD](#cicd)
- [L'horari de la llançadora](#lhorari-de-la-llançadora)
- [El logo i les icones](#el-logo-i-les-icones)
- [Comprovar les suposicions amb dades](#comprovar-les-suposicions-amb-dades)

Per a proposar canvis, llig també la [guia per a contribuir](contributing.md).

## Preparar l'entorn

```sh
git clone https://github.com/AIAYN-creator/E1vsE2
cd E1vsE2
python -m venv .venv
# Windows: .venv\Scripts\activate · Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check . && ruff format --check .
```

Els tests no toquen la xarxa: usen respostes reals del panell guardades a [`tests/fixtures/`](../../tests/fixtures/). El [CI](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/ci.yml) els passa amb Python 3.10 i 3.13 en cada `push`.

## Estructura

| Ruta | Què hi ha |
|---|---|
| [`src/e1vse2/rule.py`](../../src/e1vse2/rule.py) | La regla que decidix l'andana |
| [`src/e1vse2/metro.py`](../../src/e1vse2/metro.py) | Lectura del panell de «pròxims trens» de Metrovalencia |
| [`src/e1vse2/live.py`](../../src/e1vse2/live.py) | Lectura conjunta dels panells d'Empalme i La Granja |
| [`src/e1vse2/gtfs.py`](../../src/e1vse2/gtfs.py) | Extracció de l'horari de la llançadora del GTFS |
| [`src/e1vse2/clock.py`](../../src/e1vse2/clock.py) | L'hora d'Espanya, córrega on córrega el codi |
| [`src/e1vse2/cli.py`](../../src/e1vse2/cli.py) | La línia d'ordres |
| [`src/e1vse2/web.py`](../../src/e1vse2/web.py) | La web i l'API, una app WSGI sense dependències |
| [`src/e1vse2/evidence.py`](../../src/e1vse2/evidence.py) | L'anàlisi de les gravacions dels panells |
| [`app.py`](../../app.py) | El punt d'entrada que busca Vercel |
| [`tools/`](../../tools/) | Gravador i el seu instal·lador per a Windows, anàlisi del que s'ha gravat, comprovació de la web, actualitzador de l'horari i generador d'icones |

## La web en local

```sh
python -m e1vse2.web
```

Obri <http://localhost:8000>. El port es canvia amb la variable `PORT`. L'API està a <http://localhost:8000/api/anden>.

## Publicar la web

La web està a [Vercel](https://vercel.com) (pla Hobby, gratuït) i es torna a publicar amb cada `push` a `main`. Per a publicar-la en un altre compte:

1. A Vercel, *Add New → Project* i importa el repositori.
2. *Deploy*. No cal configurar res: Vercel troba l'app a [`app.py`](../../app.py).

O des del terminal, amb la [Vercel CLI](https://vercel.com/docs/cli):

```sh
vercel login
vercel deploy --prod
```

Com que és una app WSGI normal, també funciona en qualsevol servidor amb Gunicorn, uWSGI o semblant apuntant a `app:app`.

## CI/CD

`main` està protegida: els canvis entren per *pull request*, amb el CI en verd, sense `push --force` i amb un historial lineal.

| Workflow | Quan | Què fa |
|---|---|---|
| [CI](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/ci.yml) | Cada *pull request* i cada `push` a `main` | Lint i tests amb Python 3.10 i 3.13; construïx el paquet, l'instal·la en un entorn net i comprova que porta l'horari i les icones |
| Vercel | Cada `push` a `main` (i una vista prèvia per *pull request*) | Publica la web |
| [Desplegament](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/deploy.yml) | Quan Vercel acaba de publicar `main`, i cada matí | Comprova que la web publicada respon: [`tools/smoke.py`](../../tools/smoke.py) |
| [Horari de la llançadora](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/timetable.yml) | Cada dilluns | Si l'horari ha canviat, obri un *pull request* que es fusiona sol amb el CI en verd |
| [Dependabot](../../.github/dependabot.yml) | Cada mes | Proposa actualitzar les versions de les Actions |

La comprovació de la web també es pot llançar a mà: `python tools/smoke.py https://e1vse2.vercel.app`.

## L'horari de la llançadora

L'horari va dins del paquet, a [`src/e1vse2/data/lloma-llarga.json`](../../src/e1vse2/data/lloma-llarga.json). El workflow [Horari de la llançadora](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/timetable.yml) el comprova cada dilluns. Si ha canviat, obri un *pull request* que es fusiona sol quan el CI està en verd. Es pot llançar a mà des de GitHub Actions, o en local:

```sh
python tools/update_timetable.py
```

## El logo i les icones

El logo (en negre i en blanc), les favicons i la imatge per a compartir estan a [`src/e1vse2/static/`](../../src/e1vse2/static/). El logo es dibuixa només amb rectangles, sense fonts. Per a regenerar-los cal Pillow i una font molt grossa per al text de la imatge per a compartir:

```sh
pip install pillow
python tools/make_icons.py --font C:/Windows/Fonts/seguibl.ttf
```

La web enllaça cada icona amb una empremta del seu contingut (`?v=…`), així que els navegadors veuen el dibuix nou tan bon punt canvia.

## Comprovar les suposicions amb dades

La regla dona per fetes algunes coses que encara cal confirmar (estan al [full de ruta](roadmap.md#0-decisions-prèvies)). Per a això es graven els panells de quatre parades: Empalme, l'anterior (Palau de Congressos), la següent (La Granja) i Campus:

```sh
python tools/measure.py   # deixa'l gravant dies: els quatre panells cada 30 s, de 5 a 23 h
python tools/check.py     # quan vulgues: llig tot el que s'ha gravat i respon
```

`check.py` respon, amb tots els dies gravats:

1. **Si tots els tramvies a Vicent Andrés Estellés ixen d'Empalme 1.** Un que arriba a La Granja sense haver eixit abans al panell d'Empalme ha eixit d'Empalme 2. Des del 21 de desembre de 2026 açò dona falsos Empalme 2, perquè el panell d'Empalme esborra els tramvies que van tard.
2. **Quins tramvies a Lloma Llarga apareixen al panell d'Empalme:** la llançadora de tornada, o un de pas.
3. **Si la llançadora complix l'horari:** la seua arribada a La Granja davant de la seua hora d'eixida, amb els retards llistats.

Les gravacions es guarden a `data/mediciones/`, un CSV per dia, i no es pugen a git.

Per a gravar setmanes seguides, el millor és que el gravador no depenga d'una terminal oberta. En Windows, este script el deixa com a tasca programada: arranca en iniciar sessió, sense finestra, i es torna a llançar cada 10 minuts si s'ha parat (si ja està gravant, no n'obri un altre):

```powershell
powershell -ExecutionPolicy Bypass -File tools\install_recorder.ps1           # instal·lar o actualitzar
powershell -ExecutionPolicy Bypass -File tools\install_recorder.ps1 -Quitar   # parar-lo i esborrar-lo
```

Només grava amb l'ordinador encés i amb internet: si se suspén o es queda sense connexió, el buit es nota en `check.py` com «sin datos suficientes».

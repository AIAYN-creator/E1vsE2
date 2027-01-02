<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="src/e1vse2/static/icon-512.png">
    <img src="src/e1vse2/static/icon-512-light.png" width="112" alt="Logo d'E1vsE2: un tramvia de front">
  </picture>
</p>

<h1 align="center">Empalme 1 o Empalme 2?</h1>

<p align="center">
  Et diu a quina andana has d'anar a Empalme per a pujar cap a Campus (Burjassot) en Metrovalencia.
</p>

<p align="center">
  <a href="https://e1vse2.vercel.app"><img src="https://img.shields.io/badge/web-e1vse2.vercel.app-000?logo=vercel" alt="Web: e1vse2.vercel.app"></a>
  <a href="https://github.com/AIAYN-creator/E1vsE2/actions/workflows/ci.yml"><img src="https://github.com/AIAYN-creator/E1vsE2/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/AIAYN-creator/E1vsE2/actions/workflows/timetable.yml"><img src="https://github.com/AIAYN-creator/E1vsE2/actions/workflows/timetable.yml/badge.svg" alt="Horari de la llançadora"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/depend%C3%A8ncies-0-brightgreen" alt="Sense dependències"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/AIAYN-creator/E1vsE2" alt="Llicència MIT"></a>
</p>

<p align="center">
  <a href="https://github.com/AIAYN-creator/E1vsE2">Castellano</a> · <strong>Valencià</strong> · <a href="README.en.md">English</a>
</p>

---

<p align="center">
  <a href="https://e1vse2.vercel.app"><strong>Obri e1vse2.vercel.app →</strong></a>
</p>

## El problema

A Empalme, el tramvia de la línia 4 cap a Lloma Llarga ix d'**Empalme 2**, i la resta, d'**Empalme 1**. Per a anar a Campus val qualsevol, però el lluminós d'Empalme 1 no anuncia els d'Empalme 2. Quan baixes del metro no saps a quina andana anar.

## En acció

A les **13:37**, el lluminós d'Empalme no anunciava cap tramvia a Vicent Andrés Estellés. E1vsE2 va marcar **Empalme 1 · 13:38** — i va eixir a eixe minut exacte.

| Panell d'Empalme (13:37) | E1vsE2 (13:37:38) |
|---|---|
| ![Panell de pròxims trens a Empalme a les 13:37, amb Fira Valencia i Mas del Rosari i sense Vicent Andrés Estellés](docs/assets/empalme-panel.jpg) | ![Captura d'E1vsE2 que marca Empalme 1 per a Vicent Andrés Estellés, amb eixida a les 13:38](docs/assets/e1vse2-1338.png) |

No és un cas aïllat: del **22 de desembre a l'1 de gener**, el panell d'Empalme va ometre el **62 %** dels tramvies d'Empalme 1 (**606 de 970**), enfront de només **1 de 303** abans de l'avaria.

## Com ho resol

Compara quan ix d'Empalme el pròxim tramvia de cada andana i et diu el primer a què arribes a temps:

- **Empalme 1**, amb el panell en temps real de **La Granja** (la parada següent), restant el temps de viatge: el d'Empalme falla sovint i només s'usa com a respatler.
- **Empalme 2**, amb l'horari oficial de la llançadora —ací sí que és fiable perquè **comença** el recorregut a Empalme i no arrossega retards previs— creuat amb el que apareix al panell quan torna. Comprovat en més de 500 viatges gravats: ~91 % ix quasi a la seua hora.
- Davant del dubte, no aposta: diu «no ho sé» o «qualsevol et val».

Els detalls, a [Com funciona](docs/va/how-it-works.md).

## Ús

Al mòbil, obri **[e1vse2.vercel.app](https://e1vse2.vercel.app)**.

Al terminal, amb Python 3.10 o posterior:

```sh
pip install git+https://github.com/AIAYN-creator/E1vsE2
e1vse2          # EMPALME 2
e1vse2 --json   # la resposta completa, per a scripts i agents d'IA
```

També hi ha una API JSON a [`/api/anden`](https://e1vse2.vercel.app/api/anden). Tot, a [Ús](docs/va/usage.md).

## Estat

En proves: la web i la CLI funcionen, i s'estan comprovant a l'andana. El que falta, al [full de ruta](docs/va/roadmap.md).

## Documentació

| | |
|---|---|
| [Com funciona](docs/va/how-it-works.md) | La regla, les fonts de dades i quan diu «no ho sé» |
| [Ús](docs/va/usage.md) | La web, la CLI, l'API JSON i el significat de cada resposta |
| [Desenvolupament](docs/va/development.md) | Entorn, estructura, publicació, horari, icones i gravacions |
| [Full de ruta](docs/va/roadmap.md) | Què està fet i què falta fins al llançament |
| [Contribuir](docs/va/contributing.md) | Com proposar canvis |
| [Seguretat](docs/va/security.md) | Com avisar d'un problema de seguretat |

## Avís

Projecte independent, sense relació amb Metrovalencia ni amb FGV. El logo és un pictograma genèric de tramvia. Usa les dades públiques de la web de Metrovalencia, que poden canviar, portar retard o fallar: pren-ho com una ajuda, no com un horari oficial.

## Llicència

[MIT](LICENSE) © 2026 AIAYN-creator

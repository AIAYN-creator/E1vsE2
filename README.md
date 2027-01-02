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
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/dependencias-0-brightgreen" alt="Sin dependencias"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/AIAYN-creator/E1vsE2" alt="Licencia MIT"></a>
</p>

<p align="center">
  <strong>Castellano</strong> · <a href="README.va.md">Valencià</a> · <a href="README.en.md">English</a>
</p>

---

<p align="center">
  <a href="https://e1vse2.vercel.app"><strong>Abrir e1vse2.vercel.app →</strong></a>
</p>

## El problema

En Empalme, el tranvía de la línea 4 hacia Lloma Llarga sale de **Empalme 2**, y el resto, de **Empalme 1**. Para ir a Campus vale cualquiera, pero el luminoso de Empalme 1 no anuncia los de Empalme 2. Al bajar del metro no sabes a qué andén ir.

## En acción

A las **13:37**, el luminoso de Empalme no anunciaba ningún tranvía a Vicent Andrés Estellés. E1vsE2 marcó **Empalme 1 · 13:38** — y salió a ese minuto exacto.

| Panel de Empalme (13:37) | E1vsE2 (13:37:38) |
|---|---|
| ![Panel de próximos trenes en Empalme a las 13:37, con Fira Valencia y Mas del Rosari y sin Vicent Andrés Estellés](docs/assets/empalme-panel.jpg) | ![Captura de E1vsE2 que marca Empalme 1 para Vicent Andrés Estellés, con salida a las 13:38](docs/assets/e1vse2-1338.png) |

No es un caso aislado: del **22 de diciembre al 1 de enero**, el panel de Empalme omitió el **62 %** de los tranvías de Empalme 1 (**606 de 970**), frente a solo **1 de 303** antes de la avería.

## Cómo lo resuelve

Compara cuándo sale de Empalme el próximo tranvía de cada andén y te dice el primero al que llegas a tiempo:

- **Empalme 1**, con el panel en tiempo real de **La Granja** (la parada siguiente), restando el tiempo de viaje: el de Empalme falla a menudo y solo se usa como respaldo.
- **Empalme 2**, con el horario oficial de la lanzadera —aquí sí es fiable porque **empieza** su recorrido en Empalme y no arrastra retrasos previos— cruzado con lo que aparece en el panel al volver. Comprobado en más de 500 viajes grabados: ~91 % sale casi a su hora.
- Ante la duda, no apuesta: dice «no lo sé» o «cualquiera te vale».

Los detalles, en [Cómo funciona](docs/es/how-it-works.md).

## Uso

En el móvil, abre **[e1vse2.vercel.app](https://e1vse2.vercel.app)**.

En la terminal, con Python 3.10 o posterior:

```sh
pip install git+https://github.com/AIAYN-creator/E1vsE2
e1vse2          # EMPALME 2
e1vse2 --json   # la respuesta completa, para scripts y agentes de IA
```

También hay una API JSON en [`/api/anden`](https://e1vse2.vercel.app/api/anden). Todo, en [Uso](docs/es/usage.md).

## Estado

En pruebas: la web y la CLI funcionan, y se están comprobando en el andén. Lo que falta, en la [hoja de ruta](docs/es/roadmap.md).

## Documentación

| | |
|---|---|
| [Cómo funciona](docs/es/how-it-works.md) | La regla, las fuentes de datos y cuándo dice «no lo sé» |
| [Uso](docs/es/usage.md) | La web, la CLI, la API JSON y el significado de cada respuesta |
| [Desarrollo](docs/es/development.md) | Entorno, estructura, publicación, horario, iconos y grabaciones |
| [Hoja de ruta](docs/es/roadmap.md) | Qué está hecho y qué falta hasta el lanzamiento |
| [Contribuir](CONTRIBUTING.md) | Cómo proponer cambios |
| [Seguridad](SECURITY.md) | Cómo avisar de un problema de seguridad |

## Aviso

Proyecto independiente, sin relación con Metrovalencia ni con FGV. El logo es un pictograma genérico de tranvía. Usa los datos públicos de la web de Metrovalencia, que pueden cambiar, llevar retraso o fallar: tómalo como una ayuda, no como un horario oficial.

## Licencia

[MIT](LICENSE) © 2026 AIAYN-creator

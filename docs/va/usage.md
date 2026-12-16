# Ús

[← Tornar al README](../../README.va.md) · [Castellano](../es/usage.md) · **Valencià** · [English](../en/usage.md)

- [La web](#la-web)
- [La línia d'ordres](#la-línia-dordres)
- [L'API JSON](#lapi-json)
- [Què significa cada resposta](#què-significa-cada-resposta)

## La web

Obri **[e1vse2.vercel.app](https://e1vse2.vercel.app)** al mòbil. Diu `EMPALME 1` o `EMPALME 2` en gran, amb el tramvia que decidix i l'hora a què ix. S'actualitza sola cada 30 segons, sense JavaScript, i seguix el mode clar o fosc del sistema. Els textos de la web estan en castellà.

## La línia d'ordres

Necessites Python 3.10 o posterior. No té dependències.

```sh
pip install git+https://github.com/AIAYN-creator/E1vsE2
e1vse2
```

```
EMPALME 2
```

Per a scripts i agents d'IA, `--json` dona la resposta completa:

```sh
e1vse2 --json
```

```json
{
  "outcome": "platform",
  "platform": 1,
  "message": "EMPALME 1",
  "first": {"destination": "Fira València", "leaves": "20:22", "minutes": 4.0, "source": "panel"},
  "empalme_1": {"destination": "Fira València", "leaves": "20:22", "minutes": 4.0, "source": "panel"},
  "empalme_2": {"destination": "Ll. Llarga - Terramelar", "leaves": "20:28", "minutes": 9.6, "source": "timetable"}
}
```

El JSON escapa els caràcters no ASCII (`è`), així que es pot redirigir a un fitxer o a un altre programa sense problemes de codificació, també en Windows.

| Codi d'eixida | Significat |
|---|---|
| `0` | Hi ha andana |
| `1` | No hi ha una resposta clara (`tie`, `unknown_platform`, `no_trams`) |
| `3` | No s'ha pogut llegir el panell d'Empalme o falta l'horari (`error`) |

## L'API JSON

```
GET https://e1vse2.vercel.app/api/anden
```

Torna el mateix JSON que `e1vse2 --json`, més `checked_at`, l'hora (d'Espanya) de la comprovació. Respon `503` amb `{"outcome": "error", "message": "..."}` si no pot llegir el panell o l'horari.

La resposta es guarda en memòria cau 20 segons: no cal demanar-la més sovint.

## Què significa cada resposta

| `outcome` | Missatge | Quan |
|---|---|---|
| `platform` | `EMPALME 1` o `EMPALME 2` | El pròxim tramvia té andana coneguda |
| `tie` | Qualsevol et val | N'ixen de les dues andanes amb menys d'un minut de diferència |
| `unknown_platform` | No ho sé | El pròxim tramvia és un l'andana del qual no s'ha confirmat |
| `no_trams` | No ho sé | No hi ha cap tramvia cap a Campus en la pròxima hora |
| `error` | El que ha fallat | No hi ha panell o no hi ha horari |

El camp `message` sempre està en castellà. Cada tramvia (`first`, `empalme_1`, `empalme_2`) indica el destí, l'hora d'eixida d'Empalme (`leaves`), els minuts que falten i d'on ix la dada: `panel` (en directe) o `timetable` (horari). Les raons de cada cas estan a [Com funciona](how-it-works.md#quan-diu-no-ho-sé).

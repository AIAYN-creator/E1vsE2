# Uso

[← Volver al README](https://github.com/AIAYN-creator/E1vsE2) · **Castellano** · [Valencià](../va/usage.md) · [English](../en/usage.md)

- [La web](#la-web)
- [La línea de comandos](#la-línea-de-comandos)
- [La API JSON](#la-api-json)
- [Qué significa cada respuesta](#qué-significa-cada-respuesta)

## La web

Abre **[e1vse2.vercel.app](https://e1vse2.vercel.app)** en el móvil. Dice `EMPALME 1` o `EMPALME 2` en grande, con el tranvía que decide y la hora a la que sale. Se actualiza sola cada 30 segundos, sin JavaScript, y sigue el modo claro u oscuro del sistema.

## La línea de comandos

Necesitas Python 3.10 o posterior. No tiene dependencias.

```sh
pip install git+https://github.com/AIAYN-creator/E1vsE2
e1vse2
```

```
EMPALME 2
```

Para scripts y agentes de IA, `--json` da la respuesta completa:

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

El JSON escapa los caracteres no ASCII (`è`), así que se puede redirigir a un archivo o a otro programa sin problemas de codificación, también en Windows.

| Código de salida | Significado |
|---|---|
| `0` | Hay andén |
| `1` | No hay una respuesta clara (`tie`, `unknown_platform`, `no_trams`) |
| `3` | No se ha podido leer el panel de Empalme o falta el horario (`error`) |

## La API JSON

```
GET https://e1vse2.vercel.app/api/anden
```

Devuelve el mismo JSON que `e1vse2 --json`, más `checked_at`, la hora (de España) de la comprobación. Responde `503` con `{"outcome": "error", "message": "..."}` si no puede leer el panel o el horario.

La respuesta se guarda en caché 20 segundos: no hace falta pedirla más a menudo.

## Qué significa cada respuesta

| `outcome` | Mensaje | Cuándo |
|---|---|---|
| `platform` | `EMPALME 1` o `EMPALME 2` | El próximo tranvía tiene andén conocido |
| `tie` | Cualquiera te vale | Salen de los dos andenes con menos de un minuto de diferencia |
| `unknown_platform` | No lo sé | El próximo tranvía es uno cuyo andén no se ha confirmado |
| `no_trams` | No lo sé | No hay ningún tranvía hacia Campus en la próxima hora |
| `error` | Lo que ha fallado | No hay panel o no hay horario |

Cada tranvía (`first`, `empalme_1`, `empalme_2`) indica su destino, la hora de salida de Empalme (`leaves`), los minutos que faltan y de dónde sale el dato: `panel` (en vivo) o `timetable` (horario). Las razones de cada caso están en [Cómo funciona](how-it-works.md#cuándo-dice-no-lo-sé).

# E1vsE2

**¿Empalme 1 o Empalme 2?** Te dice a qué andén ir en Empalme para subir hacia Campus (Burjassot) en Metrovalencia.

> 🚧 **En desarrollo.** El repositorio tiene la estructura, pero el motor todavía no consulta los tranvías. Ver [Estado](#estado).

## El problema

Desde que Empalme se dividió en dos andenes, el tranvía de L4 hacia **Lloma Llarga - Terramelar** sale de **Empalme 2**, y el resto (Mas del Rosari, Fira València…) de **Empalme 1**.

Si vas a Campus te vale cualquiera. Pero el luminoso de Empalme 1 no anuncia los de Empalme 2, así que bajas del metro sin saber a qué andén ir y, muchas veces, eliges mal.

La web de Metrovalencia tiene el mismo punto ciego: el panel de "próximos trenes" de Empalme no muestra nunca los tranvías de Lloma Llarga.

## Cómo lo resuelve

Todos los tranvías que van a Campus pasan por la estación **Campus**, y su panel sí los muestra todos, con un mismo reloj. Así que:

1. Se consulta el panel de próximos trenes de **Campus**.
2. Se quedan solo los tranvías que **suben** (se descartan los que van hacia Empalme o Dr. Lluch).
3. Se descartan los que ya han pasado por Empalme y no te dará tiempo a coger.
4. El primero que queda decide: si va a **Lloma Llarga → Empalme 2**; si no, **→ Empalme 1**.

```
Próximo hacia Campus: Lloma Llarga, en 4 min
→ Ve a EMPALME 2
(Empalme 1: Mas del Rosari, en 9 min)
```

Solo importa a la ida. A la vuelta, los dos andenes llevan al mismo transbordo con las líneas 1, 2 y 7.

## Uso

Cuando el motor esté listo:

```sh
pip install git+https://github.com/AIAYN-creator/E1vsE2
e1vse2
```

La idea es que tenga tres caras sobre el mismo motor:

- **CLI**, para la terminal, scripts y agentes de IA (con salida JSON).
- **Web móvil**, que se abre con un QR y se lee en dos segundos mientras bajas las escaleras.
- Más adelante, quizá, un **servidor MCP** para que un asistente responda "¿voy a E1 o a E2?".

## Estado

- [x] Licencia, estructura del paquete, tests y CI
- [ ] Leer el panel de próximos trenes de Metrovalencia
- [ ] Decidir E1 / E2 y mostrarlo en la CLI (`--json` incluido)
- [ ] Web móvil + QR
- [ ] Estimar los tranvías que el panel aún no ve (la lanzadera de Lloma Llarga va cada ~20 min)

## Desarrollo

```sh
git clone https://github.com/AIAYN-creator/E1vsE2
cd E1vsE2
python -m venv .venv
# Windows: .venv\Scripts\activate · Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Para colaborar, mira [CONTRIBUTING.md](CONTRIBUTING.md). Para avisar de un problema de seguridad, [SECURITY.md](SECURITY.md).

## Aviso

Proyecto independiente, sin relación con Metrovalencia ni con FGV. Usa los mismos datos públicos que muestra su web, que pueden cambiar sin aviso, llevar retraso o fallar. Tómalo como una ayuda, no como un horario oficial.

## Licencia

[MIT](LICENSE)

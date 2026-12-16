# E1vsE2

**¿Empalme 1 o Empalme 2?** Te dice a qué andén ir en Empalme para subir hacia Campus (Burjassot) en Metrovalencia.

> 🚧 **En desarrollo.** El repositorio tiene la estructura, pero el motor todavía no consulta los tranvías. Ver [Estado](#estado).

## El problema

Desde que Empalme se dividió en dos andenes, el tranvía de L4 hacia **Lloma Llarga - Terramelar** sale de **Empalme 2**, y el resto (Mas del Rosari, Fira València…) de **Empalme 1**.

Si vas a Campus te vale cualquiera. Pero el luminoso de Empalme 1 no anuncia los de Empalme 2, así que bajas del metro sin saber a qué andén ir y, muchas veces, eliges mal.

La web de Metrovalencia tiene el mismo punto ciego: el panel de "próximos trenes" de Empalme no muestra nunca los tranvías de Lloma Llarga.

## Cómo lo resuelve

Todos los tranvías que suben, salgan de E1 o de E2, pasan justo después por **La Granja**, y su panel sí los muestra todos juntos. Así que:

1. Se consulta el panel de próximos trenes de **La Granja**.
2. Se quedan solo los tranvías que **suben** (se descartan los que van hacia Empalme o Dr. Lluch).
3. Se descartan los que llegan a La Granja en 0-1 min: esos ya han salido de Empalme.
4. El primero que queda decide: si va a **Lloma Llarga → Empalme 2**; si no, **→ Empalme 1**.

```
→ EMPALME 2
```

No hace falta calcular tiempos. Los tranvías no se adelantan entre sí, así que **el orden en La Granja es el orden en que salen de Empalme**. El semáforo de antes de La Granja retrasa a todos por igual y no cambia ese orden.

No sirve la parada anterior a Empalme: la lanzadera de Lloma Llarga empieza en Empalme y a menudo espera allí.

Solo importa a la ida. A la vuelta, los dos andenes llevan al mismo transbordo con las líneas 1, 2 y 7.

Si algún día FGV pone un luminoso en Empalme 2 y lo publica en su web, se leerá de ahí directamente. La herramienta seguirá siendo útil, porque desde Empalme 1 no se ve el luminoso de Empalme 2.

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
- [ ] Confirmar en el andén si los tranvías a **Vicent Andrés Estellés** también salen de Empalme 2 (en la web no aparecen en el panel de Empalme, igual que los de Lloma Llarga)
- [ ] Leer el panel de próximos trenes de Metrovalencia
- [ ] Decidir E1 / E2 y mostrarlo en la CLI (`--json` incluido)
- [ ] Web móvil + QR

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

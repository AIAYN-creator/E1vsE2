# E1vsE2

**¿Empalme 1 o Empalme 2?** Te dice a qué andén ir en Empalme para subir hacia Campus (Burjassot) en Metrovalencia.

> 🚧 **En pruebas.** La CLI ya funciona, pero la regla aún no se ha probado en el andén. Ver el [Plan](#plan).

## El problema

Desde que Empalme se dividió en dos andenes, el tranvía de L4 hacia **Lloma Llarga - Terramelar** sale de **Empalme 2**, y el resto (Mas del Rosari, Fira València…) de **Empalme 1**.

Si vas a Campus te vale cualquiera. Pero el luminoso de Empalme 1 no anuncia los de Empalme 2, así que bajas del metro sin saber a qué andén ir y, muchas veces, eliges mal.

La web de Metrovalencia tiene el mismo punto ciego: el panel de "próximos trenes" de Empalme no muestra nunca los tranvías de Lloma Llarga.

## Cómo lo resuelve

Todos los tranvías que suben, salgan de E1 o de E2, pasan justo después por **La Granja**, y su panel sí los muestra todos juntos. Así que:

1. Se consulta el panel de próximos trenes de **La Granja**.
2. Se quedan solo los tranvías que **suben** (se descartan los que van hacia Empalme o Dr. Lluch).
3. Se descartan los que llegan a La Granja en 3 minutos o menos: esos ya han salido de Empalme o no te da tiempo a cogerlos. El margen cubre el trayecto hasta La Granja, que en la práctica dura más de lo que dice el panel aunque el semáforo esté en verde, y el rato de bajar del metro y llegar al andén.
4. El primero que queda decide: si va a **Lloma Llarga → Empalme 2**; si no, **→ Empalme 1**.
5. Ante la duda, no apuesta: si el próximo va a un destino que no conoce, o salen dos a la vez de andenes distintos, lo dice.

```
→ EMPALME 2
```

No hace falta calcular tiempos. Los tranvías no se adelantan entre sí, así que **el orden en La Granja es el orden en que salen de Empalme**. El semáforo de antes de La Granja retrasa a todos por igual y no cambia ese orden.

No sirve la parada anterior a Empalme: la lanzadera de Lloma Llarga empieza en Empalme y a menudo espera allí.

Solo importa a la ida. A la vuelta, los dos andenes llevan al mismo transbordo con las líneas 1, 2 y 7.

Si algún día FGV pone un luminoso en Empalme 2 y lo publica en su web, se leerá de ahí directamente. La herramienta seguirá siendo útil, porque desde Empalme 1 no se ve el luminoso de Empalme 2.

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
{"outcome": "platform", "platform": 2, "message": "EMPALME 2", "source": "La Granja", "margin_minutes": 3,
 "tram": {"line": "4", "destination": "Ll. Llarga - Terramelar", "wait": "6 min", "minutes_to_la_granja": 6}}
```

Si el margen de 3 minutos no te cuadra, prueba otro con `--margen`, por ejemplo `e1vse2 --margen 4`.

`outcome` puede ser `platform` (hay andén), `tie` (salen a la vez de los dos), `unknown_destination`, `no_trams` o `error`. El código de salida es 0 con andén, 1 sin respuesta clara y 3 si no se pudo leer el panel.

La idea es que tenga tres caras sobre el mismo motor:

- **CLI**, para la terminal, scripts y agentes de IA (con salida JSON).
- **Web móvil**, que se abre con un QR y se lee en dos segundos mientras bajas las escaleras.
- Más adelante, quizá, un **servidor MCP** para que un asistente responda "¿voy a E1 o a E2?".

## Medir el trayecto real

¿Cuánto tarda de verdad un tranvía de Empalme a La Granja, con el semáforo? En vez de suponerlo o simularlo, se mide con los propios paneles.

Los tranvías de Empalme 1 aparecen **en los dos paneles**. Si se graban los dos cada 30 segundos, se puede seguir a cada tranvía y ver cuándo desaparece del panel de Empalme (ha salido) y cuándo del de La Granja (ha llegado). La diferencia es el trayecto real, con el semáforo incluido. Con días de datos, son cientos de viajes reales.

**1. Deja el grabador funcionando**, días o semanas:

```sh
python tools/measure.py
```

Graba de 6 a 23 h, cada 30 s, un CSV por día en `data/mediciones/` (no se sube a git). Si lo paras y lo vuelves a lanzar, sigue donde lo dejó. Hace dos peticiones pequeñas por consulta y nunca baja de 20 s entre consultas, para no cargar el servidor de Metrovalencia.

**2. Mide cuánto tardas tú** de bajar del metro al andén del tranvía. Eso no lo sabe ningún panel: con el cronómetro del móvil un par de días basta.

**3. Analiza** siempre que quieras. Lee todo lo grabado hasta ahora, así que cada día que pasa el resultado es más fiable:

```sh
python tools/analyze.py --andando 1.5
```

Te da el trayecto real (mediana, percentil 90 y máximo, también por franja horaria) y un **margen sugerido** para probar con `e1vse2 --margen N`.

Cómo se calcula el margen: la regla compara el número del panel de La Granja con el margen, así que lo que importa es cuánto se adelanta ese panel a la salida real de Empalme. El margen sugerido es ese adelanto en el percentil 90 más lo que tardas andando. Así, 9 de cada 10 veces que la app te mande a un andén, te dará tiempo.

Limitaciones:

- Los paneles dan estimaciones en minutos enteros y se consultan cada 30 s, así que cada viaje tiene un error de ±0,5 min. Con muchos viajes se compensa.
- Los tranvías de Lloma Llarga (E2) no se pueden medir así, porque nunca salen en el panel de Empalme. Se supone que tardan lo mismo, porque a partir de donde se juntan las vías hacen el mismo recorrido.
- Para que grabe semanas, el ordenador tiene que estar encendido. En Windows se puede lanzar al arrancar con el Programador de tareas, o dejarlo en una Raspberry Pi o un servidor barato.

## Plan

- [x] Licencia, estructura del paquete, tests y CI

**0. Decisiones previas**

- [ ] Confirmar en el andén que los tranvías a **Vicent Andrés Estellés** salen de Empalme 1. Por ahora la regla lo supone porque aparecen en el panel de Empalme, que nunca muestra los de Empalme 2.
- [x] El motor se escribe en Python.
- [ ] Decidir dónde se aloja la web. El navegador probablemente no pueda llamar directamente a Metrovalencia (CORS), así que la web irá con un pequeño servidor en Python que use este mismo motor.

**1. Que funcione**

- [x] Leer el panel de La Granja y quedarse con los tranvías que suben.
- [x] Aplicar la regla y decir `EMPALME 1` o `EMPALME 2` en la CLI (`--json` incluido).
- [x] Ante la duda, decirlo: destino desconocido o dos tranvías a la vez desde andenes distintos.
- [x] Tests con respuestas reales del panel guardadas, sin tocar la red.
- [x] Grabador y análisis para medir el trayecto real ([Medir el trayecto real](#medir-el-trayecto-real)).
- [ ] Dejar el grabador funcionando semanas y fijar el margen con los datos. Si cambia mucho según la hora, que la regla use un margen por franja horaria.
- [ ] Una semana de prueba en el andén, apuntando cada fallo. Grabar tomas para el vídeo durante esa semana.

**2. La web**

- [ ] Una sola pantalla con el andén en grande, que cargue rápido con mala cobertura.
- [ ] Desplegarla en un dominio propio y definitivo (por ejemplo, `e1vse2.com`).

**3. Los QR**

- [ ] Que apunten a una ruta del dominio propio (como `e1vse2.com/qr`), para poder redirigirla si algún día cambia la web.
- [ ] Decidir dónde ponerlos: carteles en la universidad, grupos de clase o, con permiso, FGV o la universidad. Sin permiso, nada pegado en la estación.

**4. Lanzamiento**

- [ ] Lanzamiento discreto en círculos cercanos (amigos, clase) para cazar los fallos que quedan, sobre todo si la regla de Vicent Andrés Estellés no está clara.
- [ ] Montar el vídeo con las tomas reales del andén.
- [ ] Gran lanzamiento: vídeo y post en los grupos de la universidad, redes y comunidades de proyectos abiertos.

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

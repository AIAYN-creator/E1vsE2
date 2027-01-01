# Cómo funciona

[← Volver al README](https://github.com/AIAYN-creator/E1vsE2) · **Castellano** · [Valencià](../va/how-it-works.md) · [English](../en/how-it-works.md)

- [El problema](#el-problema)
- [La regla](#la-regla)
- [Las fuentes de datos](#las-fuentes-de-datos)
- [Lo que sabemos de los datos](#lo-que-sabemos-de-los-datos)
- [Cuándo dice «no lo sé»](#cuándo-dice-no-lo-sé)
- [Cómo se cuida a Metrovalencia](#cómo-se-cuida-a-metrovalencia)

## El problema

Desde que Empalme se dividió en dos andenes, el tranvía de la línea 4 hacia **Lloma Llarga - Terramelar** sale de **Empalme 2**, y el resto (Mas del Rosari, Fira València, Vicent Andrés Estellés) de **Empalme 1**. Para ir a Campus (Burjassot) vale cualquiera.

El luminoso de Empalme 1 no anuncia los tranvías de Empalme 2, así que al bajar del metro no sabes a qué andén ir. La web de Metrovalencia tiene el mismo punto ciego: su panel de «próximos trenes» de Empalme solo muestra la lanzadera de Lloma Llarga un rato antes, mientras vuelve hacia Empalme, y deja de mostrarla cuando ya espera en el andén.

Solo importa a la ida. A la vuelta, los dos andenes llevan al mismo transbordo con las líneas 1, 2 y 7.

## La regla

Se compara **cuándo sale de Empalme** el próximo tranvía de cada andén, y gana el primero al que todavía te da tiempo a llegar:

```
E1: Fira València, sale a las 20:22   (panel en vivo)
E2: Lloma Llarga, sale a las 20:28    (horario)
→ EMPALME 1
```

- Un tranvía que el panel marca a «0 min» ya se está yendo y no cuenta. No hace falta ajustar nada más: si se te escapa la lanzadera, el siguiente es seguro de Empalme 1, porque ella pasa cada 20 minutos; si se te escapa el de Empalme 1, vuelves a preguntar.
- Mira hasta una hora por delante, porque de noche los tranvías a Campus pasan cada 20 minutos o más.
- La lanzadera del horario solo cuenta hasta donde llega el panel en ese momento (unos 20 minutos de día y más de 40 de noche). Más allá, un tranvía de Empalme 1 podría salir antes sin estar todavía en el panel.

El código está en [`src/e1vse2/rule.py`](../../src/e1vse2/rule.py).

## Las fuentes de datos

| Andén | Fuente | Por qué es fiable |
|---|---|---|
| **Empalme 1** | El panel de «próximos trenes» de La Granja, la parada siguiente, menos los 3 minutos que se tarda en llegar | Sigue a cada tranvía en tiempo real, también a los que van tarde |
| **Empalme 2** | El [horario oficial en GTFS](https://www.metrovalencia.es/google_transit_feed/google_transit.zip) de la lanzadera de Lloma Llarga | La lanzadera **empieza** su recorrido en Empalme, así que no arrastra retrasos y casi siempre sale a su hora |

El panel de Empalme se lee a la vez: de él salen los tranvías a Lloma Llarga, y sustituye al de La Granja si este no responde o no anuncia ningún tranvía de Empalme 1.

Los paneles son los mismos que usa la web de Metrovalencia. No hay una API pública: se lee la respuesta que su web pide a su propio servidor ([`src/e1vse2/metro.py`](../../src/e1vse2/metro.py)). Un navegador no puede pedirla directamente porque las cabeceras CORS de Metrovalencia están mal formadas, así que la web necesita su propio servidor.

El horario se extrae del GTFS ([`src/e1vse2/gtfs.py`](../../src/e1vse2/gtfs.py)). La web lo lleva dentro del paquete y GitHub Actions lo actualiza cada semana. La CLI lo descarga y lo guarda en la caché del usuario (unos 12 KB) durante una semana.

## Lo que sabemos de los datos

- **El panel de Empalme no siempre va en tiempo real.** Desde la noche del 21 de diciembre de 2026 da a los tranvías de Empalme 1 la hora del horario, y borra a los que van tarde antes de que pasen. El de La Granja los sigue viendo. Del 22 de diciembre al 1 de enero, el 62 % de los tranvías de Empalme 1 que llegaron a La Granja (606 de 970) ya no estaban en el panel de Empalme cuando pasaron; del 16 al 20, solo 1 de 303. Con los días grabados del 16 al 26, usar La Granja sube los aciertos del 83 % al 91 % en los días afectados y los deja igual, en torno al 92 %, en los demás. La hora real de paso también se calcula con el panel de La Granja, así que la comparación la favorece un poco.
- **La lanzadera en el panel.** El panel de Empalme la muestra mientras vuelve de Lloma Llarga, de unos 14 a 8 minutos antes de su salida, y deja de mostrarla cuando espera en Empalme 2. Por eso, si un tranvía a Lloma Llarga del panel coincide con una salida del horario, se reconoce como la lanzadera.
- **La lanzadera a veces se retrasa.** De 515 viajes grabados del 16 de diciembre al 1 de enero, el 9 % salió unos 2 minutos tarde o más. La app no puede verlo en los paneles, así que en esos casos la da por perdida antes de tiempo.
- **De Empalme 1 a La Granja se tardan unos 3 minutos, en hora punta o fuera de ella.** Es la mediana del 16 al 20 de diciembre, con el panel de Empalme en tiempo real, sin diferencias claras entre las horas punta y el resto del día. Ese fin de semana salió algo más, entre 3 y 4. Desde Palau de Congressos, la parada anterior a Empalme, hasta La Granja son de 4 a 5 minutos a cualquier hora, aunque eso solo se ha grabado en Navidad (del 27 de diciembre al 1 de enero). Los paneles cuentan minutos enteros, así que no dan para más precisión.
- **El primero que sale es el primero que llega a Campus.** De La Granja a Campus, los tranvías de los dos andenes tardan de 2 a 3 minutos; si hay diferencia, es menor de lo que los paneles pueden medir. En 330 de 332 parejas de tranvías seguidos de andenes distintos, el primero en pasar por La Granja fue también el primero en llegar a Campus.
- **El horario.** En un día laborable la lanzadera sale de Empalme a las **:08, :28 y :48**, de 06:22 a 22:33. Los fines de semana y en fiestas, cada 30 minutos la mayor parte del día; los sábados a primera hora, cada 40.
- **Lo que el GTFS no sabe.** Empalme es una sola parada: no separa los dos andenes. La lanzadera se reconoce porque sus viajes empiezan en Empalme y acaban en Lloma Llarga. Algunos tranvías de Empalme 1, como los de Fira València, no aparecen en el GTFS; por eso Empalme 1 sale del panel en vivo.
- **Lo que falta por confirmar** está en la [hoja de ruta](roadmap.md#0-decisiones-previas) y se comprueba con las [grabaciones de los paneles](development.md#comprobar-las-suposiciones-con-datos).

## Cuándo dice «no lo sé»

Ante la duda, no apuesta:

- **«No lo sé»**, si el próximo tranvía es uno cuyo andén nadie ha confirmado, como los que vienen de Beterò y siguen hasta Lloma Llarga.
- **«Cualquiera te vale»**, si salen de los dos andenes con menos de un minuto de diferencia.
- **«No veo ningún tranvía»**, si no hay ninguno hacia Campus en la próxima hora.

## Cómo se cuida a Metrovalencia

Cada uno de los dos paneles se consulta como mucho una vez cada 20 segundos, tenga la web los usuarios que tenga. Las respuestas llevan `s-maxage=20`, así que la CDN de Vercel sirve a todos los demás desde su caché. Las peticiones se identifican con un `User-Agent` propio que enlaza a este repositorio.

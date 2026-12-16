# Cómo colaborar

**Castellano** · [Valencià](docs/va/contributing.md) · [English](docs/en/contributing.md)

¡Gracias por querer echar una mano! Si sufres Empalme cada mañana, tu experiencia ya vale: un issue que diga "hoy me ha mandado a E1 y el primero ha salido de E2" es una contribución útil.

## Antes de empezar

- **Cambios pequeños** (erratas, docs, un bug claro): abre el pull request directamente.
- **Cambios grandes** (una web nueva, otra fuente de datos, cambiar la lógica de decisión): abre antes un issue para hablarlo, así nadie trabaja en balde.

## Preparar el entorno

```sh
git clone https://github.com/AIAYN-creator/E1vsE2
cd E1vsE2
python -m venv .venv
# Windows: .venv\Scripts\activate · Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
```

Antes de mandar nada, que pase lo mismo que en el CI:

```sh
ruff check .
ruff format .
pytest
```

## Reglas del proyecto

- **Sin dependencias en tiempo de ejecución.** Solo librería estándar de Python. Si crees que hace falta una, justifícalo en un issue.
- **Los tests no tocan la red.** Guarda respuestas reales del panel como fixtures en `tests/` y prueba contra ellas. La web de Metrovalencia puede caerse o cambiar, y el CI no debe depender de eso.
- **Respeta el servidor de Metrovalencia.** Nada de bucles que consulten cada segundo: cachea las respuestas (con unos 20 s basta) y no hagas más peticiones de las necesarias.
- **Mejor callar que inventar.** Si el panel no responde o los datos no cuadran, la herramienta tiene que decirlo, no dar una respuesta que parezca buena. Las estimaciones se marcan como estimaciones.
- **Los textos para el usuario, en español** (y en valenciano, si alguien se anima). Código, comentarios y mensajes de commit, en inglés.

## Pull requests

- `main` está protegida: todo entra por pull request, con el CI en verde y un historial lineal (se fusiona con *rebase* o *squash*, nunca con un commit de merge).
- Uno por cambio. Si arreglas dos cosas, mejor dos PRs.
- Commits pequeños que se entiendan solos. El asunto dice qué cambia (`Area: what changed`) y el cuerpo explica por qué.
- Si el cambio se ve (CLI o web), añade una captura o la salida de la terminal.

## Conducta

Trata a los demás como te gustaría que te trataran en el andén a las 8 de la mañana: con paciencia. Críticas al código sí, a las personas no.

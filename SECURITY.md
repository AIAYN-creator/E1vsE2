# Seguridad

**Castellano** · [Valencià](docs/va/security.md) · [English](docs/en/security.md)

## Cómo avisar de un problema

**No abras un issue público.** Usa el aviso privado de GitHub: pestaña **Security → [Report a vulnerability](https://github.com/AIAYN-creator/E1vsE2/security/advisories/new)** de este repositorio.

Cuenta qué has encontrado, cómo reproducirlo y qué impacto crees que tiene. Intentaré responder en una semana. Este es un proyecto personal sin equipo detrás, así que ten un poco de paciencia.

## Qué entra

- Código de este repositorio que pueda ejecutar algo no previsto, filtrar datos o tumbar el servicio.
- Formas de que la herramienta dé una respuesta falsa a propósito (por ejemplo, manipulando lo que lee del panel).
- En la [web](https://e1vse2.vercel.app) y los QR: cualquier forma de redirigir a la gente a otra página.

## Qué no entra

- Fallos o caídas de la web de Metrovalencia: eso es cosa de FGV.
- Que un dato llegue con retraso o sea impreciso: es un bug normal, abre un issue.

## Un aviso sobre los QR

El único QR oficial de este proyecto será el que enlace este repositorio. Si ves en una estación un QR de E1vsE2 que lleva a otra dirección, no lo uses y avísanos.

## Versiones con soporte

Solo la última versión de la rama `main`.

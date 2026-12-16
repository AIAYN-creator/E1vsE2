# Com col·laborar

[← Tornar al README](../../README.va.md) · [Castellano](../../CONTRIBUTING.md) · **Valencià** · [English](../en/contributing.md)

Gràcies per voler donar una mà! Si patixes Empalme cada matí, la teua experiència ja val: una *issue* que diga «hui m'ha enviat a E1 i el primer ha eixit d'E2» és una contribució útil.

## Abans de començar

- **Canvis xicotets** (errades, documentació, un error clar): obri el *pull request* directament.
- **Canvis grans** (una web nova, una altra font de dades, canviar la lògica de decisió): obri abans una *issue* per a parlar-ne, així ningú treballa en va.

## Preparar l'entorn

```sh
git clone https://github.com/AIAYN-creator/E1vsE2
cd E1vsE2
python -m venv .venv
# Windows: .venv\Scripts\activate · Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
```

Abans d'enviar res, que passe el mateix que al CI:

```sh
ruff check .
ruff format .
pytest
```

Més detalls a la [guia de desenvolupament](development.md).

## Regles del projecte

- **Sense dependències en temps d'execució.** Només la biblioteca estàndard de Python. Si creus que en cal una, justifica-ho en una *issue*.
- **Els tests no toquen la xarxa.** Guarda respostes reals del panell com a *fixtures* a `tests/` i prova-hi contra. La web de Metrovalencia pot caure o canviar, i el CI no ha de dependre d'això.
- **Respecta el servidor de Metrovalencia.** Res de bucles que consulten cada segon: guarda les respostes en memòria cau (amb uns 20 s n'hi ha prou) i no faces més peticions de les necessàries.
- **Millor callar que inventar.** Si el panell no respon o les dades no quadren, l'eina ho ha de dir, no donar una resposta que semble bona. Les estimacions es marquen com a estimacions.
- **Els textos per a l'usuari, en castellà** (i en valencià, si algú s'anima). El codi, els comentaris i els missatges de *commit*, en anglés.

## Pull requests

- `main` està protegida: tot entra per *pull request*, amb el CI en verd i un historial lineal (es fusiona amb *rebase* o *squash*, mai amb un *commit* de *merge*).
- Un per canvi. Si arregles dues coses, millor dos *pull requests*.
- *Commits* xicotets que s'entenguen sols. L'assumpte diu què canvia (`Area: what changed`) i el cos explica per què.
- Si el canvi es veu (CLI o web), afig una captura o l'eixida del terminal.

## Conducta

Tracta els altres com t'agradaria que et tractaren a l'andana a les 8 del matí: amb paciència. Crítiques al codi sí; a les persones, no.

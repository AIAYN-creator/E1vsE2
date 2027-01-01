# Com funciona

[← Tornar al README](../../README.va.md) · [Castellano](../es/how-it-works.md) · **Valencià** · [English](../en/how-it-works.md)

- [El problema](#el-problema)
- [La regla](#la-regla)
- [Les fonts de dades](#les-fonts-de-dades)
- [El que sabem de les dades](#el-que-sabem-de-les-dades)
- [Quan diu «no ho sé»](#quan-diu-no-ho-sé)
- [Com es cuida Metrovalencia](#com-es-cuida-metrovalencia)

## El problema

Des que Empalme es va dividir en dues andanes, el tramvia de la línia 4 cap a **Lloma Llarga - Terramelar** ix d'**Empalme 2**, i la resta (Mas del Rosari, Fira València, Vicent Andrés Estellés) d'**Empalme 1**. Per a anar a Campus (Burjassot) val qualsevol.

El lluminós d'Empalme 1 no anuncia els tramvies d'Empalme 2, així que quan baixes del metro no saps a quina andana anar. La web de Metrovalencia té el mateix punt cec: el seu panell de «pròxims trens» d'Empalme només mostra la llançadora de Lloma Llarga una estona abans, mentre torna cap a Empalme, i deixa de mostrar-la quan ja espera a l'andana.

Només importa a l'anada. A la tornada, les dues andanes porten al mateix transbord amb les línies 1, 2 i 7.

## La regla

Es compara **quan ix d'Empalme** el pròxim tramvia de cada andana, i guanya el primer a què encara tens temps d'arribar:

```
E1: Fira València, ix a les 20:22   (panell en directe)
E2: Lloma Llarga, ix a les 20:28    (horari)
→ EMPALME 1
```

- Un tramvia que el panell marca a «0 min» ja se'n va i no compta. No cal ajustar res més: si se t'escapa la llançadora, el següent és segur d'Empalme 1, perquè ella passa cada 20 minuts; si se t'escapa el d'Empalme 1, tornes a preguntar.
- Mira fins a una hora per davant, perquè de nit els tramvies a Campus passen cada 20 minuts o més.
- La llançadora de l'horari només compta fins on arriba el panell en eixe moment (uns 20 minuts de dia i més de 40 de nit). Més enllà, un tramvia d'Empalme 1 podria eixir abans sense estar encara al panell.

El codi està a [`src/e1vse2/rule.py`](../../src/e1vse2/rule.py).

## Les fonts de dades

| Andana | Font | Per què és fiable |
|---|---|---|
| **Empalme 1** | El panell de «pròxims trens» de La Granja, la parada següent, menys els 3 minuts que es tarda a arribar-hi | Seguix cada tramvia en temps real, també els que van tard |
| **Empalme 2** | L'[horari oficial en GTFS](https://www.metrovalencia.es/google_transit_feed/google_transit.zip) de la llançadora de Lloma Llarga | La llançadora **comença** el recorregut a Empalme, així que no arrossega retards i quasi sempre ix a la seua hora |

El panell d'Empalme es llig alhora: d'ell ixen els tramvies a Lloma Llarga, i substituïx el de La Granja si este no respon o no anuncia cap tramvia d'Empalme 1.

Els panells són els mateixos que usa la web de Metrovalencia. No hi ha una API pública: es llig la resposta que la seua web demana al seu propi servidor ([`src/e1vse2/metro.py`](../../src/e1vse2/metro.py)). Un navegador no la pot demanar directament perquè les capçaleres CORS de Metrovalencia estan mal formades, així que la web necessita el seu propi servidor.

L'horari s'extrau del GTFS ([`src/e1vse2/gtfs.py`](../../src/e1vse2/gtfs.py)). La web el porta dins del paquet i GitHub Actions l'actualitza cada setmana. La CLI el descarrega i el guarda en la memòria cau de l'usuari (uns 12 KB) durant una setmana.

## El que sabem de les dades

- **El panell d'Empalme no sempre va en temps real.** Des de la nit del 21 de desembre de 2026 dona als tramvies d'Empalme 1 l'hora de l'horari, i esborra els que van tard abans que passen. El de La Granja els continua veient. Del 22 de desembre a l'1 de gener, el 62 % dels tramvies d'Empalme 1 que van arribar a La Granja (606 de 970) ja no estaven al panell d'Empalme quan van passar; del 16 al 20, només 1 de 303. Amb els dies gravats del 16 al 26, usar La Granja puja els encerts del 83 % al 91 % en els dies afectats i els deixa igual, al voltant del 92 %, en els altres. L'hora real de pas també es calcula amb el panell de La Granja, així que la comparació l'afavorix un poc.
- **La llançadora al panell.** El panell d'Empalme la mostra mentre torna de Lloma Llarga, d'uns 14 a 8 minuts abans de l'eixida, i deixa de mostrar-la quan espera a Empalme 2. Per això, si un tramvia a Lloma Llarga del panell coincideix amb una eixida de l'horari, es reconeix com la llançadora.
- **La llançadora a vegades es retarda.** De 515 viatges gravats del 16 de desembre a l'1 de gener, el 9 % va eixir uns 2 minuts tard o més. L'app no ho pot veure als panells, així que en eixos casos la dona per perduda abans d'hora.
- **D'Empalme 1 a La Granja es tarden uns 3 minuts, en hora punta o fora d'ella.** És la mediana del 16 al 20 de desembre, amb el panell d'Empalme en temps real, sense diferències clares entre les hores punta i la resta del dia. Aquell cap de setmana va eixir una mica més, entre 3 i 4. Des de Palau de Congressos, la parada anterior a Empalme, fins a La Granja són de 4 a 5 minuts a qualsevol hora, encara que això només s'ha gravat per Nadal (del 27 de desembre a l'1 de gener). Els panells compten minuts sencers, així que no donen per a més precisió.
- **El primer que ix és el primer que arriba a Campus.** De La Granja a Campus, els tramvies de les dues andanes tarden de 2 a 3 minuts; si hi ha diferència, és menor del que els panells poden mesurar. En 330 de 332 parelles de tramvies seguits d'andanes diferents, el primer a passar per La Granja va ser també el primer a arribar a Campus.
- **L'horari.** En un dia feiner la llançadora ix d'Empalme a les **:08, :28 i :48**, de 06:22 a 22:33. Els caps de setmana i en festes, cada 30 minuts la major part del dia; els dissabtes a primera hora, cada 40.
- **El que el GTFS no sap.** Empalme és una sola parada: no separa les dues andanes. La llançadora es reconeix perquè els seus viatges comencen a Empalme i acaben a Lloma Llarga. Alguns tramvies d'Empalme 1, com els de Fira València, no apareixen al GTFS; per això Empalme 1 ix del panell en directe.
- **El que falta per confirmar** està al [full de ruta](roadmap.md#0-decisions-prèvies) i es comprova amb les [gravacions dels panells](development.md#comprovar-les-suposicions-amb-dades).

## Quan diu «no ho sé»

Davant del dubte, no aposta:

- **«No ho sé»**, si el pròxim tramvia és un l'andana del qual ningú ha confirmat, com els que venen de Beterò i continuen fins a Lloma Llarga.
- **«Qualsevol et val»**, si n'ixen de les dues andanes amb menys d'un minut de diferència.
- **«No veig cap tramvia»**, si no n'hi ha cap cap a Campus en la pròxima hora.

La web mostra estos missatges en castellà.

## Com es cuida Metrovalencia

Cada un dels dos panells es consulta com a molt una vegada cada 20 segons, tinga la web els usuaris que tinga. Les respostes porten `s-maxage=20`, així que la CDN de Vercel servix tots els altres des de la seua memòria cau. Les peticions s'identifiquen amb un `User-Agent` propi que enllaça a este repositori.

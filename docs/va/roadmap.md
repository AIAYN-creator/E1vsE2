# Full de ruta

[← Tornar al README](../../README.va.md) · [Castellano](../es/roadmap.md) · **Valencià** · [English](../en/roadmap.md)

- [0. Decisions prèvies](#0-decisions-prèvies)
- [1. Que funcione](#1-que-funcione)
- [2. La web](#2-la-web)
- [3. Els QR](#3-els-qr)
- [4. Llançament](#4-llançament)
- [Més avant](#més-avant)

## 0. Decisions prèvies

- [x] El motor s'escriu en Python, sense dependències.
- [x] La web s'allotja a Vercel fins al febrer de 2027 i després en un servidor propi. Cal un servidor perquè el navegador no pot llegir el panell de Metrovalencia (les seues capçaleres CORS estan mal), i en Python és el mateix motor de la CLI. Cloudflare es descarta perquè LaLiga bloqueja les seues IP durant els partits.
- [ ] Confirmar que **tots** els tramvies a **Vicent Andrés Estellés** ixen d'Empalme 1. Un usuari habitual ho confirma, i les gravacions d'abans de l'avaria del panell també: 169 de 170 del 16 al 20 de desembre, i el que falta coincidix amb una estona en què el panell d'Empalme es va quedar congelat. Des del 21 eixe panell ja no servix per a comprovar-ho; ara es grava Palau de Congressos, la parada anterior, per on passen els d'Empalme 1: del 27 de desembre a l'1 de gener, els 163 que es van poder comprovar havien passat per allí.
- [ ] Veure de quina andana ixen els tramvies **Beterò → Lloma Llarga** que passen per Empalme sense començar-hi (a les 05:50 i a les 07:09 en dies feiners, a les 05:47 en els feiners de Nadal, a les 05:45 els dissabtes i a les 08:06 els diumenges i festius). Les gravacions confirmen que passen, però no l'andana. A Palau de Congressos, la parada anterior, els quatre que van coincidir amb les seues gravacions apareixen just abans d'Empalme: cap a les 05:46 el 28, el 30 i el 31 de desembre, i a les 08:04 l'1 de gener. La llançadora no hi apareix mai. Així que venen de darrere, com els d'Empalme 1, i el més probable és que eixa siga la seua andana. **Falta veure-ho a l'andana** abans de llevar el «no ho sé» de [`rule.py`](../../src/e1vse2/rule.py); fins aleshores, l'app ho diu quan són els següents.

Les dues es comproven amb [`tools/check.py`](development.md#comprovar-les-suposicions-amb-dades).

## 1. Que funcione

- [x] Empalme 1 des del panell en directe de La Granja, perquè el d'Empalme a vegades dona l'horari; Empalme 2 des de l'horari oficial de la llançadora.
- [x] `EMPALME 1` o `EMPALME 2` a la CLI, amb eixida JSON.
- [x] Davant del dubte, dir-ho: andana sense confirmar, o dos tramvies quasi alhora des d'andanes diferents.
- [x] Tests amb respostes reals del panell guardades, sense tocar la xarxa.
- [x] Respondre també de nit, quan els tramvies passen cada 20 minuts o més.
- [x] Comprovar amb uns quants dies de gravació que la llançadora complix l'horari. Del 16 de desembre a l'1 de gener: 515 viatges, i el 9 % va arribar a La Granja 2 minuts o més tard del normal (el normal són 2,5 des de la seua hora d'eixida; el que més, 9).
- [ ] Si la llançadora es retarda sovint, corregir-ne l'hora amb dades en directe. Amb el panell de La Granja no es pot: la deixa clavada en «2 min» mentre espera a Empalme, però també quan ja ha eixit. Tractar-la com «encara a Empalme» va empitjorar els encerts o els va deixar igual amb tots els marges provats.
- [x] Veure amb el panell de Campus quina andana deixa abans allí: la del tramvia que ix primer. Des de La Granja, les dues [tarden més o menys el mateix](how-it-works.md#el-que-sabem-de-les-dades).
- [x] Comprovar si els 3 minuts d'Empalme 1 a La Granja canvien segons l'hora: no hi ha diferències clares, així que es queden. Falta repetir-ho amb Palau de Congressos en feiners normals, perquè de moment només s'ha gravat per Nadal.
- [ ] Mesurar els encerts amb Palau de Congressos com a referència independent de La Granja.
- [ ] Una setmana de prova a l'andana, apuntant cada fallada i gravant preses per al vídeo.

## 2. La web

- [x] `/` amb l'andana en gran i [`/api/anden`](usage.md#lapi-json) amb el JSON. Sense JavaScript; es recarrega sola cada 30 s.
- [x] Disseny per a mòbil, en mode clar i fosc.
- [x] Logo, favicons i imatge per a compartir.
- [x] Publicada a Vercel: <https://e1vse2.vercel.app>
- [ ] Comprar `e1vse2.com` abans d'imprimir cap QR, i apuntar-lo a la web.
- [ ] Al febrer de 2027, mudar-la a un servidor propi (Ubuntu Server) amb la seua pròpia IP, sense passar per Cloudflare. Abans, comprovar que l'operador dona IP pública (sense CGNAT).

## 3. Els QR

- [ ] Que apunten a una ruta del domini propi (com `e1vse2.com/qr`), per a poder redirigir-la si algun dia canvia la web. Mai a `vercel.app`.
- [ ] Decidir on posar-los: cartells a la universitat, grups de classe o, amb permís, FGV o la universitat. Sense permís, res apegat a l'estació.

## 4. Llançament

- [ ] Llançament discret en cercles pròxims (amics, classe) per a caçar les fallades que queden.
- [ ] Muntar el vídeo amb les preses reals de l'andana.
- [ ] Gran llançament: vídeo i publicació als grups de la universitat, xarxes i comunitats de projectes oberts.

## Més avant

- Publicar les gravacions cada mes, com a fitxers d'una *release* de GitHub, perquè qualsevol puga estudiar la puntualitat sense gravar setmanes. Fora de l'historial de git, que no pare de créixer.
- Un servidor MCP perquè un assistent d'IA responga «vaig a E1 o a E2?».
- Si FGV posa un lluminós a Empalme 2 i el publica a la seua web, llegir-lo directament. L'eina continuarà sent útil, perquè des d'Empalme 1 no es veu el lluminós d'Empalme 2.

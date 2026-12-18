# 7. Implementació del software (Pregunta 11)

## 7.1. Abast de la implementació

En aquesta fase s'ha desenvolupat una implementació parcial del sistema SeniorLife centrada en el CU10, «Consultar les dades de salut d'un familiar». L'enunciat permet entregar un mòdul parcial amb una funcionalitat força completada i especifica la necessitat de documentar els contractes o interfícies i els patrons de disseny introduïts. El prototip incorpora una interfície web, una capa de lògica de negoci i una base de dades relacional.

L'actor principal és el familiar. El sistema permet seleccionar una persona autoritzada, recuperar les dades disponibles i consultar les constants vitals, l'activitat física i el descans. També permet consultar la posologia de la medicació (CU12, extensió del CU10) i l'estat simulat dels dispositius. S'han previst els escenaris alternatius del DCUS: manca de permisos (3a), absència de dades (4a), error de recuperació (4b), monitoratge desactivat (5a) i medicació no autoritzada (6a.4).

El CU01 i el CU06 es mantenen com a prototips visuals de la P10 i no formen part de l'abast funcional d'aquesta versió. Totes les persones, mesures i pautes mèdiques són fictícies.

## 7.2. Tecnologies utilitzades

| Tecnologia | Finalitat |
|---|---|
| Python 3 | Lògica de negoci, repositori i generació de dades. |
| Flask | Framework web, rutes HTTP i sessions de demostració. |
| SQLite | Persistència local de les dades i els permisos. |
| Jinja, HTML i CSS | Vistes dinàmiques i disseny responsive. |
| JavaScript i SVG | Gràfics temporals sense serveis externs. |
| pytest | Proves unitàries, de persistència i d'integració HTTP. |

## 7.3. Arquitectura del software

S'ha separat la interfície gràfica, el controlador, la lògica de negoci i la persistència. El controlador obté l'identificador del familiar a partir de la sessió de demostració, interpreta la petició i invoca les operacions de ServeiSalut. El servei comprova els permisos abans d'accedir a les dades, aplica els filtres temporals i calcula els estadístics. El repositori centralitza les consultes SQL parametritzades. El controlador envia els resultats autoritzats a les plantilles Jinja, que construeixen la resposta HTML. Les sèries dels gràfics també es poden obtenir a través d'un endpoint JSON subjecte a les mateixes comprovacions.

[Inserir Figura_7_1_arquitectura.png]

*Figura 7.1. Arquitectura del prototip funcional de SeniorLife. Font: elaboració pròpia.*

## 7.4. Patrons de disseny

**Model–View–Controller (MVC).** El model està constituït per ServeiSalut, Repositori i SQLite; les vistes són les plantilles Jinja i els recursos estàtics; el controlador resideix a app/__init__.py. Aquesta separació evita barrejar les consultes SQL i les regles de negoci amb la presentació.

**Repository.** La classe Repositori de repository.py encapsula les operacions de lectura i inicialització de SQLite. La lògica de negoci no executa directament SQL i es pot provar mitjançant un repositori substitut.

**Application Factory.** La funció create_app(db) crea i configura l'aplicació Flask i les seves dependències. Permet especificar una base de dades temporal independent per a cada prova, evitant interferències amb les dades de demostració.

## 7.5. Contractes i interfícies

Els contractes principals es documenten a les docstrings de service.py. Els paràmetres f i g corresponen als identificadors del familiar i de la persona monitorada; k identifica una constant i dies és un dels valors 1, 7 o 30. Les operacions de consulta no modifiquen les dades persistides.

| Operació de ServeiSalut | Precondició / entrada | Postcondició / sortida i errors |
|---|---|---|
| persones_autoritzades(f) | Familiar identificat. | Llista de persones amb permís de salut i estat del monitoratge. Pot ser buida. |
| comprova_permis(f,g,medicacio=False) | Identificadors de familiar i persona; si cal, permís de medicació. | Retorna la informació del permís si és vàlid; altrament, AccesDenegat. |
| perfil(f,g) | Permís de salut. | Retorna nom, edat, parentiu i permisos del perfil. AccesDenegat si no està autoritzat. |
| dades_salut(f,g,dies=7) | Permís de salut; període 1, 7 o 30. | Llista amb estat, valor, unitat, sèrie i estadístics de cada paràmetre configurat. Sense valors si està desactivat o no hi ha dades. AccesDenegat o PeticioInvalida. |
| detall(f,g,k,dies=7) | Permís de salut, constant existent al monitoratge i període vàlid. | Dades autoritzades d'una constant. AccesDenegat o PeticioInvalida. |
| medicacio(f,g) | Permís de salut i de medicació. | Llista de pautes fictícies. AccesDenegat si falta algun permís. |
| dispositius(f,g) | Permís de salut. | Llista de dispositius simulats del perfil. AccesDenegat si falta permís. |

**Interfície HTTP.** La identitat no es pren dels paràmetres de consulta, sinó de la sessió de demostració. Les rutes de consulta comproven l'autorització al servidor.

| Mètode i ruta | Funció |
|---|---|
| GET / | Selecció d'identitat i familiars autoritzats. |
| POST /entrar; POST /sortir | Iniciar o finalitzar la sessió simulada. |
| GET /salut/{g} | Resum de salut. |
| GET /salut/{g}/detall/{k}?dies=7 | Detall temporal d'una constant. |
| GET /salut/{g}/medicacio | Posologia autoritzada. |
| GET /salut/{g}/dispositius | Estat dels dispositius simulats. |
| GET /api/salut/{g}/{k}?dies=7 | Sèrie de dades i estadístics en JSON. |

Codis principals de resposta: 200 (consulta correcta, inclòs l'estat sense dades), 400 (petició invàlida), 401 (sessió no identificada), 403 (accés denegat) i 503 (error de recuperació de SQLite). En l'error 503 es representa l'opció de reintentar la consulta; si es denega només la medicació es pot tornar al resum de salut.

## 7.6. Persistència de les dades

La base de dades seniorlife_v3.db es genera automàticament en iniciar el prototip per primera vegada. S'ha utilitzat un esquema relacional reduït, orientat exclusivament a les consultes del CU10. No és una implementació íntegra del diagrama de classes de les preguntes 8 i 9.

| Taula | Clau i contingut |
|---|---|
| persona | id; nom, edat i rol. Simplifica Usuari i Persona de la P8. |
| permis | (familiar, gran); relació de parentiu, permís de salut i permís de medicació. Simplificació de Parentiu i dels permisos del CU10. |
| monitoratge | (gran, constant); estat actiu o desactivat del seguiment. |
| mesura | id; gran, constant, valor, unitat i data. Clau alternativa (gran, constant, data). |
| medicacio | id; gran, nom, posologia i horari. |
| dispositiu | id; gran, nom, constants, connexió i última sincronització simulada. |

Les claus externes es comproven a les connexions del repositori. L'esquema incorpora restriccions per als valors no negatius i per als estats binaris. S'impedeix concedir el permís de medicació sense permís de salut. Les dades històriques d'un paràmetre desactivat poden existir a SQLite però no es retornen al familiar.

Les dades són sintètiques i deterministes: del 17 de novembre al 16 de desembre de 2026. La freqüència cardíaca, la saturació d'oxigen i la temperatura disposen de quatre lectures el darrer dia; els passos i el son són valors diaris. Els intervals es compten a partir de l'última mesura de cada paràmetre. Per a 7 i 30 dies es mostra l'última lectura diària i els estadístics es calculen sobre els punts representats. Les dates s'emmagatzemen en format ISO simplificat, sense implementar el tipus complet Data de la P8 ni la gestió de zones horàries.

## 7.7. Prototip funcional i correspondència amb la P10

La interfície manté la identitat visual de SeniorLife, amb fons clars, targetes, botons grans i verd turquesa com a color principal. La distribució s'adapta al mòbil i a pantalles més amples. Els valors, les sèries i els estadístics de salut s'obtenen del servei i no estan fixats a les plantilles.

| Figures P10 | Correspondència P11 |
|---|---|
| 6.17. Familiars | Llista autoritzada. L'enllaç separat de demostració permet provar l'accés denegat sense exposar perfils no autoritzats. |
| 6.18. Resum | Targetes amb valors i petits gràfics. |
| 6.19–6.21. Constants, activitat i descans | Pantalles de detall, selectors temporals, gràfics i estadístics; consulta d'interrupcions del son. |
| 6.22–6.23. Medicació i dispositius | Llistes de pautes i de dispositius simulats, subjectes a permisos. |
| 6.24–6.26. Escenaris alternatius | Accés denegat, missatges diferenciats de monitoratge desactivat i absència de mesures. |

[Inserir captures reals de l'aplicació executada en Ubuntu. El paquet inclou previsualitzacions de les plantilles, generades amb dades reals de la base fictícia de prova, però no amb el servidor Flask en execució.]

## 7.8. Proves i validació

S'han preparat proves amb pytest per verificar la lògica de negoci, les consultes SQLite i la integració HTTP. Cada prova amb persistència utilitza una base de dades temporal generada a partir del mateix esquema i les mateixes dades de demostració.

| Escenari | Comprovació |
|---|---|
| Principal CU10 | Anna consulta Maria; dades i gràfics disponibles. |
| 3a. Accés denegat | El servei rebutja una consulta sense permís abans de recuperar mesures. |
| 4a. Sense dades | Joan presenta estat sense_dades, sense sèries. |
| 4b. Error de recuperació | Prova HTTP de fallada de la taula mesura; resposta esperada 503. |
| 5a. Monitoratge desactivat | Les lectures antigues de son i interrupcions de Rosa no es retornen. |
| 6a. Medicació | Anna està autoritzada; Pere no. El servei no consulta medicació si no hi ha permís. |
| Períodes i integritat | 4 lectures el darrer dia de freqüència cardíaca, 7 i 30 punts diaris; estadístics consistents, rebuig de períodes invàlids i de valors negatius. |
| Integració HTTP | Rutes, sessió, JSON, codis d'error i comprovació d'accés directe a URLs. |

**Resultats reals en l'entorn de preparació:** 24 proves superades i 21 proves HTTP omeses. Les proves omeses requereixen Flask, que no estava instal·lat ni es podia descarregar en aquell entorn. No s'han comptabilitzat com a proves superades. El fitxer RESULTATS_TESTS.txt conté la sortida real. La sintaxi Python i JavaScript s'ha verificat, i set vistes s'han renderitzat separadament amb Jinja i Chromium a 390 píxels, sense desbordament horitzontal ni errors JavaScript observats. Això no substitueix una prova end-to-end.

[Després d'executar python -m pytest -q -rs a Ubuntu, substituir aquest paràgraf o afegir els resultats HTTP reals i la captura del terminal.]

## 7.9. Instruccions d'instal·lació i execució

Descomprimir el ZIP i executar les comandes següents des de la carpeta SeniorLife_P11. En cas que python3-venv ja estigui instal·lat no cal tornar-lo a instal·lar.

```
sudo apt install python3-venv
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q -rs
python -m flask --app app run
```

L'aplicació s'obre al navegador a http://127.0.0.1:5000. La base de dades es crea automàticament. Per aturar el servidor cal prémer Ctrl+C. El fitxer README.md descriu els escenaris de demostració i com reiniciar la base fictícia.

## 7.10. Limitacions i treball futur

El prototip implementa un subconjunt del sistema SeniorLife i no està preparat per a un ús clínic o de producció. La identificació és simulada i no incorpora contrasenyes, protecció CSRF generalitzada, auditoria ni mecanismes de consentiment funcional. Les dades, els dispositius i la sincronització són ficticis. No s'han implementat videoconferències reals, registre mèdic complet, ingestió de dades IoT, ECG ni enviament d'alertes. El model de persistència és una simplificació del domini de les preguntes 8 i 9.

Abans d'una eventual posada en producció seria necessari incorporar autenticació i autorització robustes, gestió del consentiment, seguretat i auditoria, connexió real amb dispositius, validació de les dades i una avaluació d'accessibilitat amb usuaris finals. La validació HTTP de la versió entregada s'ha de completar en un entorn que disposi de les dependències del projecte.

## Ampliació funcional: perfil propi
El prototip incorpora la ruta GET/POST /perfil, accessible a la barra inferior després de seleccionar la identitat de demostració. El servei perfil_propi(f) retorna les dades de la identitat de sessió; actualitza_perfil(f, nom, edat, idioma, text_gran, contrast) valida les entrades i desa les dades del familiar i les preferències en una transacció SQLite. No es modifiquen els permisos ni els perfils d’altres persones. La taula preferencia té persona com a clau primària i externa. El formulari està protegit per un token CSRF. El text gran i el contrast s’apliquen a la interfície; l’idioma és una preferència desada, sense traducció funcional. Sis proves noves de servei i persistència han estat superades i la prova HTTP nova resta pendent.

### Ampliació de navegació i perfil
La versió final afegeix una pàgina d'inici separada del llistat de salut, una xarxa fictícia de contactes amb cerca i un flux visual de videotrucada simulada. Les quatre seccions de la barra inferior són enllaços a rutes pròpies. El perfil permet editar el nom, l'edat i les preferències d'accessibilitat amb persistència SQLite. La llengua només es desa com a preferència. No es concedeix accés a dades de salut des de Contactes ni es realitza una videoconferència real. Les proves actuals són 25 superades i 23 omeses per absència de Flask; les xifres prèvies descriuen iteracions anteriors.

# SeniorLife · P11 (Nexora Software)

Prototip web parcial del **CU10: Consultar les dades de salut d'un familiar**. Interfície responsive inspirada en els wireframes P10 v4 (figures 6.17–6.26). Dades completament fictícies; no és una aplicació clínica ni de producció.

## Executar a Ubuntu

Descomprimeix el ZIP i obre un terminal dins de `SeniorLife_P11_Complet`, on hi ha `requirements.txt`.

```bash
sudo apt install python3-venv  # només si no està instal·lat
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q -rs
python -m flask --app app run
```

Obre http://127.0.0.1:5000 al navegador. No tanquis el terminal fins que hagis acabat. Atura el servidor amb Ctrl+C. La base `seniorlife_v3.db` es crea automàticament; no sobreescriu les versions anteriors. Per tornar a iniciar-lo només cal activar `.venv` i executar Flask. Si el port 5000 està ocupat, atura el servidor anterior o afegeix `--port 5001` i obre http://127.0.0.1:5001.

Per reiniciar les dades fictícies, atura el servidor i elimina **només** `seniorlife_v3.db` amb `rm seniorlife_v3.db`. Torna a iniciar-lo. No eliminis bases de dades que vulguis conservar.

## Demostració (tots els casos amb dades fictícies)

| Identitat | Acció | Resultat esperat |
|---|---|---|
| Anna | Maria → freqüència cardíaca → 1, 7 i 30 dies | 4 lectures intradiàries, 7 i 30 punts diaris, respectivament; gràfics i estadístics coherents |
| Anna | Maria → oxigen / temperatura / activitat / descans | Valors, evolució i unitats; el descans enllaça a les interrupcions |
| Anna | Maria → medicació i dispositius | Consulta autoritzada de pautes i dispositius simulats |
| Anna | Rosa → descans | Monitoratge desactivat; cap valor ni sèrie, encara que existeixin lectures antigues |
| Anna | Joan | Encara sense dades |
| Anna | Accés denegat de demostració (Lluís) | HTTP 403, sense dades del perfil |
| Pere | Maria → medicació | Salut autoritzada, medicació denegada (HTTP 403) |
| Pere | Accés denegat de demostració (Rosa, `/salut/12`) | HTTP 403 |

La llista principal només mostra perfils autoritzats. L'enllaç separat «Simular accés denegat» permet provar la protecció del servidor sense mostrar una persona no autoritzada a la llista. També es comproven els permisos als endpoints JSON (`/api/salut/10/cor?dies=7`).

## Arquitectura i fitxers

- `app/__init__.py`: controlador HTTP, sessió de demostració i Application Factory (`create_app`).
- `app/service.py`: lògica del CU10, permisos i contractes en docstrings.
- `app/repository.py`: Repository amb consultes SQL parametritzades, esquema i generació determinista de dades.
- `app/templates/`: vistes Jinja HTML; `app/static/`: CSS responsive i gràfics SVG locals, sense CDN.
- `tests/test_cu10.py`: proves unitàries, de servei amb SQLite i d'integració HTTP Flask.
- `RESULTATS_TESTS.txt`: sortida real de les proves en l'entorn de preparació.
- `Documentacio/`: redacció P11, diagrama d'arquitectura i previsualitzacions de plantilles.

## Dades i limitacions

Les dades sintètiques cobreixen del 17/11/2026 al 16/12/2026. La freqüència cardíaca, l'oxigen i la temperatura inclouen quatre lectures el darrer dia; l'activitat i el descans són agregats diaris. Els filtres compten dies naturals a partir de l'última lectura de cada paràmetre. Per a 7 i 30 dies es mostra l'última lectura de cada dia; els estadístics es calculen sobre els punts representats. L'objectiu de 5.000 passos és fictici.

Identificació per selecció d'usuari, no autenticació real. No hi ha contrasenyes, protecció CSRF generalitzada (el formulari de perfil sí que en té), auditoria, dispositius connectats realment, alertes ni ECG. CU01 i CU06 no s'implementen funcionalment. No utilitzar amb dades personals o clíniques reals ni exposar a Internet.

## Validació disponible

24 proves superades i 21 proves HTTP omeses a l'entorn de preparació perquè Flask no està instal·lat i no es pot accedir a PyPI. S'han verificat separadament la sintaxi Python/JavaScript i les plantilles Jinja amb dades de SQLite en Chromium a 390 px. Aquesta previsualització no substitueix una prova end-to-end. En Ubuntu, després d'instal·lar les dependències, executa totes les proves i conserva la sortida real abans de l'entrega.

## Ampliació: perfil propi
Després d’entrar com Anna o Pere, prem Perfil a la barra inferior. Es poden modificar el nom, l’edat i les preferències de text gran, contrast i idioma. Text gran i contrast s’apliquen a la interfície; l’idioma només es desa. El servidor usa la identitat de sessió i no accepta un identificador de perfil del formulari. Els permisos de salut no es modifiquen. La migració crea la taula preferencia si no existeix, sense esborrar dades. El formulari incorpora un token CSRF. Les sis proves noves de servei i persistència han passat; la prova HTTP nova està pendent de Flask.

## Versió amb les quatre seccions
La barra inferior enllaça Inici (/), Contactes (/contactes), Salut (/salut) i Perfil (/perfil). Cal seleccionar Anna o Pere a Inici; si no hi ha sessió, les seccions principals redirigeixen a Inici. Contactes usa una xarxa fictícia per identitat, amb cerca i simulació de trucada (acceptació, no resposta, pèrdua de connexió i finalització); no hi ha comunicació real ni accés a càmera o micròfon. La llista de contactes no concedeix permisos de salut. El CU06 continua fora de l'abast. Les proves de l'última versió són 25 superades, 23 omeses (Flask absent); consulteu RESULTATS_TESTS.txt. Aquesta xifra substitueix els resultats anteriors. Per evitar confusions amb servidors antics, executeu `python -m flask --app app run --port 5002` i obriu http://127.0.0.1:5002. La base es crea dins de la carpeta de treball.

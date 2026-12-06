# SeniorLife — Arquitectura proposada de la V1

**Contactes i Missatges autoritzats el 06/12/2026:** aquesta ampliació substitueix
les exclusions socials històriques només per als dos mòduls. P4 CU5 i P10 W2/W3
orienten la implementació; P8 no defineix missatges ni consentiment d'amistat.
Adaptació explícita abans d'implementar: agenda direccional `Contact` entre
pacients, amb parella única i baixa conservada. Només dues altes recíproques
permeten iniciar/enviar missatges; no hi ha sol·licituds ni accés clínic implícit.
La cerca exacta usa un codi aleatori estable de Patient, mai correu, telèfon o DNI.
Es mostren només nom, pictograma i codi. W2 s'adapta als comptes de pacient:
s'ometen filtres de família/sanitaris i videotrucada, fora de l'abast autoritzat.
`Conversation` té dos pacients ordenats i únics; `Message` conserva emissor,
text (1–2000 caràcters), instant UTC i lectura. Baixa no elimina converses ni
missatges: els participants mantenen consulta i lectura, però l'enviament exigeix
reciprocitat vigent. Serveis revaliden rol, propietat i participació en cada acció.
GET no marca lectura; POST amb CSRF marca només missatges rebuts ja mostrats.
Actualització HTML periòdica cada 15 s amb JavaScript, aturada en pestanya oculta,
i botó Actualitzar com a alternativa sense JS; cap WebSocket ni servei extern.
W3 conserva llista lateral i conversa a tablet/escriptori, apilades al mòbil.
Migració additiva i seed separat després de les mostres clíniques, sense refer
altes, lectures ni missatges d'una conversa ja existent. Sense dependències noves.

La revisió `e6b07d9c231a` afegeix les tres taules amb FK restrictives,
unicitat owner/peer i low/high, ordre low < high, CHECK de dates/text i índexs.
`submission_key` identifica el formulari dins de conversa/emissor, amb unicitat
i reintent idempotent. La identitat i els participants es deriven al servidor.
El codi de Patient s'afegeix amb ADD COLUMN, backfill aleatori i índex únic:
la columna admet NULL físicament per evitar reconstruir la taula pare SQLite,
però la migració omple tots els pacients i el default ORM assigna cada codi nou.
No es modifiquen columnes anteriors, assignacions, consentiments ni historial.
Les consultes retornen diccionaris i els comandos fan una transacció amb rollback.
Blueprints `/contacts` i `/messages`, formularis Flask-WTF i PRG 303 reutilitzen
la factory i els errors existents. Lectura automàtica per POST després de mostrar
la conversa; el mateix formulari és operatiu sense JavaScript. Polling HTML sobre
les mateixes rutes autoritzades, sense API independent ni escriptures en GET.

**Revisió P10 del 06/12/2026:** sense canvis d'UML, models, migracions,
dependències ni serveis de negoci. S'afegeix GET `/medical-record`, protegit per
`own_view`, amb redirecció a passos només per DRAFT i plantilla de consulta en
la resta d'estats. El perfil pacient tria consulta o edició (`?edit=1`); el POST
conserva el contracte, CSRF, validació i persistència originals. Metges sense
redisseny. El resum de registre es comparteix entre Salut i consulta directa.

Navegació fixa amb CSS, `safe-area-inset-bottom` i reserva d'espai; ResizeObserver
ajusta la reserva a l'altura real quan creix el text. `<details>` manté nadius
els desplegables. En rebre focus, un control que quedaria sota la barra es porta
al centre de l'àrea visible; la navegació mateixa queda exclosa del desplaçament.
Els enllaços a seguiment/privacitat despleguen els seus ancestres
en carregar un fragment o canviar-lo, sense dependències ni estat persistent al
navegador. Sense JavaScript, els panells continuen disponibles per obertura manual.

`scripts/seed_clinical.py` amplia el seed base des del runner i la CLI de seed.
Una transacció crea només comptes de mostra absents i els seus registres,
tractaments, visites i historial. Reutilitza el simulador cardíac i
`AlertService.build_for_measurement` amb la Factory/Strategy existents; no hi ha
notificacions decoratives ni un sistema nou. Un compte existent es deixa intacte,
incloent retirades/revisions i files filles absents. Tests de workflows mantenen
els quatre comptes base; tests específics proven l'ampliació, conservació completa
de files, decisions posteriors, reintents i rollback. Vegeu SPEC §9 i ROADMAP §10.9.

**Ajustos visuals del 05/12/2026:** només plantilles, CSS i JavaScript; cap canvi
de backend, models, migracions o regles. Inici presenta sis targetes i després un
resum de medicació, una visita i una activitat. El resum de visites reutilitza una
lectura autoritzada de Salut amb dates semàntiques `<time>`: consulta única en
carregar Inici, sense API nova, polling ni persistència al navegador. Només mostra
la pròxima visita programada futura; un error no bloqueja la navegació. Sense JS,
la consulta de visites continua disponible a Salut. Evidències a ROADMAP §10.8.

**Ampliació social autoritzada (05/12/2026):** abans d'implementar-la es concreta
P8: `InterestGroup` representa el grup d'interès dins de XarxaSocial; no es crea
una xarxa ni jerarquies de Persona/Amic/Familiar. `GroupMembership` associa un
Patient a un grup amb parella única i dates d'alta/baixa; la baixa es conserva
perquè el seed no desfaci decisions. Reinscriure reactiva la mateixa pertinença.
El nombre de participants és COUNT de pertinences sense baixa, mai un camp editable.
S'admeten grups amb 0 o 1 participants, adaptant el mínim 2 de P8 al catàleg.
`Activity` és l'extensió autoritzada de W5: grup, nom, descripció, instant UTC i
lloc; pertànyer al grup incorpora totes les seves activitats futures (> now).
Categories tancades amb CHECK, FK restrictives i cap inscripció per activitat.
Activitats només és accessible al pacient propietari; no depèn del registre mèdic.
Una única pantalla W5 amb dues pestanyes i agenda, més detall de grup amb baixa
confirmada al servidor. Inici i Avisos consulten la mateixa agenda sense escriure
ni generar notificacions. Les exclusions socials antigues s'actualitzen únicament
per aquesta ampliació; no s'inicia Quality & delivery.

**Fase 4 autoritzada (05/12/2026):** s'implementa el nucli cardíac de §5.2 i §6,
amb les adaptacions de P9 ja acordades: mesura escalar, un dispositiu simulat per
pacient, Simple Factory d'alerta MEDICAL i una Strategy interna sense xarxa.
ConsentEvent, IoTDevice, Measurement, Alert i Notification s'afegeixen incrementalment;
no es reescriuen les dades anteriors. Les constants secundàries i les variants
externes/claus temporals queden pendents. Avisos agrega les dades de medicació,
visites i salut en lectura; una macro de targeta permet afegir categories futures,
sense motor genèric ni processos de fons.

Disseny tècnic aprovat del 04/12/2026. **Les seccions 1–11 són el disseny de tota la V1; l'estat implementat i les ampliacions s'aclareixen a §12 i ROADMAP.** Es basa en els 25 requisits i les prioritats de [SPEC.md](SPEC.md), i en les normes d'[AGENTS.md](AGENTS.md). Les referències P4–P10 són les identificades a SPEC; s'han revisat especialment P8/P9, P7 i les pantalles mèdiques P10.

`Projecte_EP_2627.pdf` continua absent. L'equip indica en la petició actual que P11 exigeix contractes/interfícies: aquest document els especifica, sense donar per verificada la resta de la rúbrica. I significa imprescindible; S, secundari. Les variants S es preveuen però no bloquegen el nucli ni es consideren completades per haver-les dissenyat.

## 1. Components, dependències i inicialització

Monòlit modular MVC amb HTML renderitzat al servidor. Els Blueprints interpreten HTTP; els serveis executen casos d'ús; SQLAlchemy proporciona models i persistència. No hi ha API independent, repositoris genèrics, contenidor d'injecció, processos periòdics ni missatgeria.

```mermaid
flowchart LR
    Browser["Navegador: HTML i formularis"] --> Controllers["Blueprints i formularis"]
    Controllers --> Services["Serveis de negoci i consultes"]
    Controllers --> Views["Jinja2: dades preparades"]
    Views --> Browser
    Services --> Models["Models SQLAlchemy"]
    Models --> DB[(SQLite)]
    Services --> Contracts["Clock i contractes de dades"]
    Services --> Simulator["Simulador manual"]
    Services --> Factory["AlertFactory"]
    Services --> Strategies["NotificationStrategy"]
    Simulator -. implementa .-> Contracts
    Strategies -. implementa .-> Contracts
```

| Component | Responsabilitat i límit |
| --- | --- |
| Models | Camps, relacions, enumeracions i restriccions locals. No llegeixen HTTP, no fan commits ni consulten serveis. |
| Controladors | Autenticació inicial, FlaskForm, crida al servei amb identitat de sessió, errors/flash, renderització o redirecció. No decideixen transicions ni construeixen alertes. |
| Serveis | Autorització definitiva, precondicions, transicions, consultes i transaccions. Operen directament amb SQLAlchemy. |
| Interfícies | Protocols petits i dataclasses de dades d'entrada/sortida; sense interfície abstracta per a cada servei. |
| Formularis | Validació de format i errors en català. Els serveis repeteixen les regles de negoci per a crides fora d'HTTP. |
| Factory / simulador / estratègies | Construcció d'alertes, generació de mesures fictícies i preparació de notificacions simulades. Sense commit ni efectes externs. |
| Vistes / estàtics | Presentació, components i interaccions senzilles. Reben dades preparades, sense consultes ORM ni càrregues lazy. |
| Configuració / tests | Valors per entorn i substitució explícita del rellotge; verificació dels CA de SPEC amb dades aïllades. |

`create_app(config: Optional[Mapping] = None, *, clock: Optional[Clock] = None) -> Flask` carrega configuració, inicialitza `db`, `migrate`, `login_manager` i `csrf` amb `init_app`, configura SQLite, importa els models per a migracions, registra Blueprints/errors i compon explícitament els serveis. Les extensions es declaren sense lligar-les a una aplicació en importar-les. Aquesta organització segueix l'[Application Factory de Flask](https://flask.palletsprojects.com/en/stable/patterns/appfactories/).

La composició es guarda a `app.extensions['seniorlife']`, amb serveis, `Clock` i un `sessionmaker` de SQLAlchemy: és un registre concret de components, sense resolució automàtica de dependències. Els serveis reben aquests col·laboradors al constructor; no importen `current_user`, `request` ni una instància global de Flask. Les dependències són unidireccionals. Les consultes compostes M5 es preparen en un servei de lectura, sense duplicar operacions M1–M4.

## 2. Estructura prevista

S'utilitza `src/app/` per conservar `src/` com a ubicació del prototip indicada al README. `src` serà un paquet d'espai de noms de Python; els imports interns d'`app` seran relatius. No cal instal·lar el projecte com a paquet ni afegir una cadena de compilació.

```text
SeniorLife/
├── AGENTS.md, SPEC.md, ARCHITECTURE.md
├── README.md
├── docs/                         # originals existents, sense reorganitzar
├── releases/                     # originals existents
├── requirements.txt              # dependències d'execució fixades en implementar
├── requirements-dev.txt          # inclou les anteriors + pytest, pytest-cov, ruff
├── pyproject.toml                # Ruff, Pytest, cobertura; Python 3.13
├── .gitignore
├── .env.example                  # noms de variables i exemples ficticis
├── instance/                     # SQLite local; exclòs de Git
├── src/
│   └── app/
│       ├── __init__.py            # create_app
│       ├── config.py, extensions.py, persistence.py, time_utils.py
│       ├── models/
│       │   ├── __init__.py, enums.py, types.py
│       │   ├── user.py, patient.py, medical_record.py, medical_visit.py
│       │   ├── monitoring.py     # ConsentEvent, IoTDevice, VitalSign, Threshold, Measurement
│       │   ├── medication.py     # Prescription, Revision, Schedule, Intake
│       │   └── alert.py          # Alert, Notification
│       ├── controllers/
│       │   ├── __init__.py, auth.py, core.py, medical_records.py
│       │   └── health.py, medication.py, alerts.py, medical.py
│       ├── services/
│       │   ├── auth.py, profile.py, access.py, medical_records.py
│       │   ├── monitoring.py, measurements.py, medication.py
│       │   └── alerts.py, notifications.py, queries.py, errors.py
│       ├── interfaces/
│       │   └── __init__.py, clock.py, wearable.py, notification.py, data.py
│       ├── factories/alert_factory.py
│       ├── simulators/manual_wearable.py
│       ├── forms/
│       │   └── __init__.py, auth.py, profile.py, medical_records.py,
│       │       monitoring.py, medication.py
│       ├── templates/
│       │   ├── base.html
│       │   ├── components/       # navigation, form_macros, cards, notices
│       │   └── auth/, core/, medical_records/, health/, medication/, alerts/, medical/, errors/
│       └── static/
│           ├── css/seniorlife.css
│           ├── js/seniorlife.js
│           └── vendor/           # Bootstrap 5, Lucide i llicències locals
├── migrations/                   # Alembic via Flask-Migrate
├── scripts/seed_demo.py
└── tests/
    ├── conftest.py
    ├── unit/                     # transicions, valors, horaris, factory, strategies
    └── integration/              # HTTP, permisos, persistència, fluxos, migracions
```

L'arbre és una previsió: es poden agrupar fitxers petits dins del mateix mòdul; no cal una classe per fitxer. Els subpaquets Python inclouran `__init__.py`, encara que s'ometi a l'arbre. `SystemClock` pot viure amb el seu Protocol i `FixedClock` als tests. `pyproject.toml` defineix `target-version = 'py313'`, Ruff amb regles E/F/I i Pytest sobre `tests/`; la cobertura orientativa es limita al codi de l'aplicació, sense mínim acadèmic inventat.

Futures ordres des de l'arrel: `python -m flask --app src.app:create_app db upgrade`, `python -m scripts.seed_demo`, `python -m flask --app src.app:create_app run`, `python -m pytest --cov=src/app`, `python -m ruff check .` i `python -m ruff format --check .`. **No són ordres executables encara ni s'han executat en aquesta fase.**

## 3. Model relacional i integritat

### 3.1 Convencions

Cada taula té `id: Integer PRIMARY KEY` generat automàticament per SQLite; no s'utilitza l'opció addicional `AUTOINCREMENT`, perquè no hi ha esborrat de dades de negoci ni exigència de no reutilitzar identificadors eliminats. Els noms físics seran `snake_case` en anglès. En les taules següents tots els camps són **NOT NULL**, llevat dels marcats `?`. `FK` identifica una clau forana i `UQ` una unicitat. Els camps booleans tenen CHECK de valors 0/1 i els enums es desen com String amb CHECK explícit dels valors admesos.

`U` significa instant UTC segons §4; `D`, data de calendari SQLAlchemy Date; `R`, Float/REAL finit validat al servei; `T`, Text; `S(n)`, String amb longitud màxima comprovada també al servidor. SQLite no imposa la longitud de VARCHAR: els límits de dades d'entrada es validaran explícitament i els textos obligatoris tindran CHECK de contingut no buit. No es fan càlculs farmacològics amb els Float de dosi.

### 3.2 Entitats de compte, registre i monitoratge

| Entitat / prioritat | Responsabilitat, atributs i claus | Relacions i restriccions |
| --- | --- | --- |
| User / I | Compte i perfil bàsic: `email:S(254)`, `password_hash:T`, `role:Enum(PATIENT,DOCTOR)`, `name:S(120)`, `phone:S(16)?`, `birth_date:D?`, `created_at:U`. | UQ(email) després de normalitzar a minúscules; nom no buit. CHECK(role != 'DOCTOR' OR (phone IS NOT NULL AND length(trim(phone)) > 0)): phone només pot faltar al pacient. Patient i Doctor són rols exclusius de compte. El servei exigeix telèfon al metge i valida 9–15 dígits amb prefix + opcional quan s'informa; naixement només editable pel pacient i no futur. No hi ha taula Doctor. |
| Patient / I | Perfil de pacient i assignació: `user_id:FK User`, `doctor_id:FK User`, `consent_granted:Bool=false`, `monitoring_active:Bool=false`. | UQ(user_id); CHECK(user_id != doctor_id); CHECK(monitoring_active=0 OR consent_granted=1). Servei/seed exigeixen rols PATIENT i DOCTOR respectivament. User pacient 1 ↔ 1 Patient; metge 1 → 0..* Patient. |
| ConsentEvent / I | Constància específica de consentiment: `patient_id:FK Patient`, `action:Enum(GRANTED,WITHDRAWN)`, `occurred_at:U`. | Patient 1 → 0..* esdeveniments immutables. Només s'afegeix quan canvia el consentiment, juntament amb l'actualització de Patient; no és un registre genèric d'esdeveniments. |
| MedicalRecord / I | Registre únic: `patient_id:FK Patient`, `status:RecordStatus`, `diseases:T?`, `no_known_diseases:Bool=false`, `symptoms:T?`, `notes:T?`, `declared_medication:T?`, `no_medication:Bool=false`, `planned_visit_at:U?`, `data_reviewed:Bool=false`, `medication_reviewed:Bool=false`, `tests_request:T?`, `tests_results:T?`, `submitted_at:U?`, `validated_at:U?`, `validated_by_id:FK User?`. | UQ(patient_id). Els nullable permeten DRAFT. CHECK de coherència de submitted_at i validated_at segons estat, i de parella validated_at/validated_by_id. Servei exigeix declaracions completes en enviar, resultats per sortir de PENDING_TESTS i prerequisits de SPEC per validar. Medicació declarada és text, no un catàleg ni prescripció. |
| MedicalVisit / I + ampliació autoritzada | Visita inicial o sol·licitada: `record_id:FK MedicalRecord`, `doctor_id:FK User`, `purpose:INITIAL/FOLLOW_UP`, `scheduled_at:U?`, `status:REQUESTED/SCHEDULED/COMPLETED`, `completed_at:U?`, `is_simulated:Bool=true`. Peticions: `reason:S(12)?`, `modality:VIDEO/IN_PERSON`, `request_note:T?`, `response_note:T?`, `requested_at:U?`. | Registre 1 → 0..* visites; metge assignat. CHECK de coherència d'estat, data, motiu i finalitat. Índex únic parcial de visita SCHEDULED per registre només per INITIAL; les peticions són independents. Detall i migració a §12. |
| IoTDevice / I | Wearable de demostració: `patient_id:FK Patient`, `serial:S(80)`, `name:S(120)`, `connection_status:Enum(CONNECTED,DISCONNECTED)`. | UQ(patient_id), UQ(serial). Patient 1 → 0..1 dispositiu; el seed en proporciona un a cada pacient. La desconnexió posa monitoring_active=false en la mateixa transacció. |
| VitalSign / I + dades S | Catàleg mínim immutable: `code:S(32)`, `unit:S(16)`, `integer_only:Bool`, `domain_min:R?`, `domain_max:R?`. | UQ(code), UQ(id,unit) per a FK composta de mesures. CARDIAC/bpm és I; TEMPERATURE/°C, OXYGEN/%, STEPS/passos i SLEEP/minuts són S. Dominis exactes segons SPEC, inclòs límit cardíac estrictament positiu al servei. |
| Threshold / I + opcions S | Configuració vigent: `patient_id:FK Patient`, `vital_sign_id:FK VitalSign`, `minimum:R`, `maximum:R`, `risk:Enum(LOW,MEDIUM,HIGH)`, `notify_caregiver:Bool=false`, `notify_emergency:Bool=false`. | UQ(patient_id,vital_sign_id); CHECK(minimum < maximum); CHECK(notify_emergency=0 OR risk='HIGH'). Unitats derivades de VitalSign, no duplicades. MEDICAL implícit sempre; dues opcions externes S. Domini i finitud al servei. |
| Measurement / I | Episodi immutable: `event_id:S(36)`, `device_id:FK IoTDevice`, `vital_sign_id:Integer`, `simulation_mode:Enum(NORMAL,OUTSIDE)`, `value:R`, `unit:S(16)`, `measured_at:U`, `received_at:U`. | UQ(event_id), UUID validat; FK composta (vital_sign_id,unit) → VitalSign(id,unit); CHECK(measured_at <= received_at) i tipus numèric del valor. Pacient derivat del dispositiu, sense FK redundant. Cada dispositiu/constant pot tenir 0..* mesures, també amb instant i valor iguals. |

Es crea un MedicalRecord DRAFT en preparar cada pacient; no es crea des d'un GET. `RecordStatus` conté exactament DRAFT, PENDING_REVIEW, PENDING_TESTS i VALIDATED. En demanar noves proves s'esborra el resultat de la petició anterior per impedir reutilitzar-lo com a resposta; no hi ha subsistema de proves ni fitxers adjunts.

### 3.3 Medicació, alertes i notificacions

| Entitat / prioritat | Responsabilitat, atributs i claus | Relacions i restriccions |
| --- | --- | --- |
| Prescription / I | Identitat estable del tractament: `patient_id:FK Patient`, `status:Enum(PROPOSED,ACTIVE,WITHDRAWN)`, `created_at:U`, `withdrawn_at:U?`. | Patient 1 → 0..* prescripcions. CHECK: withdrawn_at present exactament en WITHDRAWN. No es reactiva una retirada; una modificació conserva id. |
| PrescriptionRevision / I | Nom/dosi immutables quan s'activen: `prescription_id:FK Prescription`, `revision_number:Integer`, `name:S(120)`, `dose:R`, `dose_unit:S(40)`, `valid_from:U?`, `valid_until:U?`. | UQ(prescription_id,revision_number), UQ(id,prescription_id); CHECK(revision_number>0), dose>0 i textos no buits. Proposta: ambdós instants NULL. Activada: valid_from present, valid_until NULL o >= valid_from. Índexs únics parcials: una proposta i una revisió activada oberta com a màxim per prescripció. Servei evita solapaments. |
| MedicationSchedule / I | Hores fixes d'una revisió: `revision_id:FK PrescriptionRevision`, `minute_of_day:Integer`. | Revisió 1 → 1..* horaris; UQ(revision_id,minute_of_day); CHECK(0 <= minute_of_day AND minute_of_day < 1440). El mínim d'un horari és regla del servei, no d'un CHECK entre files. |
| MedicationIntake / I; consulta antiga S | Resultat explícit d'una ocurrència: `prescription_id:Integer`, `revision_id:Integer`, `scheduled_date:D`, `scheduled_minute:Integer`, `scheduled_at:U`, `status:Enum(NOT_RECORDED,TAKEN)`, `taken_at:U?`. | UQ(prescription_id,scheduled_date,scheduled_minute); FK composta (revision_id,prescription_id) → PrescriptionRevision(id,prescription_id); FK composta (revision_id,scheduled_minute) → MedicationSchedule(revision_id,minute_of_day). CHECK de minuts i status/taken_at; si TAKEN, taken_at >= scheduled_at. Sense fila, una ocurrència vàlida és NOT_RECORDED. |
| Alert / I + camps S | Una taula amb discriminador: `measurement_id:FK Measurement`, `kind:Enum(MEDICAL,CAREGIVER,EMERGENCY)`, `risk:Risk`, `status:Enum(PENDING,REVIEWED)`, `value_snapshot:R`, `unit_snapshot:S(16)`, `minimum_snapshot:R`, `maximum_snapshot:R`, `message:T`, `created_at:U`, `doctor_recipient_id:FK User?`, `reviewed_at:U?`, `reviewed_by_id:FK User?`. Camps S: `access_key:S(80)?`, `key_issued_at:U?`, `key_expires_at:U?`. | Mesura 1 → 0..3 alertes; UQ(measurement_id,kind); CHECK(minimum_snapshot < maximum_snapshot); EMERGENCY implica HIGH; MEDICAL exigeix doctor_recipient_id i els altres tipus no. Revisió: tots dos camps reviewed presents exactament en REVIEWED. Clau S: UQ(access_key), tots tres camps NULL o només MEDICAL amb caducitat exacta de 24 h. |
| Notification / I + canals S | Registre de notificació simulada: `alert_id:FK Alert`, `channel:Enum(IN_APP,CAREGIVER_SIMULATED,EMERGENCY_SIMULATED)`, `recipient_label:S(120)`, `message:T`, `created_at:U`, `is_simulated:Bool=true`. | UQ(alert_id), CHECK(is_simulated=1). Una notificació per alerta: el servei les crea juntes. Canal coherent amb kind al servei. No hi ha estat d'enviament real, cua ni retries de xarxa. |

El nom/valor/unitat històrics de medicació es recuperen d'una revisió activada immutable, sense copiar-los en totes les preses. Les propostes es poden editar, però mai una revisió ja efectiva; només se'n tanca la vigència. La immutabilitat es fa complir als serveis i es prova: no es pressuposa que SQLite la imposi automàticament.

Totes les FK de negoci utilitzen RESTRICT/NO ACTION, sense cascades destructives. No hi ha rutes d'esborrat de comptes, mesures, revisions, preses o alertes. Les coherències entre files —rol mèdic, autorització, no-solapament, connexió i consentiment, tipus d'unitat/domini— corresponen al servei transaccional; UNIQUE, FK, NOT NULL i CHECK protegeixen les invariants locals. Els tests comproven les dues capes, sense afirmar que la base de dades imposa totes les regles.

### 3.4 Relacions principals

```mermaid
erDiagram
    USER ||--o| PATIENT : "compte pacient"
    USER ||--o{ PATIENT : "metge assignat"
    PATIENT ||--o{ CONSENT_EVENT : registra
    PATIENT ||--|| MEDICAL_RECORD : te
    MEDICAL_RECORD ||--o{ MEDICAL_VISIT : programa
    PATIENT ||--o| IOT_DEVICE : disposa
    IOT_DEVICE ||--o{ MEASUREMENT : genera
    VITAL_SIGN ||--o{ MEASUREMENT : identifica
    PATIENT ||--o{ THRESHOLD : configura
    VITAL_SIGN ||--o{ THRESHOLD : limita
    MEASUREMENT ||--o{ ALERT : provoca
    ALERT ||--|| NOTIFICATION : simula
    PATIENT ||--o{ PRESCRIPTION : rep
    PRESCRIPTION ||--|{ PRESCRIPTION_REVISION : conserva
    PRESCRIPTION_REVISION ||--|{ MEDICATION_SCHEDULE : defineix
    PRESCRIPTION_REVISION ||--o{ MEDICATION_INTAKE : registra
```

És un esquema simplificat: les FK de metge/revisor i les compostes es detallen a les taules. Les cardinalitats «exactament un» de registre i notificació són postcondicions del servei/seed; la FK sola no garanteix l'existència del fill.

### 3.5 SQLite, transaccions i migracions

Cada cas d'ús que escriu obre una Session pròpia des del sessionmaker i una única transacció; revalida actor i recursos dins d'aquella Session, fa flush i un sol commit final. Excepció implica rollback de tots els canvis. Els col·laboradors interns reben la mateixa Session o retornen dades pures: mai fan commits ni obren transaccions independents. Les lectures també usen sessions curtes i retornen dataclasses/view models completament carregats. El user_loader de Flask-Login fa una lectura curta separada i retorna els camps de compte necessaris, sense mantenir una transacció oberta durant la crida al servei.

Per a Python 3.13 s'estableix `connect_args={'autocommit': False, 'timeout': 5}`: les comprovacions SELECT i l'escriptura queden en una transacció real, sense el mode legacy del driver. Un hook de connexió activa `PRAGMA foreign_keys=ON` **en cada connexió**, també en tests i migracions; temporalment posa autocommit=True per executar el PRAGMA i restaura el valor. No es barreja aquesta opció amb hooks manuals de BEGIN. Són els mecanismes descrits al [dialecte SQLite de SQLAlchemy](https://docs.sqlalchemy.org/en/20/dialects/sqlite.html#transactions-with-sqlite-and-the-sqlite3-driver) i a [SQLite Foreign Keys](https://sqlite.org/foreignkeys.html).

No s'afegeix WAL ni gestió avançada de concurrència. Un bloqueig SQLite provoca rollback i resposta temporal 503; no es repeteix només l'escriptura amb dades velles. Un reintent torna a executar permisos i precondicions. Així una retirada de consentiment ja confirmada impedeix una recepció posterior; operacions solapades es serialitzen o una falla sense efectes parcials. Les transaccions han de ser curtes i no fer I/O extern.

Les restriccions úniques són l'última defensa davant reintents concurrents. Un IntegrityError no es tracta genèricament com a èxit: es fa rollback, es comprova el conflicte concret en una nova transacció autoritzada i només es retorna l'objecte existent si el contingut coincideix. Un conflicte diferent retorna 409.

Flask-Migrate gestiona revisions Alembic amb noms de restriccions estables i mode batch per SQLite. Cada migració autogenerada es revisa; especialment CHECK, FK compostes i índexs parcials. S'ha de provar `upgrade` sobre una base buida i comprovar `PRAGMA foreign_key_check`. No s'utilitza `create_all()` per actualitzar la base de la demo. Referència: [Flask-Migrate](https://flask-migrate.readthedocs.io/en/latest/).

## 4. Dates, hores i Clock

Els serveis treballen amb `datetime` conscients de zona en UTC i capturen `now = clock.now()` una vegada per operació. Un `UTCInstant` SQLAlchemy TypeDecorator desa **microsegons enters des de l'epoch UTC** en BigInteger i reconstrueix un datetime amb timezone UTC en llegir. Rebutja datetimes sense zona, normalitza els conscients a UTC i converteix amb aritmètica entera, sense passar per un timestamp float. Així no es depèn de conservar offsets en un DATETIME de SQLite. Un test de round-trip inclou precisió de microsegons i un instant originat a Madrid.

Les dates de naixement/presa són `date` de calendari; els horaris de medicació són minuts 0–1439 sense zona ni segons. Es combinen amb la data i `ZoneInfo('Europe/Madrid')` per obtenir l'instant de l'ocurrència. Mostrar dates no modifica els instants desats. «Pròximes 24 hores» significa `(now, now + 24 h]` en UTC, enumerant les dates locals que intersecten el període.

**Canvi d'hora, política de prototip:** una hora local ambigua usa la primera ocurrència (`fold=0`), una sola presa per data/hora. Una hora de medicació inexistent s'omet aquell dia, sense traslladar-la ni duplicar-la; una cita introduïda en una hora inexistent es rebutja. La comprovació es fa convertint local → UTC → local, sense confiar que construir ZoneInfo detecti l'error. La cita ambigua mostra l'offset seleccionat. És una concreció tècnica de demostració, sense planificador general ni criteri clínic.

`Clock` té només `now() -> datetime`; SystemClock usa UTC i FixedClock permet fixar/avançar el temps als tests, sense sleeps. `zoneinfo` necessita dades IANA; es preveu **tzdata** com a dependència mínima per a portabilitat, especialment a Windows, justificada per la [documentació Python 3.13](https://docs.python.org/3.13/library/zoneinfo.html#data-sources). No s'instal·la ara. A l'arrencada es comprova que Europe/Madrid està disponible, sense fallback silenciós a una zona incorrecta.

## 5. Operacions amb més risc funcional

### 5.1 Registre mèdic

MedicalRecordService centralitza les transicions de SPEC amb un mapa d'origen/destí i comprovacions per operació. Desar DRAFT no envia; enviar crea una sola visita SCHEDULED, fixa submitted_at i bloqueja el pacient. `review` desa correccions i confirmacions mèdiques. `request_tests` exigeix text; `resume_review` exigeix resultats nous. La validació exigeix les dades revisades, medicació confirmada, última visita completada i configuració cardíaca vàlida; activa propostes de prescripció en la mateixa transacció i deixa monitoring_active=false.

Si ja és PENDING_REVIEW, un segon submit retorna el registre existent sense crear visita; si és VALIDATED, repetir validate retorna l'aprovació existent sense tornar a activar prescripcions. No s'interpreten altres estats com a reintents vàlids. Les correccions mèdiques després de VALIDATED mantenen l'estat i no alteren mesures, alertes o revisions passades. La visita es completa explícitament com a simulada, encara que sigui futura, segons SPEC D3.

### 5.2 Monitoratge i atomicitat

Consentiment (`Patient.consent_granted`), connexió (`IoTDevice.connection_status`) i activació (`Patient.monitoring_active`) són dades diferents. MonitoringService agrupa totes les comprovacions d'activació/recepció. Retirar consentiment o desconnectar sempre desactiva; tornar a concedir o connectar mai reactiva automàticament.

El formulari de simulació rep un UUID4 nou en renderitzar-se. El comando conté event_id, dispositiu, constant i mode NORMAL/OUTSIDE; el simulador afegeix valor/unitat i instant per produir MeasurementEvent. `simulate` recupera l'esdeveniment ja desat si coincideixen UUID, dispositiu, constant i mode: no regenera valor o instant. Reusar UUID amb un altre comando és Conflict. `record`, que rep un esdeveniment ja generat, compara a més valor, unitat i measured_at; received_at no forma part de la identitat. Els camps rebuts no autoritzen l'accés i la identitat no es deriva de la data/hora.

Tots dos casos públics deleguen en un helper privat `_record_in_session` amb la Session exterior. Un conflicte concurrent de simulacions iguals es resol recuperant el primer esdeveniment segons el comando original, encara que cada intent hagués generat inicialment instants diferents. Un conflicte de record amb contingut diferent continua essent 409. No cal una taula genèrica de reintents: simulation_mode i les FK identifiquen el comando associat a event_id.

La recepció revalida precondicions **abans** de retornar un duplicat: amb consentiment retirat no s'aprofita un esdeveniment antic per generar res. Per a un esdeveniment nou, la transacció desa mesura, alertes necessàries i una Notification per alerta. La Strategy només prepara dades, de manera que un error de preparació també es pot revertir sense efectes externs.

```mermaid
sequenceDiagram
    actor Doctor as Metge assignat
    participant Web as Controlador
    participant Service as MeasurementService
    participant DB as Session / SQLite
    participant Factory as AlertFactory
    participant Strategy as NotificationStrategy
    Doctor->>Web: POST simulació + CSRF + event_id
    Web->>Service: simulate(actor_id, patient_id, command)
    Service->>DB: Obrir transacció i comprovar permisos/precondicions
    alt Esdeveniment existent i coincident
        DB-->>Service: Mesura i alertes existents
    else Esdeveniment nou vàlid
        Service->>DB: Afegir Measurement
        Service->>Factory: build si value fora de l'interval inclusiu
        Factory-->>Service: Alertes segons destinataris
        Service->>Strategy: prepare per cada alerta
        Strategy-->>Service: Dades de notificació simulada
        Service->>DB: Afegir Alert + Notification i commit únic
    end
    Service-->>Web: Resultat o error amb rollback
    Web-->>Doctor: Redirecció al detall amb confirmació
```

El diagrama omet la branca invàlida per simplicitat: qualsevol error previ al commit implica zero canvis. Una mesura normal es desa sense alertes. La comparació és estricta per a l'anomalia (`value < minimum` o `value > maximum`). La configuració avaluada i els valors es copien a l'alerta; després no es recalculen.

### 5.3 Historial de medicació: revisions amb vigència

S'escullen **revisions immutables amb horaris propis i resultats de presa dispersos**, en lloc de crear snapshots de totes les preses diàries. Això preserva també les no registrades i evita generar files per dies futurs, tasques periòdiques o event sourcing.

1. Una proposta té una revisió editable sense vigència. Validar-la fixa valid_from=now. Crear una prescripció després de VALIDATED la fa efectiva de la mateixa manera.
2. Modificar una prescripció activa a l'instant `t` tanca la revisió anterior amb valid_until=t i crea la següent amb valid_from=t. Els intervals d'ocurrències són **(valid_from, valid_until]**, amb final obert si NULL: la presa exactament a t ja ha vençut i conserva la revisió anterior, com exigeix SPEC. Un interval buit és permès si hi ha dues modificacions al mateix instant.
3. Retirar-la tanca la revisió a t, sense successora. Els noms/dosis/horaris de revisions efectives no s'editen ni s'esborren. Es tanca i es fa flush de la revisió vella abans d'afegir l'oberta per respectar l'índex únic.
4. Per consultar un dia/període, MedicationService enumera els horaris de les revisions que l'intersecten, incloses les de prescripcions retirades; no filtra només ACTIVE. Converteix cada data/hora local a UTC i conserva només les ocurrències dins la seva vigència. Una ocurrència sense MedicationIntake és NOT_RECORDED; una fila existent aporta el resultat.
5. Marcar/desmarcar exigeix ocurrència real, pacient propietari, data local d'avui i instant <=now. `set_intake(..., taken: bool)` fixa l'estat desitjat, no l'inverteix cegament. Si cal, insereix una fila amb FK a la revisió; al desmarcar manté la fila NOT_RECORDED i taken_at=NULL. Dos reintents no creen dues preses.

Exemple: revisió A vigent des d'ahir, hores 08:00/20:00; modificació a les 12:00 amb dosi B i hora 21:00. La presa d'avui a les 08:00 continua vinculada a A encara que mai es marqués; 20:00 desapareix de les futures i apareix 21:00 amb B. Retirar a les 22:00 preserva ambdues preses vençudes. La unicitat és de **prescripció lògica + data + hora**, no de revisió.

La conservació de revisions és I encara que la pantalla per consultar dies anteriors sigui S. No hi ha materialització en GET; una consulta no escriu. No s'implementen pautes complexes, solapaments de tractaments detectats automàticament ni planificació general.

### 5.4 Alertes i clau secundària

Una única taula Alert i un enum kind substitueixen la jerarquia persistent de P9. AlertFactory crea files consistents i missatges adequats al tipus; MEDICAL és I, els altres tipus S. No hi ha subclasses ORM buides per aparentar polimorfisme. `review_alert` només afegeix revisor/instant una vegada, sense renovar cap clau.

Si s'implementa S, una clau es genera amb `secrets.token_urlsafe`, és única, es desa només a la base local exclosa de Git i no s'exposa al pacient ni als logs. `valid_key(alert_id,key,at)` exigeix coincidència i issued_at <= at < expires_at, on expires_at=issued_at+24 h UTC. No hi ha endpoint d'accés amb clau. Els camps queden NULL al nucli I; les migracions i els tests de S s'afegeixen quan es desenvolupi, sense condicionar l'alerta mèdica bàsica.

## 6. Patrons i interfícies

| Patró | Problema / participants / benefici | Verificació prevista |
| --- | --- | --- |
| MVC amb serveis | Blueprints, models SQLAlchemy i Jinja2 separen HTTP, persistència i presentació; serveis reutilitzables per pacient/metge. | Fluxos del client Flask i proves directes de serveis amb el mateix resultat i autorització. |
| Application Factory de Flask | create_app compon aplicacions i extensions per configuració, sense estat d'aplicació lligat a imports. | Dues apps amb bases i clocks diferents no comparteixen dades/configuració. |
| **Simple Factory** d'alertes | AlertFactory.build + AlertKind + Alert construeixen el tipus i snapshots correctes en un punt. És una Simple Factory; no es presenta com el Factory Method GoF, perquè no hi ha subclasses de creador. | Extrems, risc, destinatari, unicitat i rebuig d'urgències no HIGH; variants S només quan existeixin. |
| Strategy de notificació | NotificationStrategy.prepare selecciona el mecanisme: InAppNotificationStrategy (I) o SimulatedExternalNotificationStrategy (S, canal cuidador/urgències). La primera prepara un avís intern al metge; la segona prepara un registre explícit de comunicació externa fictícia. | Contracte comú i dades de canal/destinatari; una estratègia de test que falla provoca rollback de tota la recepció. |

Application Factory i AlertFactory resolen problemes diferents. Amb només el nucli I, hi haurà un creador d'alerta mèdica i una estratègia interna; no s'afirmarà haver completat les variants S ni una comparació real de múltiples mecanismes de notificació. No s'afegeixen Singleton, Observer ni Repository.

Signatures orientatives, **sense implementar els fitxers**:

| Protocol o dades | Contracte |
| --- | --- |
| Clock | `now() -> datetime` conscient en UTC, no decreixent en una operació. |
| WearableSimulator | `generate(device_id: int, sign: VitalSignData, threshold: ThresholdData, mode: SimulationMode, event_id: UUID, at: datetime) -> MeasurementEvent`; mode NORMAL/OUTSIDE; retorna dades vàlides o SimulationUnavailable. No persisteix. |
| NotificationStrategy | `prepare(alert: AlertData, recipient: RecipientData, at: datetime) -> NotificationData`; pura, sense xarxa/commit; errors aborten l'operació exterior. |
| MeasurementEvent | Dataclass immutable: event_id, device_id, vital_sign_id, simulation_mode, value, unit, measured_at. received_at el fixa el servei. SimulationCommand conté event_id, device_id, vital_sign_id i mode, sense valors arbitraris del navegador. |
| Dades de formulari | ProfileData; RecordData (declaracions, visita); ReviewData (correccions/confirmacions); TestResultsData (text i visita opcional); ThresholdData (interval/risc/opcions); PrescriptionData (nom/dosi/unitat/llista de minuts). |
| Resultats | MeasurementResult (mesura/alertes i indicador de reintent); IntakeData; RecordView, PatientView i llistes de lectura sense lazy loading. No es retornen objectes Session. |

S'utilitza `typing.Protocol`; no cal ABC a més de Protocol ni un sistema de registre dinàmic. ManualWearableSimulator i les estratègies concretes implementen aquests contractes estructuralment. Per preparar una notificació a urgències S es valida risc alt i s'usa un destinatari fictici; no s'invoca cap servei real.

## 7. Contractes principals dels serveis

Convenció comuna: `actor_id` prové de la sessió autenticada; el servei recarrega User i verifica rol/assignació. P = pacient propietari; M = metge assignat; A = qualsevol dels dos sobre dades autoritzades. Tots els comandos públics fan una única transacció i retornen dades després del commit. Les precondicions detallades són les de SPEC, no només les validacions del formulari.

Errors de domini: `NotFound` per recurs inexistent/aliè; `Forbidden` per rol; `InvalidData` per format/domini; `InvalidTransition` per estat; `PreconditionFailed` per requisit absent; `Conflict` per identitat amb contingut diferent; `Busy` per bloqueig temporal. Qualsevol error deixa la persistència intacta. A les files, «sense canvi» en reintents no exclou tornar a verificar autorització i condicions vigents.

| Signatura orientativa | Actor i precondicions | Postcondició / persistència / reintent; errors específics |
| --- | --- | --- |
| `AuthService.authenticate(email: str, password: str) -> UserData` | Visitant; credencials correctes. | Lectura, comprova hash; InvalidCredentials genèric. login_user correspon al controlador, no al domini. |
| `ProfileService.update(actor_id: int, data: ProfileData) -> ProfileData` | Usuari sobre perfil propi; camps de SPEC vàlids; telèfon obligatori si el rol persistit és DOCTOR, opcional si és PATIENT. | Actualitza només camps permesos; mateixes dades, mateix resultat; InvalidData si el metge buida el telèfon o el format és invàlid. Rol/correu/assignació no formen part del DTO editable. |
| `MedicalRecordService.save_draft(actor_id: int, patient_id: int, data: RecordData) -> RecordView` | P; DRAFT; formats presents vàlids. | Desa parcialment; repetir dades no envia ni crea visites; InvalidData/InvalidTransition. |
| `MedicalRecordService.submit(actor_id: int, patient_id: int) -> RecordView` | P; DRAFT complet i visita futura. | PENDING_REVIEW, submitted_at i una visita; reintent en PENDING_REVIEW retorna existent; InvalidData/PreconditionFailed/InvalidTransition. |
| `MedicalRecordService.review(actor_id: int, patient_id: int, data: ReviewData) -> RecordView` | M; PENDING_REVIEW o VALIDATED. | Desa correccions/confirmacions; no toca revisions efectives de medicació; es gestionen amb MedicationService; InvalidData/InvalidTransition. |
| `MedicalRecordService.request_tests(actor_id: int, patient_id: int, note: str) -> RecordView` | M; PENDING_REVIEW; text no buit. | PENDING_TESTS, petició nova i resultat buit; mateixa petició ja pendent retorna existent sense esborrar resultats nous; diferent petició fora d'estat falla. |
| `MedicalRecordService.provide_results(actor_id: int, patient_id: int, data: TestResultsData) -> RecordView` | M; PENDING_TESTS; text vàlid i nova visita futura si s'indica. | Desa resultats i, si escau, visita SCHEDULED; no duplica mateixa visita pendent; InvalidData/InvalidTransition/Conflict. |
| `MedicalRecordService.resume_review(actor_id: int, patient_id: int) -> RecordView` | M; PENDING_TESTS amb resultats. | PENDING_REVIEW; repetir en revisió amb aquests resultats és sense canvi; PreconditionFailed/InvalidTransition. |
| `MedicalRecordService.complete_visit(actor_id: int, visit_id: int) -> VisitData` | M; registre en revisió/proves; visita pròpia SCHEDULED. | COMPLETED, completed_at=now; repetir completada retorna existent; no espera fins a scheduled_at per SPEC D3. |
| `MedicalRecordService.validate(actor_id: int, patient_id: int) -> RecordView` | M; PENDING_REVIEW, dades/medicació revisades, última visita completa, interval cardíac vàlid. | VALIDATED amb metge/instant, activa propostes en la mateixa transacció; no activa monitoratge; reintent VALIDATED sense canvis; PreconditionFailed/InvalidTransition. |
| `MonitoringService.set_consent(actor_id: int, patient_id: int, granted: bool) -> MonitoringData` | P; bool explícit. | Canvi de consentiment + ConsentEvent; retirada també desactiva. Mateix valor no duplica esdeveniments; concedir no activa. |
| `MonitoringService.set_active(actor_id: int, patient_id: int, enabled: bool) -> MonitoringData` | P; per activar: VALIDATED, consentiment, connexió i interval cardíac. | Fixa monitoring_active; apagar sempre és possible; repetir estat sense efectes; PreconditionFailed si s'intenta activar sense requisits. |
| `MonitoringService.set_connection(actor_id: int, device_id: int, connected: bool) -> MonitoringData` | M; dispositiu del pacient assignat. | Desa connexió; desconnectar desactiva; reconnectar no activa; reintent idempotent. |
| `MonitoringService.configure_threshold(actor_id: int, patient_id: int, vital_sign_id: int, data: ThresholdData) -> ThresholdData` | M; registre PENDING_REVIEW o VALIDATED; límits, unitat, risc i opcions vàlids. | Insereix/actualitza la configuració única; no reavalua mesures; InvalidData/InvalidTransition. |
| `MeasurementService.simulate(actor_id: int, patient_id: int, command: SimulationCommand) -> MeasurementResult` | M; totes les condicions actuals de recepció; mode disponible per a un esdeveniment nou. | Genera esdeveniment o recupera l'original per reintent i usa `_record_in_session`; SimulationUnavailable/Conflict. No invoca record públic ni obre dues transaccions. |
| `MeasurementService.record(actor_id: int, event: MeasurementEvent) -> MeasurementResult` | M; assignació i guardes M2; valor/unitat/instant vàlids. | Desa mesura+alertes+notificacions atòmicament; mateix UUID/contenut retorna existent; diferent contingut Conflict; InvalidData/PreconditionFailed. No hi ha endpoint d'ingesta extern. |
| `AlertService.build_for_measurement(session: Session, measurement: Measurement, threshold: Threshold, at: datetime) -> list[Alert]` | Intern a record, després de les guardes; no cridable des de rutes. | Avalua interval i usa Factory/Strategy; afegeix alertes/notificacions a la Session exterior, sense commit; normal retorna llista buida. |
| `AlertService.review(actor_id: int, alert_id: int) -> AlertData` | M; alerta del pacient assignat. | PENDING → REVIEWED amb revisor/instant; repetir conserva instant/clau; Forbidden/NotFound. |
| `AlertService.valid_key(alert_id: int, key: str, at: datetime) -> bool` / S | Intern/tests; no endpoint ni concessió d'accés. | Lectura; true només per coincidència i període de 24 h; false per incorrecta/caducada/inexistent; no renova. |
| `MedicationService.create(actor_id: int, patient_id: int, data: PrescriptionData) -> PrescriptionData` | M; registre en revisió o VALIDATED; dades i horaris vàlids. | Crea identitat i revisió proposta/activa segons estat. PRG evita repetir en recarregar, però dos POST de creació poden crear dos tractaments; SPEC no exigeix idempotència de creació ni unicitat per nom. |
| `MedicationService.update(actor_id: int, prescription_id: int, data: PrescriptionData) -> PrescriptionData` | M; PROPOSED o ACTIVE; dades vàlides. | Edita proposta o tanca/obre revisió efectiva segons §5.3; mateix contingut normalitzat és sense canvi i no crea revisió; InvalidTransition/InvalidData. |
| `MedicationService.withdraw(actor_id: int, prescription_id: int) -> PrescriptionData` | M; proposta o activa. | WITHDRAWN; tanca vigència si n'hi ha; repetició no canvia withdrawn_at; historial intacte. |
| `MedicationService.set_intake(actor_id: int, prescription_id: int, day: date, minute: int, taken: bool) -> IntakeData` | P; ocurrència real vençuda d'avui i pròpia. | Crea/actualitza resultat únic, no horaris; repetir estat manté resultat/instant; InvalidData/PreconditionFailed. |
| `QueryService.patient_view(actor_id: int, patient_id: int) -> PatientView` i `dashboard(actor_id: int) -> DashboardView` | A per pacient; M per dashboard. | Només lectura autoritzada: registre, mesures, medicació, avisos i comptadors; sense materialitzar preses. Consultes d'historial antic només si S. |

Canviar medicació declarada o propostes mentre el registre no és VALIDATED posa medication_reviewed=false fins a una nova confirmació del metge, dins la mateixa transacció. Les actualitzacions de tractament d'un registre ja VALIDATED no reobren el registre. Per crear prescripcions no s'afegeix un sistema general de claus d'idempotència: SPEC exigeix unicitat de preses. Submit, validate, revisió d'alertes, mesures i resultats de presa sí tenen la semàntica explícita anterior. Els formularis transmeten l'estat desitjat en lloc d'un toggle ambigu.

## 8. Blueprints, rutes i frontend

Totes les URL són orientatives i els identificadors són enters, excepte l'UUID intern d'esdeveniment. P/M/A tenen el sentit de §7. Una resposta POST correcta fa **303 cap a GET**; error de formulari renderitza de nou amb 422 i missatge localitzat; una transició/precondició impossible retorna 409. GET només consulta. El controlador passa `current_user.id`, mai el rol rebut d'un camp.

| Blueprint / mètode / URL | Rol | Responsabilitat i servei | Plantilla / resultat |
| --- | --- | --- | --- |
| auth GET, POST `/login` | Visitant | Formulari; authenticate i login_user si correcte. | `auth/login.html` / inici per rol |
| auth POST `/logout` | P/M | logout_user; esborrar sessió autenticada. | `/login` |
| core GET `/` | P/M | Inici i pròxims avisos; QueryService. | `core/patient_home.html` o `core/doctor_home.html` |
| core GET `/profile`; POST `/profile` | P/M | Consulta pròpia / ProfileService.update. | `core/profile.html` / perfil |
| medical_records GET `/medical-record/steps/<step>` | P | Llegir registre i pas 1–4, estat i resum. | `medical_records/step.html` amb components per pas |
| medical_records POST `/medical-record/steps/<step>` | P | save_draft per desar/continuar; no envia. | GET del mateix pas o següent |
| medical_records POST `/medical-record/submit` | P | submit amb confirmació de resum. | perfil o Salut amb estat pendent |
| health GET `/health` | P | Últims valors/historial/monitoratge; QueryService. | `health/overview.html` |
| health POST `/health/consent` | P | set_consent amb granted explícit. | `/health` |
| health POST `/health/monitoring` | P | set_active amb enabled explícit. | `/health` |
| medication GET `/medication` | P | Tractament, preses d'avui, pròximes; QueryService. Historial amb `?day=` només S. | `medication/overview.html` |
| medication POST `/medication/<prescription_id>/intakes` | P | set_intake amb dia/hora/estat verificats. | `/medication` |
| alerts GET `/notices` | P/M | Avisos propis de pacient o dels pacients assignats al metge; QueryService. | `alerts/notices.html` |
| medical GET `/medical`; GET `/medical/patients` | M | Dashboard o selecció de pacient; QueryService.dashboard. | `medical/dashboard.html` |
| medical GET `/medical/patients/<patient_id>` | M | Detall agregat i formularis M1–M4; patient_view. | `medical/patient_detail.html` |
| medical POST `/medical/patients/<patient_id>/record/review` | M | MedicalRecordService.review. | detall del pacient |
| medical POST `/medical/patients/<patient_id>/record/tests` | M | request_tests. | detall del pacient |
| medical POST `/medical/patients/<patient_id>/record/results` | M | provide_results, nova visita opcional. | detall del pacient |
| medical POST `/medical/patients/<patient_id>/record/resume` | M | resume_review. | detall del pacient |
| medical POST `/medical/patients/<patient_id>/record/validate` | M | validate. | detall del pacient |
| medical POST `/medical/visits/<visit_id>/complete` | M | complete_visit simulada. | detall autoritzat |
| medical POST `/medical/devices/<device_id>/connection` | M | set_connection. | detall autoritzat |
| medical POST `/medical/patients/<patient_id>/thresholds/<vital_sign_id>` | M | configure_threshold. | detall del pacient |
| medical POST `/medical/patients/<patient_id>/simulate` | M | MeasurementService.simulate amb UUID estable. | detall del pacient |
| medical POST `/medical/patients/<patient_id>/prescriptions` | M | MedicationService.create. | detall del pacient |
| medical POST `/medical/prescriptions/<prescription_id>/edit` | M | MedicationService.update. | detall autoritzat |
| medical POST `/medical/prescriptions/<prescription_id>/withdraw` | M | MedicationService.withdraw. | detall autoritzat |
| medical POST `/medical/alerts/<alert_id>/review` | M | AlertService.review. | detall autoritzat o avisos |

Els formularis mèdics reutilitzen els de cada mòdul; no cal un segon controlador de negoci. Els enllaços Salut/Medicació de l'inici mèdic porten a la selecció de pacient i després a la secció corresponent del detall. El pacient consulta el registre enviat en mode només lectura. Cancel·lar és navegació GET, sense cridar una escriptura. No hi ha rutes funcionals per a les quatre entrades «Pròximament» ni endpoint per a claus temporals.

`base.html` defineix idioma català, viewport, enllaç de salt al contingut, capçalera i navegació Inici/Avisos/Perfil. Components: macros de camps amb label, errors associats i resum d'errors; targetes; estats buits; flash/avisos amb text; botons amb icona i etiqueta. Cada pantalla reutilitza aquests components i els wireframes W1, W6–W12, W14 i W16; login i detall amplien el disseny per necessitat funcional. Les dades sensibles no van en atributs HTML ocults innecessaris.

Bootstrap 5 i Lucide es distribueixen a `static/vendor/` amb versió i llicència; no CDN, Node.js ni build frontend. CSS propi aplica exactament la paleta i dimensions d'AGENTS. JavaScript només millora interaccions/confirmacions i desactiva doble clic; els permisos i la correcció no en depenen. No s'utilitza JavaScript per consultar la base de dades ni per duplicar les regles de validació del servidor.

## 9. Seguretat i configuració

Flask-Login gestiona identitat i sessió; `generate_password_hash`/`check_password_hash` de Werkzeug eviten contrasenyes en clar. El user_loader recupera el compte per id i el servei torna a comprovar rol/propietat. AccessPolicy conté funcions concretes `require_patient_owner`, `require_assigned_doctor` i `require_patient_access`, reutilitzades a totes les lectures/escriptures. La FK del recurs s'utilitza per descobrir el pacient real, sense confiar en patient_id del formulari.

CSRFProtect s'inicialitza globalment i tots els POST, inclosos login/logout i simulació, inclouen token. Els formularis es validen al servidor; Jinja2 manté autoescape i no es marca text mèdic com a HTML segur. La [documentació Flask-WTF](https://flask-wtf.readthedocs.io/en/1.2.x/csrf/) descriu aquesta protecció global. Una URL next d'inici de sessió només admet destinació local validada.

| Configuració | Decisió |
| --- | --- |
| Compartida | SQLAlchemy, noms de restriccions, CSRF activat, Europe/Madrid, recursos locals i límit raonable de mida de petició. No dades mèdiques ni claus als cookies de sessió. |
| DevelopmentConfig | SQLite a `instance/seniorlife.sqlite`; servidor local; SECRET_KEY des de `SENIORLIFE_SECRET_KEY`; si falta, error clar, sense secret fix al codi. Debug només si l'equip l'activa explícitament en local. |
| TestingConfig | TESTING=True, secret de test fictici explícit, SQLite temporal indicat per fixture, FixedClock. Mateixes FK/CHECK; CSRF activat als tests HTTP, no desactivat globalment per comoditat. |
| Cookies | HttpOnly=True, SameSite=Lax; Secure=True si hi ha HTTPS, False únicament a la demo HTTP local; sense remember-me persistent. |
| Errors | 302 a login si no hi ha sessió; 403 rol; 404 recurs aliè/inexistent; 400 CSRF; 422 dades; 409 estat/conflicte; 503 bloqueig DB; 500 genèric. Missatges en català, rollback i sense traces al navegador. |
| Fora de Git | `.venv/`, `instance/`, fitxers SQLite i journals/WAL, `.env` amb valors locals, claus, caches, cobertura/htmlcov i logs. Es versionen migracions, requisits, llicències i `.env.example` sense secrets. |

Les variables es llegeixen amb `os.environ`; `.env.example` documenta noms, no implica lectura automàtica ni dependència python-dotenv. No s'instal·la email-validator per a un correu de login immutable. Les versions compatibles exactes es fixaran i verificaran a l'inici de la implementació; no s'afirmen provades ara. Només tzdata s'afegeix al stack per necessitat de zona horària a Windows. Totes les persones, medicaments i destinataris són ficticis; no s'afirma seguretat clínica de producció ni certificació RGPD/WCAG.

## 10. Tests, demostració i traçabilitat

Les unitàries cobreixen funcions pures de transició, validació, intervals, ocurrències/revisions, Factory i Strategy. Les d'integració exerceixen serveis amb SQLite real i rutes Flask; no es mockegen permisos ni commits en les proves que han de verificar-los. El test client comprova CSRF amb formularis reals, sessions, missatges i PRG, a més del resultat de la base de dades.

Fixtures: `app` de create_app(TestingConfig), `tmp_path` per base de dades nova per test, sessionmaker, FixedClock, client Flask, dos metges i dos pacients assignats a metges diferents, wearable i registre DRAFT/VALIDATED segons el cas. Les dades es creen en ordre respectant FK i sense compartir estat entre tests. Es pot usar metadata.create_all exclusivament en fixtures ràpides; un test de migracions separat executa totes les revisions sobre una base temporal buida i comprova les mateixes restriccions. No es toca `instance/seniorlife.sqlite`.

| Mòdul / requisits de SPEC | Components | Tests futurs i evidència |
| --- | --- | --- |
| M0: RF-M0-01, RF-M0-02, RF-M0-03, RF-M0-04 | User, Patient, Auth/ProfileService, AccessPolicy, auth/core | `test_auth`, `test_access`, `test_profile`, `test_navigation`: credencials, sortida, manipulació d'id/rol, cancel·lació, estats buits i entrades pendents; metge sense telèfon rebutjat al servei i pel CHECK, pacient sense telèfon admès. |
| M1: RF-M1-01, RF-M1-02, RF-M1-03, RF-M1-04, RF-M1-05 | MedicalRecord/VisitService, record forms, detall mèdic | `test_record_transitions`, `test_medical_record_flow`: esborrany persistent, enviar/validar repetits, proves sense resultats, visita simulada i bloqueig d'edició del pacient. |
| M2 I: RF-M2-01, RF-M2-02, RF-M2-03 | Monitoring/MeasurementService, Clock, ManualWearableSimulator | `test_monitoring`, `test_measurements`: cada prerequisit absent, retirada/reconnexió, valors/unitats/instants, historial, UUID coincident/conflictiu i generació normal/anòmala. |
| M2 S: RF-M2-04 | VitalSign i la mateixa lògica genèrica | `test_extra_vitals`: dominis/units d'oxigen, passos, temperatura i son, sense sistemes especialitzats. |
| M3 I: RF-M3-01, RF-M3-02, RF-M3-03, RF-M3-04 | Prescription/Revision/Schedule/Intake, MedicationService | `test_medication_rules`, `test_medication_history`, `test_intakes`: múltiples hores, hores repetides, límits de vigència, retirada, avui/futur, idempotència i preservació de vençudes mai registrades. |
| M3 S: RF-M3-05 | Consulta antiga sobre les mateixes revisions | `test_past_intakes_view`: dia anterior, tractament retirat, només lectura. La integritat històrica ja es prova a I. |
| M4 I: RF-M4-01, RF-M4-02, RF-M4-03 | Threshold, Alert, Notification, Factory/Strategy, AlertService | `test_thresholds`, `test_alerts`, `test_measurement_atomicity`: igualtat amb extrems, fora de límit, risc, reintents, revisió i error injectat abans del commit sense cap fila parcial. |
| M4 S: RF-M4-04, RF-M4-05 | Variants externes simulades i clau temporal | `test_external_notification_strategies`, `test_temporary_keys`: tres alertes sense duplicats, urgències sempre HIGH, abans/emissió/just abans de 24 h/exactament 24 h/després, clau incorrecta i cap ruta externa. |
| M5: RF-M5-01, RF-M5-02 | QueryService i Blueprint medical | `test_medical_dashboard`, `test_patient_detail`: llistes/comptadors només assignats, estat buit, accions amb les mateixes guardes i denegació al segon metge. |

Cada test referencia el CA del mateix sufix RF. Proves transversals addicionals: insercions amb FK/UNIQUE/CHECK invàlids; dues apps aïllades; round-trip UTC; canvi de dia i DST; dues connexions per a retirada/recepció concurrents i conflicte de UUID; intents fallits no alteren la base. La cobertura del 80% és orientativa, sense tests superficials ni requisit acadèmic inventat.

`scripts/seed_demo.py` crea idempotentment comptes amb correus reservats de demostració i contrasenyes públiques només per a la demo, emmagatzemades amb hash. Com a mínim: metge A/pacient A DRAFT i metge B/pacient B VALIDATED amb tractament fictici i preses vençudes consultables. Tots dos pacients comencen sense consentiment i amb monitoratge desactivat. El seed comprova l'estat existent i no sobreescriu canvis ni fa reset; una col·lisió incompatible avorta sense canvis. No s'inclou la base generada a Git.

El recorregut d'acceptació és el de SPEC: esborrany → enviament → revisió/visita → validació → consentiment/activació → mesura normal/anòmala → avís/revisió → presa/desmarcatge → retirada amb bloqueig. Es verifica també l'accés creuat denegat. La revisió visual cobreix tauleta i mòbil, focus/teclat, labels, errors i text/iconografia; no és una auditoria WCAG completa.

## 11. Correspondència amb els UML i decisions pendents

| Original | Implementació proposada / adaptació justificada |
| --- | --- |
| P8 Usuari, Persona i Metge | User separa compte/rol; Patient afegeix perfil i metge assignat. No es reprodueix l'herència Persona social. DNI, col·legiació i centre no són necessaris per a comptes ficticis i queden fora. |
| P8 Visita, Data, ModalitatVisita, Mes | MedicalVisit conserva usuari/metge i data com a instant; visites només virtuals simulades. date/datetime/ZoneInfo substitueixen classes de data/mes. No hi ha implementació presencial real. |
| P8 prescripcioMedicaments: String[] | Declaració inicial textual a MedicalRecord; Prescription, Revision, Schedule i Intake representen tractament aprovat i resultats segons SPEC. Les revisions preserven el passat sense copiar tot el calendari. |
| P8 XarxaSocial, Amic, Familiar, Infermer, CentreSanitari | Fora de V1; també les generalitzacions completes/solapades i el còmput numPersones. No s'introdueixen taules socials buides. |
| P8 telèfon sanitari obligatori | Regla alineada amb P8 per ajust aprovat: el metge té telèfon obligatori al formulari, servei i CHECK condicionat pel rol. La columna continua nullable per permetre el telèfon opcional del pacient. |
| P9 DispositiuIoT i ConstantVital | IoTDevice/VitalSign, un wearable per pacient i constants habilitades per Threshold. Potència/freqüència de mostreig s'ometen perquè el simulador és manual. |
| P9 Mesura: arrays i identitat data/hora | Measurement escalar amb FK a constant/unitat, PK Integer i event_id UUID. Una parella valor/unitat preserva la restricció de longitud igual; UUID permet episodis diferents al mateix instant i reintents idempotents. |
| P9 Llindar associat a constant | Threshold també pertany al pacient; UQ(patient,constant), minimum < maximum i unitat de la constant es preserven. La relació dispositiu–constant es deriva de les configuracions del pacient; no requereix taula many-to-many. |
| P9 Usuari /monitoritza 1..* | Un pacient encara no validat pot tenir zero constants actives; consentiment i activació són separats i explícits segons SPEC. Patient i ConsentEvent són ampliacions funcionals necessàries. |
| P9 Alerta i subclasses | Alert.kind en una taula, identitat per episodi/tipus; risc i snapshots persistits. Urgències només HIGH preservat; cuidador/urgències són simulats S. Telèfon/ambulància/història clínica reals no s'implementen. |
| P9 clau temporal de 24 h | Camps nullable S i generació amb secrets, caducitat verificable en UTC. No es conserva el tipus Integer del model conceptual: clau opaca String, sense portal extern ni substitució d'autorització. |
| P7 Interfície / Aplicació / Perfils / Wearable | Blueprints+formularis / serveis / models / simulador. Es conserven consulta, validació, correcció, cancel·lació i aprovació definitiva; el wearable no executa regles ni envia dades físicament. |
| P10 | Layout i components reutilitzables; quatre passos separats, detall mèdic complementari i simulació etiquetada. Login afegit per necessitats d'autenticació, sense ampliar l'abast social. |

**Decisions adoptades:** SQLAlchemy sense repositoris; 15 taules per al conjunt previst, amb Doctor com a rol; sessions curtes i transacció única; enums amb CHECK; instants UTC enters; horaris locals simples; revisions immutables; una taula d'alertes; recursos frontend locals. Les variants S comparteixen aquesta base i no exigeixen subsistemes nous.

**Riscos i simplificacions possibles:** la medicació i les fronteres temporals requereixen més cura que les pantalles. Es limita la consulta a dies/períodes sol·licitats i horaris diaris. No se simplifica a sobreescriure prescripcions perquè perdria les vençudes no registrades exigides per SPEC. Si falta temps, es deixen fora les quatre funcionalitats S abans de reduir els tests de permisos, atomicitat o historial. Una possible simplificació funcional a proposar seria impedir editar la pauta a mig dia, però canviaria SPEC i no s'adopta aquí.

**Pendent de contrast:** enunciat/rúbrica P11 i còpia de compromís amb rols d'equip divergents. La discrepància de telèfon P8/SPEC queda resolta amb l'ajust aprovat: obligatori per al metge i opcional per al pacient. La política DST anterior queda aprovada per a la demostració i no canvia els horaris diaris de SPEC. Les versions de dependències i el comportament del runtime SQLite s'han de provar en implementar. No es dona per executat cap test o patró.

La fase actual acaba amb aquest document. No s'ha creat l'arbre previst, codi, entorn virtual ni `ROADMAP.md`, i no s'han modificat `AGENTS.md`, `SPEC.md` o els originals.

## 12. Estat implementat fins a Medical workflow

**Extensió autoritzada de visites (05/12/2026):** es reutilitza MedicalVisit, amb `purpose=INITIAL/FOLLOW_UP`, `reason`, `modality=VIDEO/IN_PERSON`, `request_note`, `response_note`, `requested_at` i estat addicional `REQUESTED`; `scheduled_at` és nullable només mentre es demana hora. La migració incremental `91c4e6b28a30` conserva totes les visites anteriors com INITIAL/VIDEO. L'índex d'una visita SCHEDULED per registre queda limitat a INITIAL: les consultes de prerequisits i les operacions del registre també filtren INITIAL. VisitService gestiona petició i programació amb permisos i transacció única; les consultes retornen dades materialitzades. No s'afegeix cap subsistema d'agenda ni cap canvi de registre/monitoratge. Les FK record_id/doctor_id vinculen la petició al pacient del registre i al metge assignat. El Blueprint visits ofereix GET/POST `/health/visit-request` per al propietari i GET/POST `/medical/visit-requests/<id>/schedule` per al metge assignat; els POST correctes fan 303 i tots tenen CSRF.

Actualització del 04/12/2026: Foundation aprovada i fase 2 implementada segons el disseny existent; evidències i límits a ROADMAP §10.2. No es redissenya l'arquitectura. M0/M1 i els prerequisits de medicació/llindars són executables; M2/M3/M4 complets i els patrons de simulació/alertes continuen sent disseny de fases posteriors.

- Migració `d77ba74eb6a0` amb les set taules de fase 2 i DRAFT per als pacients de Foundation; cap alteració de dades de compte ni d'assignació. BigInteger físic per a UTCInstant, CHECK i índexs parcials revisats.
- `interfaces/medical.py` conté RecordData, ReviewData, PrescriptionData i ThresholdData. `ReviewData.no_treatment` és una confirmació explícita d'entrada, no un nou flag desconnectat: el servei només confirma absència si no hi ha propostes/tractament vigent; medication_reviewed persisteix la revisió i es revoca quan canvien declaració o propostes. No s'afegeix cap entitat UML nova respecte al disseny aprovat.
- Els comandos de MedicalRecordService i configuració retornen `None` després del commit; `MedicationService.create` retorna l'id. QueryService prepara diccionaris amb valors i llistes ja materialitzats, sense ORM lazy. És una concreció lleugera de les signatures orientatives de §7, sense abstraccions noves.
- `controllers/medical.py` agrupa operacions sota `/medical/patients/<patient_id>/...`; la visita i la proposta també inclouen el pacient a la URL. Es comprova que el recurs pertany al pacient de la ruta i el servei torna a comprovar rol/assignació sobre la FK real. Els controladors no implementen transicions.
- S'implementa edició/descart de propostes; les revisions efectives són immutables. Crear tractament nou amb registre VALIDATED l'activa immediatament. Canviar/retirar tractament actiu i les preses queden per a fase 3. No existeixen endpoints d'activació, ingesta, wearable o generació d'alertes.
- Llindars limitats a CARDIAC/bpm, risc LOW/MEDIUM/HIGH i destinatari MEDICAL implícit; els flags externs del model resten falsos. Les opcions S no tenen controls operatius. Aprovar no escriu consentiment ni activa monitoratge.
- Els quatre passos i el detall mèdic reutilitzen Foundation. S'afegeixen només regles CSS locals de flux mèdic; es conserva paleta, tipografia, recursos locals i navegació. El seed respecta registres existents; B VALIDATED només es prepara quan manca el seu registre en una base nova.

### Ampliació de Medication — 05/12/2026

S'implementa §5.3 sense canviar-ne el model: migració `83f2d10a7c61`, `MedicationIntake` amb les dues FK compostes, unicitat lògica i CHECK de resultat/instant. `MedicationService.update/withdraw` gestionen tractaments vigents; es conserven els contractes `update_proposal/withdraw_proposal` de fase 2. `occurrences` reconstrueix períodes autoritzats sense escriure i `daily_view` prepara avui, progrés i `(now,now+24h]`; no hi ha pantalla d'historial S. `set_intake` fixa l'estat desitjat, retorna `None` després del commit i conserva l'instant en reintents iguals. Els bloquejos SQLite continuen retornant 503 amb rollback; cap procés en segon pla.

El Blueprint medication proporciona GET `/medication` i POST `/medication/<prescription_id>/intakes`. Les rutes mèdiques existents incorporen edició/retirada activa i historial de revisions; una retirada repetida continua autoritzada encara que ja no aparegui al tractament vigent. La UI quotidiana i la professional comparteixen paleta i components, amb inicis diferenciats segons SPEC. M2/alertes i els seus patrons continuen pendents de fase 4.

### Ampliació de Monitoring & alerts — 05/12/2026

Migració `405236cb17e5`: ConsentEvent, IoTDevice, Measurement, Alert i Notification,
amb FK, unicitat i CHECK. Prepara un rellotge simulat per pacient existent sense
modificar consentiment/activació ni fabricar mesures. Seed idempotent preservat.

`MonitoringService` centralitza permís, activació i connexió. `MeasurementService`
revalida permisos i guardes també en reintents, conserva l’esdeveniment original,
rebutja UUID conflictiu i desa mesura/alerta/notificació en una sola transacció.
Un IntegrityError només permet recuperar l’esdeveniment si existeix i coincideix;
els bloquejos SQLite continuen provocant rollback i 503. `ManualWearableSimulator`
implementa el Protocol WearableSimulator; AlertFactory és una Simple Factory
MEDICAL i InAppNotificationStrategy implementa NotificationStrategy, sense I/O.
Els llindars històrics són snapshots i els extrems són inclusius. Les úniques
mutacions d’una alerta existent són els camps de revisió mèdica idempotent.

Es concreten les rutes agrupant connexió i simulació sota el pacient autoritzat:
POST `/medical/patients/<patient_id>/connection` i `/simulate`, POST
`/medical/alerts/<alert_id>/review`; consentiment/activació a `/health/consent` i
`/health/monitoring`, historial a `/health/history`. Els formularis transmeten
l’estat desitjat i l’UUID; el servidor deriva dispositiu i constant del pacient.
Sense endpoint d’ingesta externa. Les lectures materialitzen dades sense ORM lazy.

Avisos agrega MedicationService.daily_view i les consultes autoritzades de visites
i alertes. La macro `components/notices.html` rep icona, títol, descripció, data i
enllaç: permet una futura categoria d’activitats sense crear ara dades ni serveis
socials. No s’implementen constants secundàries, canals externs o clau temporal.

### Ampliació d'Activitats i grups — 05/12/2026

Migració additiva `ca0e578fe714` després de `405236cb17e5`: `interest_group`,
`group_membership` i `activity`. Categoria StrEnum amb CHECK, nom de grup únic,
parella pacient/grup única, dates de baixa coherents, camps obligatoris no buits,
FK i índexs per grup/instant. No s'alteren taules mèdiques ni es fan esborrats en baixa.

`ActivityService.groups/detail/upcoming/set_membership` revalida sempre el pacient
propietari amb AccessPolicy. Consultes retornades com a diccionaris materialitzats;
comandos amb una transacció, alta/baixa idempotents i rollback/503 per bloqueig.
Catàleg petit: categoria es filtra en SQL i nom/descripció amb `casefold` Python,
per respectar majúscules amb accents i tractar `%`/`_` literalment a SQLite.
UTCInstant i Clock existents, ordre `(starts_at,id)`, futur estricte `starts_at > now`.

Blueprint `activities`: GET `/activities` (pestanyes `mine/discover`, `q`, `category`)
i `/activities/groups/<group_id>`; POST al detall amb `/join` o `/leave`.
La identitat del pacient prové de la sessió; camps d'identitat injectats es deneguen.
CSRF global i baixa amb confirmació obligatòria; PRG 303. Inici presenta les dues
primeres activitats i Avisos totes les futures, amb la macro existent, sense generar
Notification ni processos nous. `seed_activities` comparteix la transacció del seed:
només crea activitats en crear el grup i conserva pertinences amb baixa registrada.

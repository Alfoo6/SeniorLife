# SeniorLife — Pla d'implementació incremental

**Autorització vigent del 06/12/2026:** ampliació completa de Contactes i
Missatges segons SPEC §10, amb verificació funcional, seguretat, persistència,
migracions, seed i revisió visual. Substitueix el tancament social provisional
anterior. Videotrucades continua pendent. Sense commits/push ni altres ampliacions.

**Resultat:** ampliació completada i comprovada; funcionalitats, models i decisions
a SPEC §10 i ARCHITECTURE. Evidència detallada d'aquesta iteració a §10.11.

**Revisió humana del 05/12/2026:** Activitats aprovada satisfactòriament.
Desenvolupament funcional tancat provisionalment. Autoritzada només la comprovació
de distribució de §10.7, sense iniciar l'auditoria final ni fer commit/push.

**Actualització d'abast del 05/12/2026:** autoritzada exclusivament l'ampliació
Activitats i grups després de fase 4 i abans de Quality & delivery. No s'inicia
l'auditoria final ni cap altra ampliació. Revisió humana abans de compartir;
sense commits ni push. La traçabilitat nova és a SPEC §7 i evidències a §10.6.

Pla del 04/12/2026 per al lliurament del 18/12/2026. Referències: [AGENTS.md](AGENTS.md), [SPEC.md](SPEC.md) i [ARCHITECTURE.md](ARCHITECTURE.md). L'especificació i l'arquitectura estan aprovades, amb telèfon obligatori per al metge i opcional per al pacient. **Foundation aprovada per l'equip després de la implementació, l'auditoria tècnica independent i una revisió visual humana satisfactòria.** Aquest document ordena el treball; no redefineix els contractes ni el model.

## 1. Prioritat, dependències i estat

El nucli entregable són els **21 requisits I** de SPEC. Els quatre requisits S es reserven a la fase 6, juntament amb millores opcionals tècniques/visuals. Les funcionalitats fora d'abast de SPEC continuen excloses. Les 12 hores del commitment són una estimació de l'equip, no una garantia de temps humà o d'execució de Codex. Es prioritza completar les fases 1–4 aviat i reservar temps per a la fase 5 abans del 18/12; la fase 6 no condiciona l'entrega.

| Fase | Depèn de | Resultat de la fita | Estat inicial / evidència |
| --- | --- | --- | --- |
| 1 — Foundation | Documents aprovats; Python 3.13 verificable | Aplicació navegable amb accés, perfil i identitat visual | Aprovada; revisió humana satisfactòria comunicada per l'equip. Correccions d'auditoria verificades; §10.1–10.2 |
| 2 — Medical workflow | Fase 1 verificada | Registre validable amb medicació i llindars reals | Aprovació humana funcional i qualitat visual satisfactòria comunicades per l'equip el 05/12/2026. Reorientació de producte a §10.3; evidència tècnica de fase 2 a §10.2 |
| 3 — Medication | Fase 2 verificada | Tractament i preses funcionals sense perdre historial | Aprovació visual i funcional satisfactòria comunicada per l'equip el 05/12/2026; §10.3–10.4. Ajustos autoritzats de targetes i visites a §10.4 |
| 4 — Monitoring & alerts | Fases 2–3 verificades | Flux cardíac i alertes completes; tot el nucli I disponible | Implementada; revisió humana pendent. Evidències a §10.5 |
| Ampliació — Activitats i grups | Fase 4 verificada automàticament; autorització explícita | Descoberta, pertinença i agenda amb Inici/Avisos | Aprovació humana satisfactòria comunicada per l'equip. §10.6–10.7 |
| 5 — Quality & delivery | Fases 1–4 verificades | V1 entregable amb evidències i instruccions reproduïbles | Pendent / sense execució |
| 6 — Optional improvements | Fase 5 completada i autorització explícita per a les ampliacions escollides | Millores seleccionades, sense regressions del nucli | Pendent / no autoritzada encara |

**Autorització posterior del 05/12/2026:** Activitats i grups és l'última
ampliació funcional autoritzada. La revisió final continua sense iniciar-se.

**Dependències que no es poden simular:**

- La fase 1 només necessita User i Patient; no crea registres VALIDATED, wearables ni taules buides dels mòduls futurs.
- La fase 2 incorpora Prescription, PrescriptionRevision i MedicationSchedule, així com VitalSign cardíac i Threshold. La validació comprova una revisió mèdica real de la medicació —o absència explícita— i llindars persistits vàlids. Les propostes s'activen amb vigència real en validar. No hi ha aprovació incondicional ni flags desconnectats de dades i operacions reals.
- La fase 3 amplia aquests components i incorpora MedicationIntake. La preservació històrica és I encara que consultar dies anteriors a la interfície sigui S.
- La fase 4 afegeix dispositiu, consentiment, mesures, alertes i notificacions; reutilitza la configuració de fase 2. VALIDATED mai implica monitoratge actiu automàticament.
- La demo i les migracions creixen amb cada fase: no s'intenten crear fixtures de models encara inexistents. Els comptadors o botons futurs s'ometen o indiquen l'estat pendent, sense dades inventades.

Cada RF citat cobreix el **CA amb el mateix sufix** a SPEC. «Parcial» significa infraestructura o recorregut incomplet: no autoritza marcar el RF/CA com a superat. Les comprovacions d'un requisit ja completat es mantenen a les fases posteriors.

## 2. Protocol comú d'execució

1. Llegir els quatre documents de planificació i les instruccions aplicables.
2. Inspeccionar Git, fitxers, migracions, dependències i comprovacions reals; preservar els canvis existents.
3. Executar exclusivament la fase autoritzada i verificar-ne les dependències; no crear esquelets de fases futures.
4. Implementar funcionalitat i tests significatius conjuntament, amb migracions incrementals i dades fictícies.
5. Executar les comprovacions dins de `.venv`, amb l'intèrpret verificat de Python 3.13.
6. Corregir els errors i repetir els checks afectats; no eliminar ni rebaixar tests perquè passin.
7. Comprovar arrencada al navegador i els fluxos implementats. Indicar clarament les funcions encara pendents.
8. Actualitzar les checklists i l'estat amb evidència: RF/CA, codi i tests corresponents, ordres executades i resultat, migracions, recorregut visual i limitacions. Una tasca no provada continua pendent.
9. Presentar canvis, tests, comprovacions no executades, limitacions i següent fase proposada.
10. **Aturar-se per a revisió humana.** No iniciar la fase següent ni fer commits/push sense autorització explícita.

Comprovacions comunes des de l'arrel, **només després de crear el venv en fase 1**:

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest --cov=src/app --cov-report=term-missing
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m flask --app src.app:create_app db upgrade
.\.venv\Scripts\python.exe -m flask --app src.app:create_app run
```

Les dues últimes ordres usen configuració local amb SECRET_KEY definida fora de Git. Els tests sempre tenen base SQLite aïllada. Un `upgrade` sobre una base buida es prova en un destí temporal separat, sense esborrar la base de la demo. Les execucions reals es registren a §10.1. No s'imposa una quantitat de tests ni un 80% obligatori: es revisen les mancances de negoci, permisos i integritat que la cobertura revela.

## 3. Fase 1 — Foundation

**Objectiu:** aplicació executable al navegador amb accés, perfil i aspecte SeniorLife. **Dependència:** planificació aprovada; localitzar un intèrpret real Python 3.13 i comprovar-ne versió i executable abans d'usar-lo. Si manca, resoldre la disponibilitat del runtime; no substituir-lo silenciosament per una altra versió.

**Cobertura:** RF-M0-01 i RF-M0-03 (CA-M0-01, CA-M0-03). RF-M0-02 / CA-M0-02 parcial: autorització bàsica provada sobre els recursos existents, ampliada fins a fase 4. RF-M0-04 / CA-M0-04 parcial: estructura i etiquetes d'inici; Salut i Medicació encara no són funcionals.

**Tasques:**

- [x] Crear `.venv` amb Python 3.13; preparar requirements d'execució/desenvolupament amb versions compatibles comprovades, inclòs tzdata, i instal·lar-les només al venv.
- [x] Preparar `.gitignore`, `.env.example`, configuració local/test, Pytest, pytest-cov i Ruff; mantenir secrets, SQLite i caches fora de Git.
- [x] Crear Application Factory i inicialitzar SQLAlchemy, Flask-Migrate, Flask-Login i Flask-WTF/CSRF. Preparar sessions, FK SQLite, Clock i UTCInstant necessaris des dels primers models.
- [x] Implementar User, Patient i migració inicial. Aplicar FK/UNIQUE/CHECK, inclòs telèfon obligatori condicionat al rol DOCTOR; format al servei/formulari.
- [x] Preparar seed idempotent de dos metges amb telèfon i dos pacients assignats a metges diferents; només comptes/perfils en aquesta fase.
- [x] Implementar sessió, autorització bàsica al servidor, consulta/edició/cancel·lació de perfil, errors i PRG.
- [x] Crear layout, components, paleta, Bootstrap/Lucide locals i inici per rol segons W1/W16. Salut i Medicació indiquen «Previst per a V1 · encara no operatiu»; les altres quatre entrades, «Pròximament».
- [x] Afegir i executar els primers tests unitaris/integració i les comprovacions comunes; comprovar arrencada i recorregut HTTP dels quatre comptes.
- [x] Revisió visual humana de Foundation satisfactòria, comunicada per l'equip després de l'auditoria independent. No s'hi atribueixen proves específiques d'accessibilitat ni dispositius no documentats.

**Components:** fitxers de dependències/configuració; `src/app/{__init__,config,extensions,persistence,time_utils}.py`; models User/Patient i tipus; serveis auth/profile/access; Blueprints auth/core, formularis, templates/static; `migrations/`, `scripts/seed_demo.py`, `tests/conftest.py` i tests M0. No s'exigeix crear la resta de l'arbre d'ARCHITECTURE encara.

**Tests i sortida:** credencials correctes/incorrectes, logout, CSRF, edició persistent i cancel·lació; nom/telèfon invàlids; metge sense telèfon rebutjat al formulari, servei i CHECK; pacient sense telèfon admès; intents de canviar rol/assignació i d'accedir a perfil aliè denegats; FK/unicitat; aïllament de tests; migració inicial i round-trip UTC.

**Finalització i resultat executable:** aplicació arrencable amb recursos locals, dos rols operatius i perfil persistent, comprovacions superades i mòduls futurs identificats honestament. **Revisió humana:** iniciar sessió amb cada rol, editar/cancel·lar perfil i revisar la pantalla principal. **Retallada possible:** reduir decoració i interaccions JavaScript; conservar layout, accessibilitat bàsica, permisos, CSRF i tests.

## 4. Fase 2 — Medical workflow

**Objectiu:** enviar, revisar i validar el registre amb prerequisits reals. **Dependència:** fase 1 executable i verificada.

**Cobertura:** RF-M1-01, RF-M1-02, RF-M1-03, RF-M1-04, RF-M1-05 i CA-M1-01–05; RF-M4-01 / CA-M4-01 per a la configuració imprescindible. Amplia RF-M0-02. RF-M3-01, RF-M3-02 i RF-M5-01, RF-M5-02 són parcials fins a les fases 3/4.

**Tasques:**

- [x] Incorporar MedicalRecord/MedicalVisit i migracions; crear DRAFT per als pacients existents sense perdre perfils.
- [x] Incorporar el mínim real de Prescription/PrescriptionRevision/MedicationSchedule: propostes amb nom/dosi/unitat/horaris, confirmació mèdica i activació amb vigència en validar.
- [x] Incorporar VitalSign cardíac i Threshold, amb configuració real per pacient, unitat, risc i restriccions. No crear encara Measurement, Alert o Notification.
- [x] Implementar els quatre passos W8–W11, desar/recuperar esborrany, resum/enviament i bloqueig d'edició del pacient després d'enviar.
- [x] Crear àrea mèdica inicial W14/detall: només pacients assignats, registres pendents, correccions, medicació i llindars.
- [x] Implementar visita simulada explícita, petició de proves amb text, resultats i retorn a revisió; centralitzar transicions i reintents.
- [x] Implementar validació atòmica amb els prerequisits de SPEC; activar les prescripcions preparades i mantenir monitoratge desactivat. Permetre actualitzacions mèdiques posteriors autoritzades.
- [x] Ampliar el seed incremental i executar tests i comprovacions comunes: 100 tests i checks superats; resultats i limitacions a §10.2. Seguiment de preses i monitoratge identificats com a pendents.

**Components:** models mèdics i mínim dels de medicació/Threshold/VitalSign; MedicalRecordService, mètodes necessaris de MedicationService i `MonitoringService.configure_threshold`; formularis, Blueprints medical_records/medical, templates del registre/detall, migracions i tests associats.

**Tests i sortida:** esborrany entre sessions; errors d'enviament; revisió i correccions; proves sense motiu/resultats; visita incompleta; medicació sense revisar; llindars absents/invàlids; transicions prohibides; submit/validate repetits sense duplicats; pacient/metge aliè denegats. Comprovar tant tractament preparat com absència explícita de medicació i rollback si falla l'aprovació.

**Finalització i resultat executable:** el pacient envia i el metge assignat valida només amb dades, visita, medicació i llindars vàlids persistits. Salut pot mostrar aquest flux i l'estat pendent del monitoratge. **Revisió humana:** recorregut complet de quatre passos i alternativa de proves; intentar validar amb un prerequisit absent. **Retallada possible:** formularis i detall en una mateixa pantalla i resultats només textuals; no retallar les precondicions ni substituir-les per simulacions provisionals.

## 5. Fase 3 — Medication

**Objectiu:** completar tractament i preses d'avui. **Dependència:** models, activació de revisions i revisió de medicació de fase 2.

**Cobertura:** RF-M3-01, RF-M3-02, RF-M3-03, RF-M3-04 i CA-M3-01–04 complets; amplia el detall de RF-M5-02. RF-M3-05 / CA-M3-05 continua S i no s'implementa aquí.

**Tasques:**

- [x] Reutilitzar propostes/revisions/horaris existents; completar modificació i retirada de tractament actiu amb la vigència aprovada a ARCHITECTURE §5.3.
- [x] Incorporar MedicationIntake i migració amb unicitat de prescripció lògica/data/hora i FK corresponents.
- [x] Implementar consulta de tractament vigent, ocurrències d'avui i pròximes 24 hores, sense escriure en GET ni generar tasques en segon pla.
- [x] Implementar marcar/desmarcar amb estat desitjat, autorització, data d'avui i presa vençuda; reintents sense duplicats.
- [x] Preservar revisions passades i reconstruir preses vençudes no registrades, incloses les de tractaments retirats.
- [x] Implementar W7 i integrar gestió mèdica al detall; activar Medicació a l'inici. Salut manté el registre inicial i identifica el seguiment de mesures com a «Pròximament».
- [x] Tancar evidències de tests/checks i demo a §10.3. Sense pantalla d'historial de dies anteriors.

**Components:** `models/medication.py`, MedicationService, consultes, formularis i Blueprints medication/medical, W7, seed, migracions i tests M3.

**Tests i sortida:** dosis/hores invàlides o repetides; diversos horaris; preses futures/alienes; marcar/desmarcar/repetir; unicitat i FK; canvi de dia i pròximes preses; canvi a mig dia i exactament a l'hora prevista; retirada i preservació de vençudes mai registrades. Regressió de validació de fase 2. Usar FixedClock, sense esperes reals; la bateria DST exhaustiva queda per fase 5.

**Finalització i resultat executable:** pacient consulta i registra preses i metge modifica/retira tractament sense alterar el passat. Els tests comproven l'historial encara que no hi hagi pantalla S. **Revisió humana:** consultar W7, marcar/desmarcar una presa vençuda i comprovar un canvi de pauta mèdic. **Retallada possible:** presentació en llistes i pocs filtres; mantenir revisions, horaris múltiples, preservació i permisos.

## 6. Fase 4 — Monitoring & alerts

**Objectiu:** tancar tot el recorregut cardíac i el nucli imprescindible. **Dependència:** registre VALIDATED amb llindar cardíac real de fase 2; medicació funcional de fase 3.

**Cobertura:** RF-M2-01, RF-M2-02, RF-M2-03 i CA-M2-01–03; RF-M4-01, RF-M4-02, RF-M4-03 i CA-M4-01–03; RF-M5-01, RF-M5-02 i CA-M5-01–02; finalitza RF-M0-04 / CA-M0-04. RF-M0-02 s'exerceix sobre tots els recursos nous.

**Tasques:**

- [x] Incorporar IoTDevice, ConsentEvent, Measurement, Alert i Notification amb migracions incrementals i restriccions aprovades; reutilitzar Threshold/VitalSign cardíac.
- [x] Implementar consentiment explícit, activació/desactivació i connexió/desconnexió amb les guardes centralitzades de SPEC; mai reactivar automàticament.
- [x] Implementar WearableSimulator/ManualWearableSimulator, UUID estable i generació manual normal/anòmala amb valors i unitats vàlids.
- [x] Implementar recepció i historial cardíac, comparació inclusiva de llindars, Simple Factory d'alerta MEDICAL, Protocol Strategy i estratègia interna de notificació simulada.
- [x] Desar mesura, alertes i notificacions en una transacció; reintents coincidents sense duplicats i contingut conflictiu rebutjat.
- [x] Implementar W6, avisos W12, revisió idempotent i integració completa de mesures, alertes i comptadors a W14/detall.
- [x] Activar Salut a l'inici; conservar les altres quatre entrades «Pròximament». No afegir altres constants, comunicacions externes S o claus temporals.
- [x] Ampliar seed i demo, executar tests i comprovacions comunes i recórrer el flux complet M0–M5.

**Components:** models de monitoratge/alertes, Monitoring/Measurement/AlertService i consultes; `interfaces/wearable.py`, `interfaces/notification.py`, factory, simulador i Strategy interna; Blueprints health/alerts/medical, W6/W12, migracions i tests M2/M4/M5.

**Tests i sortida:** cada prerequisit absent; retirada de consentiment i desconnexió; reactivació explícita; dispositiu aliè, unitat/valor/instant invàlids; valors als extrems i fora; UUID repetit/conflictiu; una alerta/notificació per episodi/tipus; revisió repetida; errors injectats abans del commit sense files parcials; accés creuat denegat. Les garanties bàsiques d'atomicitat/idempotència es proven ara; l'estrès concurrent queda per fase 5.

**Finalització i resultat executable:** registre → aprovació → consentiment/activació → mesura → alerta/avís → revisió funciona realment amb persistència. Retirar consentiment bloqueja una nova mesura i les alertes associades, conservant el passat. **Revisió humana:** executar aquest recorregut i comprovar que el metge no pot consentir pel pacient. **Retallada possible:** historial tabular i una sola estratègia interna; no eliminar reintents, rollback, permisos o guardes. No presentar variants Strategy S com a completades.

## 7. Fase 5 — Quality & delivery

**Objectiu:** convertir el nucli funcional en una V1 verificable i entregable. **Dependència:** fases 1–4 completes i sense funcions I pendents.

**Cobertura:** revalidació dels **21 RF/CA I**, segons la traçabilitat d'ARCHITECTURE §10 i les fases anteriors; no incorpora requisits funcionals nous.

**Tasques:**

- [ ] Executar tota la suite, revisar cobertura i corregir mancances significatives; executar Ruff i pip check al venv.
- [ ] Auditar lectures/escriptures, assignacions, identificadors manipulats, CSRF i restriccions FK/UNIQUE/CHECK; confirmar persistència després de reiniciar l'aplicació.
- [ ] Provar concurrència amb connexions separades en els casos sensibles: retirada/recepció, UUID repetit i conflictes; verificar rollback/503 o resultat consistent, sense estats parcials.
- [ ] Completar proves UTC/Madrid, microsegons, canvi de dia i DST amb Clock segons la política aprovada, sense planificador general.
- [ ] Aplicar totes les migracions en una base buida, revisar foreign_key_check i verificar instal·lació/seed/arrencada en un entorn temporal net amb els requisits fixats.
- [ ] Revisar pacient i metge en tauleta/mòbil: navegació, contrast, focus/teclat, labels, errors, botons, estats buits i recursos locals; corregir els problemes detectats.
- [ ] Actualitzar README amb ordres exactes verificades, configuració sense secrets reals, comptes ficticis, migracions, tests i recorregut de demostració.
- [ ] Documentar els contractes i patrons realment implementats, actualitzar traçabilitat RF/CA → fitxer/component → test i resultats; distingir disseny previst i evidència real.
- [ ] Preparar dades i guió de demo; documentar funcionalitats S absents, limitacions, checks no executats i incidències pendents; comprovar la Definition of Done.

**Components:** tests transversals/integració, migracions, dependències, README, seed, traçabilitat i correccions dels components afectats. Les actualitzacions de documentació han de descriure la implementació real, sense canviar regles de negoci per justificar errors.

**Finalització i resultat executable:** instal·lació reproduïble des d'un entorn net, suite/checks superats i checklist final satisfeta amb evidències. Una comprovació crítica no executada o un I fallit impedeix declarar la V1 preparada. **Revisió humana:** reproduir arrencada i demo i revisar limitacions abans d'entregar. Preparar l'entrega no autoritza push, publicació o submissió externa. **Retallada possible:** ajornar tota la fase 6 i l'embelliment addicional; no retallar controls d'accés, integritat, historial, comprovacions crítiques ni instruccions d'arrencada.

## 8. Fase 6 — Optional improvements

**Objectiu:** incorporar només les ampliacions escollides explícitament per l'usuari després de la V1 verificada. **Dependències:** fase 5 completada; autorització concreta de què desenvolupar. L'ordre és orientatiu, no obliga a completar tota la llista.

| Ordre | Ampliació | RF / CA o tipus | Components i verificació |
| --- | --- | --- | --- |
| 1 | Temperatura, oxigen, passos i son | RF-M2-04 / CA-M2-04, S | VitalSign/dades, simulador genèric i W6; dominis, unitats, llindars i permisos per constant. |
| 2 | Cuidador i urgències simulats | RF-M4-04 / CA-M4-04, S | Factory, Strategy externa simulada i Notification; urgències HIGH, destinataris ficticis, tres tipus sense duplicats ni xarxa externa. |
| 3 | Historial de medicació de dies anteriors | RF-M3-05 / CA-M3-05, S | Consultes/UI sobre revisions existents; dades històriques correctes i només lectura. |
| 4 | Clau mèdica temporal de 24 h | RF-M4-05 / CA-M4-05, S | Camps/migració i Factory/validació de clau; fronteres temporals amb Clock, clau incorrecta i cap portal extern. No depèn d'implementar alertes externes. |
| 5 | GitHub Actions | Millora tècnica opcional | Workflow amb instal·lació/test/Ruff i versions comprovades; sense secrets ni push no autoritzat. |
| 6 | Docker, si ajuda a la demo | Millora tècnica opcional | Fitxers de contenidor i arrencada reproduïble; no necessari per instal·lar o entregar V1. |
| 7 | Millores visuals complementàries | Millora opcional dins l'abast | Templates/static i revisió responsive/teclat; mantenir navegació P10 i accés funcional. |

**Tasques per a cada ampliació seleccionada:**

- [ ] Confirmar abast autoritzat i dependències; implementar només els components i migracions necessaris.
- [ ] Executar els CA corresponents i regressió del nucli; comprovar arrencada i actualitzar evidències/limitacions.
- [ ] Presentar el resultat a revisió humana i aturar-se abans d'una altra ampliació no autoritzada.

**Finalització i resultat executable:** funcionalitat seleccionada verificada sense regressions; no s'etiqueta com a completada cap variant només dissenyada. **Retallada possible:** ometre íntegrament aquesta fase; la V1 continua entregable. No inclou Activitats, Contactes, Missatges, seguiment familiar o altres funcions excloses.

## 9. Definition of Done de la V1

- [ ] Python 3.13, requisits fixats, configuració i instal·lació/arrencada reproduïbles; dades exclusivament fictícies.
- [ ] Aplicació executable amb persistència SQLite real, migracions provades des de zero i seed idempotent que no sobreescriu dades.
- [ ] Interfície catalana coherent amb P10, recursos locals, navegació usable en tauleta/mòbil i funcions pendents ben identificades.
- [ ] Autenticació/logout, perfil i permisos comprovats per rol i pacient assignat; metge amb telèfon obligatori i pacient amb telèfon opcional.
- [ ] Registre de quatre passos, esborrany, enviament, proves, visita simulada i aprovació definitiva amb medicació/llindars reals.
- [ ] Tractament amb revisions/horaris, preses d'avui, marcar/desmarcar, pròximes preses i preservació de vençudes no registrades.
- [ ] Consentiment, activació explícita, connexió i flux cardíac complet; retirada/desconnexió bloquegen noves mesures/alertes sense eliminar el passat.
- [ ] Alertes mèdiques i notificacions simulades, avisos i revisió amb atomicitat, reintents i restriccions verificats.
- [ ] Tots els 21 RF/CA I tenen evidència significativa en tests superats; cobertura revisada, Ruff i pip check correctes, sense exigir un percentatge arbitrari.
- [ ] Revisió final de permisos, base buida, entorn net, dates/concurrència i pantalles completada; errors crítics corregits.
- [ ] Contractes i patrons realment implementats documentats i traçabilitat a codi/tests actualitzada; variants S absents declarades.
- [ ] README i guió de demo verificats, limitacions i comprovacions no executades documentades; sense secrets/bases locals al repositori.
- [ ] Revisió humana final completada. Els secundaris no són condició d'entrega; cap requisit I incomplet es presenta com a funcional.

## 10. Prompts independents i registre d'evidències

Per iniciar una fase, es pot copiar la fila corresponent. El protocol de §2 forma part de cada prompt; si una dependència no està verificada, cal informar-ne i resoldre-la dins l'abast abans de marcar la fase completa.

| Fase | Prompt d'inici |
| --- | --- |
| 1 | «Executa exclusivament la fase 1 Foundation de ROADMAP.md, seguint AGENTS.md, SPEC.md i ARCHITECTURE.md. Autoritzo crear el venv i instal·lar-hi les dependències necessàries. Verifica, documenta evidències i atura't per revisió; no facis commits/push.» |
| 2 | «Executa exclusivament la fase 2 Medical workflow de ROADMAP.md amb les seves dependències reals de medicació i llindars. Consulta els quatre documents, verifica la fase anterior, executa els checks i atura't per revisió; no facis commits/push.» |
| 3 | «Executa exclusivament la fase 3 Medication de ROADMAP.md reutilitzant les revisions existents. Consulta els quatre documents, verifica prerequisits, preserva l'historial, executa els checks i atura't per revisió; no facis commits/push.» |
| 4 | «Executa exclusivament la fase 4 Monitoring & alerts de ROADMAP.md, limitada al nucli cardíac I. Consulta els quatre documents, verifica prerequisits, executa els checks i atura't per revisió; no facis commits/push.» |
| 5 | «Executa exclusivament la fase 5 Quality & delivery de ROADMAP.md. Consulta els quatre documents, verifica tots els I, prepara l'entrega amb evidències i atura't per revisió; no facis commits/push ni submissió externa.» |
| 6 | «Amb la fase 5 verificada, autoritzo exclusivament aquestes ampliacions de fase 6: [llista explícita]. Consulta els quatre documents, implementa i verifica les seleccionades i atura't per revisió; no facis commits/push.» |

Els prompts són plantilles, **no autorització actual per executar-los**. Després de cada fase, substituir «Pendent» a la taula d'estat només segons el resultat real i afegir un registre breu amb data, abast, ordres/resultats, RF/CA i tests, recorregut executable, limitacions i resultat de la revisió humana. No omplir aquest registre amb resultats previstos.

`Projecte_EP_2627.pdf` encara no és al repositori; es conserva aquesta limitació als documents. Quan estigui disponible, contrastar P11 abans de tancar l'entrega i informar de qualsevol diferència d'abast o criteris, sense redissenyar silenciosament el prototip. La discrepància entre còpies del compromís sobre els rols de l'equip continua pendent i no bloqueja Foundation.

### 10.1 Evidències de Foundation — 04/12/2026

**Abast executat:** exclusivament fase 1, autoritzada explícitament per l'equip. Inspecció inicial: no hi havia aplicació, dependències ni migracions; AGENTS/SPEC/ARCHITECTURE/ROADMAP ja eren fitxers locals sense commit i s'han preservat. S'han consultat els originals pertinents i revisat visualment W1/W16 i P8. Cap original ni `releases/` modificat.

**Entorn:** Python **3.13.14**, executable verificat i `.venv` creat amb el Python 3.13 de Microsoft Store. Aquest executable exigeix execució fora del sandbox de Codex en aquest ordinador; les instal·lacions i totes les execucions Python posteriors s'han fet amb `.venv\Scripts\python.exe`, sense instal·lacions globals. Dependències directes i transitives fixades a `requirements.txt` i `requirements-dev.txt` i instal·lació d'aquests fitxers comprovada. Bootstrap **5.3.8** i Lucide **0.468.0**, recursos i llicències locals.

**Implementació:** Application Factory i registre concret de serveis/sessions/Clock; User/Patient i `UTCInstant` amb microsegons enters; SQLite amb `autocommit=False`, timeout i FK en cada connexió; migració `ca307be97c99`; AuthService, ProfileService i AccessPolicy amb DTOs sense càrregues ORM pendents. Login/logout POST amb hash i CSRF; perfil propi, validacions i cancel·lació GET, PRG 303 i errors en català. Correu/rol/assignació fora del contracte editable; els camps manipulats s'han denegat. No s'ha creat cap model o ruta clínica de fases futures.

| RF / CA | Estat real | Codi i evidència |
| --- | --- | --- |
| RF-M0-01 / CA-M0-01 | Superat | `services/auth.py`, `controllers/auth.py`; `tests/integration/test_auth.py`: dos rols, credencials, hash, CSRF, logout i redireccions locals. |
| RF-M0-03 / CA-M0-03 | Superat | `services/profile.py`, `forms/profile.py`, `controllers/core.py`; `tests/integration/test_profile.py`: edició persistent amb nova app/sessió, cancel·lació, errors, dates i telèfon segons rol; CHECK mèdic provat a `test_persistence.py`. |
| RF-M0-02 / CA-M0-02 | Parcial, segons fase | `services/access.py`; `tests/unit/test_access.py` i `test_profile.py`: propietat, dos metges/pacients, assignació, perfil aliè/inexistent, camps manipulats i XSS. No s'ha provat cap recurs mèdic encara inexistent. |
| RF-M0-04 / CA-M0-04 | Parcial, segons fase | `templates/core/`, `templates/components/`, `static/`; `test_navigation.py`: sis entrades, quatre «Pròximament», dos mòduls V1 pendents, navegació comuna i recursos locals. Revisió visual final pendent. |

**Execucions i resultats:** totes les ordres Python següents amb el prefix `.\.venv\Scripts\python.exe` des de l'arrel.

- `-m pytest --cov=src/app --cov-report=term-missing`: **40 passed**, **97%** (423 instruccions, 13 no cobertes), última execució 34,87 s. Serveis de perfil/accés/autenticació coberts al 100%; resten principalment branques defensives d'errors. No s'ha imposat un llindar artificial.
- `-m ruff check .`: **All checks passed**. `-m ruff format --check .`: **42 files already formatted** a la comprovació final.
- `-m pip check`: **No broken requirements found**.
- `-m flask --app src.app:create_app db upgrade`: migració aplicada a la demo. El test `test_initial_migration_empty_database` l'aplica en una base temporal buida, reexecuta upgrade i comprova taules, CHECK, FK i `PRAGMA foreign_key_check` buit. `db check`: **No new upgrade operations detected**.
- `-m scripts.seed_demo`: quatre comptes creats; reexecució i preservació de dades/hashes i col·lisions incompatibles provades a `test_persistence.py`. Ambdós pacients sense consentiment i sense monitoratge actiu.
- `-m flask --app src.app:create_app run --host 127.0.0.1 --port 5000`: arrencada correcta amb debug desactivat. Comprovació HTTP real dels quatre comptes: login → inici correcte → perfil → estat d'avisos → recursos locals 200 → logout → perfil redirigit a login. La persistència després d'una nova instància es verifica contra SQLite al test de perfil.
- `git check-ignore`: `.venv`, `instance/seniorlife.sqlite`, `tmp` i cobertura exclosos. `git diff --check`: sense errors. Cap commit ni push.

**Pantalles:** layout tablet-first amb paleta d'AGENTS, textos grans, focus visible, salt al contingut, icones amb text i botons de 52 px o més. Manté la disposició de les sis entrades W1 i la navegació comuna, sense comptadors o dades mèdiques inventades. W16 s'adapta al perfil bàsic aprovat, sense preferències, privacitat/monitoratge ni registre mèdic funcional de fases futures. L'estructura, el renderitzat Jinja i els recursos s'han verificat per HTTP; això no equival a una revisió visual responsive.

**Limitació de verificació visual:** el connector de navegador no estava disponible. L'intent posterior amb Brave mitjançant Computer Use ha estat aturat per l'eina perquè no podia identificar l'URL actual amb prou confiança per aplicar la seva política. No s'ha continuat l'automatització ni s'ha donat per revisada cap pantalla renderitzada en navegador. Queden pendents la prova personal en tauleta/mòbil, el focus amb teclat i la revisió humana. El recorregut i les ordres exactes són al README.

**Resultat original de Foundation:** implementació i comprovacions automàtiques/HTTP superades. **Actualització comunicada per l'equip:** l'auditoria tècnica independent i la revisió visual humana han estat satisfactòries i Foundation queda aprovada. No s'atribueixen a aquesta revisió proves específiques d'accessibilitat, teclat, contrast o dispositius que no s'han documentat. Els dos punts menors d'auditoria es tracten a §10.2. Continuen pendents l'enunciat P11 i la discrepància documental del commitment.

### 10.2 Evidències de Medical workflow — 04/12/2026

**Autorització i abast:** exclusivament fase 2 i les dues correccions menors d'auditoria de Foundation. `.venv` existent amb Python 3.13.14; sense dependències noves, commits, push, canvis als originals ni inici de fase 3. S'han consultat AGENTS/SPEC/ARCHITECTURE/ROADMAP, els UML P8/P9 i visualment els wireframes W8–W11 i W14 (pàgines 6, 7 i 9 del PDF).

**Foundation:** `user_loader` prepara una identitat anònima abans de consultar; les plantilles d'error no inicien una nova càrrega d'identitat i les capçaleres HTTP no consulten `current_user`. Una consulta bloquejada retorna 503; un 404 anterior a l'autenticació continua essent 404 sense llegir la DB. `test_locked_user_loader_returns_503_without_retry` comprova una única crida; `test_real_sqlite_exclusive_lock_returns_503` manté un bloqueig exclusiu real, comprova errors i recuperació. `test_seed_rolls_back_new_insertions_before_later_collision` força una inserció i flush nous abans d'una col·lisió de rol posterior i comprova que no resta cap compte nou.

**Persistència:** migració incremental `d77ba74eb6a0` sobre `ca307be97c99`. Afegeix MedicalRecord, MedicalVisit, Prescription, PrescriptionRevision, MedicationSchedule, VitalSign i Threshold amb FK, CHECK, UNIQUE i índexs parcials. Crea un DRAFT per a cada pacient de Foundation i la constant CARDIAC/bpm. No crea preses, dispositius, mesures, alertes ni notificacions. Dates en microsegons UTC i presentació Europe/Madrid; cita inexistent pel canvi d'hora rebutjada i ambigua amb fold=0/offset visible.

**Serveis i UI:** quatre passos amb progrés, desar parcialment/continuar, recuperació amb nova app/sessió, resum i enviament explícit. El pacient consulta però no edita després d'enviar. Dashboard amb pacients assignats, estats i comptador de registres pendents; detall amb revisió/correccions, visites simulades, proves/resultats/retorn, propostes i llindars. Reconfirmació de medicació després de canviar declaració o propostes. Sense prescripcions cal confirmar explícitament que no cal tractament. Validació atòmica només amb dades completes/revisades, medicació confirmada, última visita completada i configuració cardíaca vàlida; activa propostes i vigència, mai monitoratge. Les correccions aprovades conserven estat, aprovador/instant, visites i revisions actives.

| RF / CA | Estat en aquesta fase | Evidència real |
| --- | --- | --- |
| RF-M1-01 / CA-M1-01 | Complet | `test_four_steps_partial_save_new_session_and_submission`: esborrany parcial, nova instància, validació dels passos, resum i cap aprovació prematura. |
| RF-M1-02 / CA-M1-02 | Complet | Mateix test i `test_incomplete_or_conflicting_submission_changes_nothing`: declaracions/visita/confirmació, un sol enviament/visita i bloqueig del pacient. |
| RF-M1-03 / CA-M1-03 | Complet | `test_tests_flow_new_request_clears_old_results_and_preserves_visits` i `test_http_tests_results_proposal_corrections_and_localized_errors`: motiu/resultats obligatoris, petició nova sense reaprofitar resultats antics, visita addicional i retorn idempotent. |
| RF-M1-04 / CA-M1-04 | Complet | `test_each_validation_prerequisite_is_required`, `test_validation_atomic_activation_retry_and_patient_readonly`, `test_approval_rollback_after_flush`: prerequisits individuals, activació amb i sense tractament, reintents i rollback després d'escriure SQL. |
| RF-M1-05 / CA-M1-05 | Cobert en l'abast de fase 2 | `test_medical_updates_after_approval_keep_state_and_effective_revisions`: correccions aprovades, estat, visites i revisions preservats; pacient denegat. Preservació d'historials de preses/mesures/alertes es revalidarà quan existeixin a fases 3/4. |
| RF-M4-01 / CA-M4-01 | Nucli cardíac mèdic complet | `test_medical_rules`, `test_clinical_database_constraints`, `test_doctor_dashboard_http_actions_errors_and_cross_access`: interval finit/positiu, mínim < màxim, risc i unitat derivada de CARDIAC/bpm, destinatari MEDICAL implícit. Variants externes S sense operacions disponibles. |
| RF-M0-02 / CA-M0-02 | Ampliat als recursos de fase 2 | `test_all_doctor_commands_check_assignment`, `test_own_record_permissions_and_invalid_transitions` i tests HTTP: lectures/escriptures, ids aliens/inexistents, rols i CSRF. Recursos futurs encara pendents. |
| RF-M3-01/02 i RF-M5-01/02 | Parcials segons ROADMAP | Propostes/dosis/horaris, vigència inicial, consulta aprovada, dashboard/detall operatius; preses, canvis de tractament actiu, monitoratge i alertes pendents. RF-M0-04 continua parcial fins a aquests fluxos. |

**Migracions i demo verificades:** tests independents amb `upgrade()` des de zero i des de Foundation amb perfils editats, hashes i assignació: dades conservades, DRAFT afegit, upgrade repetit sense duplicats, `foreign_key_check` buit i `check()` sense divergències. Aplicat també a `instance/seniorlife.sqlite`: **0 comptes nous**, els quatre comptes/perfils/hashes/assignacions anteriors comparats i conservats; **dos DRAFT**, sense visites ni aprovacions fabricades. En una base nova el seed prepara A DRAFT i B VALIDATED amb tractament fictici; un registre ja existent mai se substitueix ni s'avança. Els dos pacients continuen sense consentiment i amb monitoratge desactivat.

**Comprovacions finals reals**, totes amb `.\.venv\Scripts\python.exe` des de l'arrel:

- `-m pytest --cov=src/app --cov-report=term-missing -q --tb=short`: **100 passed**, **97%** (1123 instruccions, 30 no cobertes), **76,52 s**. Inclou tota la suite anterior i els tests mèdics; `test_clinical_unique_indexes_and_incomplete_prescription_block_approval` comprova unicitat de registre/horaris/propostes/llindars/visita pendent i rebutja prescripció sense horaris malgrat el flag de revisió.
- `-m ruff check .`: **All checks passed**. `-m ruff format --check .`: **58 files already formatted**. També s'ha executat el formatador sobre els fitxers nous.
- `-m pip check`: **No broken requirements found**. Cap dependència afegida i cap nou entorn virtual.
- Migració i `db check` executats realment sobre la demo i dins dels tests de base buida/Foundation: **No new upgrade operations detected**, FK coherents i dades prèvies preservades.
- HTTP real al servidor **5001** amb els quatre comptes: login → inici actualitzat → perfil → Salut/passos o dashboard mèdic amb només el pacient assignat → logout. No s'han modificat els esborranys locals per a aquesta comprovació.
- `git diff --check`: sense errors d'espais. `.venv`, `instance/seniorlife.sqlite`, `tmp` i cobertura comprovats com a exclosos de Git. Cap commit/push.

**Avís no fatal pendent:** la suite emet un `ResourceWarning: unclosed database` d'una connexió sqlite3, amb localització variable durant la recollida de memòria. Una passada addicional amb tracemalloc també el reprodueix; la causa concreta no s'ha resolt. No s'ha suprimit l'avís ni s'ha canviat el resultat dels tests: totes les proves passen. Queda registrat per revisar a Quality & delivery, sense atribuir-li una causa no demostrada ni afirmar absència de fuites.

**Revisió visual de l'agent:** Brave mitjançant Computer Use permet ara llegir l'URL local. Observats al navegador Inici/Salut i els quatre passos, W14 i detall amb revisió, propostes/horaris i llindars, amb finestra ampla i restaurada i zoom preexistent del 67%. Es reutilitzen paleta, sistema tipogràfic i components de Foundation. S'ha corregit una regla que ocultava l'estat del registre en amplades reduïdes i s'ha permès embolcallar l'enllaç llarg del perfil. Les dades d'estats avançats s'han preparat en una base temporal independent i el seu servidor 5002 s'ha aturat després de la comprovació. **L'usuari ha aturat Computer Use amb Escape**: no s'ha reprès l'automatització. La comprovació exhaustiva en tauleta/mòbil, focus/teclat i la revisió humana de fase 2 queden pendents; no es declara auditoria WCAG ni aprovació humana.

**Arrencada de revisió:** servidor de fase 2 a `http://127.0.0.1:5001`, debug desactivat. El servidor antic de Foundation ocupa 5000; es conserva i no s'ha aturat. Ordres i recorregut reproduïbles al README. La revisió humana de fase 2 continua pendent.

**Resultat i límit:** fase 2 implementada i verificació automàtica superada; preparada per a revisió humana amb les limitacions anteriors explícites. RF-M1-05 es revalidarà sobre els historials futurs i els RF parcials M0/M3/M5 continuen limitats a aquesta fase. No hi ha preses, ingesta de mesures, wearable ni alertes; no s'ha iniciat fase 3. Es mantenen les limitacions acadèmiques de P11 i commitment documentades a §10.1.

### 10.3 Evidències de Medication i reorientació de producte — 05/12/2026

**Aprovació i abast:** l'equip comunica que ha provat manualment la fase 2, que funciona correctament i que la qualitat visual general és satisfactòria. Queda registrada aquesta aprovació funcional humana; els «pendents» de §10.2 descriuen el tancament original del dia anterior. L'equip autoritza fase 3 i una reorientació de la presentació: SeniorLife acompanya el dia a dia de persones grans; el pacient necessita simplicitat i el metge una àrea professional diferenciada. No s'atribueix a l'aprovació cap auditoria d'accessibilitat ni cap prova de dispositius no comunicada.

**Implementació:** es reutilitzen Prescription, PrescriptionRevision, MedicationSchedule i els serveis de fase 2. La migració incremental `83f2d10a7c61` només afegeix MedicationIntake amb unicitat de prescripció/data/minut, FK compostes a revisió/horari i CHECK de resultat/instant. Modificar tanca una revisió i n'obre una altra; retirar conserva revisions i preses vençudes. Repetir el mateix contingut normalitzat no crea revisió i repetir retirada conserva l'instant. La vigència `(valid_from,valid_until]` preserva la presa exactament a l'hora del canvi, també si mai s'havia registrat. No s'afegeixen preses retroactives, processos periòdics ni escriptures en GET.

**Interfície:** es mantenen paleta, tipografia, components i sis entrades del pacient. «El teu dia» mostra progrés, preses vençudes pendents i la pròxima presa real. W7 presenta llista amb hora/nom/dosi, «Ja l'he pres», confirmació, «Desfer marca», preses futures sense botó, progrés diari i pròximes 24 hores amb canvi de dia. Tractament complet desplegable. Salut conserva el tractament com a consulta secundària i el registre validat com a desplegable accessible des del perfil; ja no mostra llindars ni risc clínic. Es conserven els quatre passos i les validacions, amb textos més curts. L'inici mèdic presenta pacients assignats, pendents, accés als tractaments i avisos «Pròximament»; el detall permet modificar/retirar i consultar revisions.

| RF / CA | Estat i evidència real |
| --- | --- |
| RF-M3-01/02 · CA-M3-01/02 | Complets: tests de propostes previs preservats; `test_proposals_never_produce_intakes`, `test_invalid_active_updates_preserve_the_entire_plan` i `test_medication_http_cross_access_and_doctor_edit_retry`: activació, edició, retirada, dosis finites/positives, hores diferents i errors sense canvis. |
| RF-M3-03 · CA-M3-03 | Complet: `test_mark_unmark_idempotent_and_persistent_in_new_app`, `test_intake_permissions_dates_and_tampering`, `test_patient_http_checklist_csrf_home_reminders_and_secondary_record` i `test_intake_database_constraints`: persistència entre apps, estat desitjat, instant preservat, unicitat, permisos i CSRF. |
| RF-M3-04 · CA-M3-04 | Complet: `test_midday_change_withdrawal_preserves_untouched_and_taken_history` en ambdues variants, `test_creation_and_update_exactly_at_dose_no_retroactive_or_duplicate`, `test_daily_next_day_and_reads_never_write` i `test_upcoming_24h_endpoint_is_inclusive_and_now_is_excluded`: vençudes marcades/no marcades, retirades, revisions al mateix instant, cap retroactivitat, ordre i límit inclusiu a 24 h. |
| RF-M1-05 · CA-M1-05 | Revalidat sobre preses/revisions a `test_medical_corrections_after_approval_leave_intakes_and_revisions`; es mantenen els tests anteriors. Mesures/alertes continuen pendents de fase 4. |
| RF-M0-02/04 i RF-M5-02 | Permisos/navegació ampliats als recursos M3, tant servei com HTTP, inclosa ruta de pacient manipulada i retirada repetida; `test_active_management_assignment_and_rollback` comprova rollback després de flush. RF de Salut completa i M5 encara parcials fins al monitoratge/alertes. |

**Comprovacions executades** amb `.\.venv\Scripts\python.exe`, Python **3.13.14**, sense dependències noves:

- Suite prèvia abans d'ampliar: **100 passed**. Suite final `-m pytest --cov=src/app --cov-report=term-missing -q --tb=short`: **124 passed**, **98%** (1285 instruccions, 32 no cobertes), **215,28 s**. Inclou totes les fases anteriors i 24 casos nous. Un primer recorregut complet va detectar la consulta de tractament absent a Salut; s'ha restaurat com a desplegable i el test original es manté.
- `-m ruff check .`: **All checks passed**. `-m ruff format --check .`: **63 files already formatted**; formatador executat. `-m pip check`: **No broken requirements found**.
- Migracions provades des de zero, Foundation i fase 2; `test_phase3_upgrade_preserves_entire_phase2_database` compara totes les files prèvies, reexecuta upgrade, comprova FK i `db check` sense divergències. Aplicat també a la base local: **4 comptes, 2 pacients, 2 DRAFT i totes les altres files prèvies preservades**, cap compte nou ni presa fabricada. `foreign_key_check` buit i **No new upgrade operations detected**.
- Horaris Europe/Madrid i dues proves DST de medicació: s'omet l'hora inexistent de primavera; la de tardor usa una sola primera ocurrència. La bateria exhaustiva DST/concurrència de Quality & delivery continua fora d'aquesta iteració. Les restriccions de duplicats i rollback s'han provat amb SQLite real; es manté la resposta 503 amb rollback per bloqueig de la DB.
- HTTP real als ports **5001 i 5003**, amb els quatre comptes a cadascun: login → inici per rol → perfil → Salut/Medicació o àrea mèdica → Avisos → recursos locals 200 → logout. S'ha identificat i aturat exclusivament l'antic `tmp.run_review` de fase 2 que encara responia a 5001; el servidor nou ja respon amb «El teu dia». El servidor preexistent de 5002 no s'ha modificat.

**Avís preexistent:** es continua reproduint un `ResourceWarning: unclosed database` de sqlite3, amb localització variable, també en aquesta suite. No s'ha suprimit ni s'afirma resolt; queda pendent de Quality & delivery.

**Revisió visual real i límit:** Brave, zoom **100%**, inici del pacient, recordatoris reals, pantalla de medicació i registre d'una presa fictícia amb progrés **0/2 → 1/2** i aparició de «Desfer marca». Observació ampla i parcial en finestra estreta. El navegador no disposava de connector; s'ha usat Computer Use. **L'usuari ha aturat Computer Use amb Escape** i no s'ha reprès. No s'ha completat la comprovació visual de desmarcar, del detall mèdic, de totes les amplades ni del teclat; aquests fluxos sí tenen tests HTTP. No es declara auditoria WCAG ni aprovació humana de fase 3.

**Disponible per a revisió:** `http://127.0.0.1:5001` usa la base local preservada. `python -m scripts.run_medication_demo` prepara i serveix `http://127.0.0.1:5003`, amb base **separada** `instance/medication-review.sqlite`, cookie pròpia i dades fictícies inicials d'ahir; el funcionament usa el rellotge real. No substitueix ni avança els registres de la base principal. B té tractament aprovat 08:00/20:00; A permet repetir el registre inicial. En la revisió visual s'ha deixat registrada la presa de B de les 08:00. El seed conserva els resultats en reiniciar. Ordres i recorregut al README.

**Tancament d'abast:** fase 3 implementada i comprovacions automàtiques superades, pendent d'aprovació humana. Sense pantalla d'historial antic S, notificacions externes ni recordatoris en segon pla. Fase 4, Activitats i branca social no iniciades. AGENTS/SPEC documenten breument la diferenciació d'experiències. Cap commit/push ni canvi als originals o releases. Es mantenen les limitacions acadèmiques ja documentades.

### 10.4 Ajustos autoritzats després de Medication — 05/12/2026

**Revisió humana:** l'equip comunica una revisió visual i funcional satisfactòria de fase 3 i confirma que l'experiència simplificada del pacient encaixa amb SeniorLife. Els pendents de §10.3 són l'estat històric anterior a aquesta aprovació. S'autoritzen exclusivament targetes actives clicables i sol·licitud/programació senzilla de visites; fase 4 no iniciada.

**Resultat:** Salut i Medicació són enllaços sobre tota la targeta, amb nom accessible, fletxa, hover/focus, sense controls niats ni «Disponible/Obrir…». Les quatre pendents conserven «Pròximament». Salut incorpora «Parlar amb el meu metge», quatre motius de selecció única, dues modalitats, nota opcional i confirmació amb avís de servei no urgent. El metge assignat consulta les pendents i programa una data/hora futura amb resposta opcional; el pacient veu la confirmació a Salut.

**Persistència:** MedicalVisit ampliat amb migració `91c4e6b28a30`, sense nova taula d'agenda. Les visites sol·licitades no participen en la validació inicial. Comparades totes les columnes i files prèvies de les dues bases locals abans/després d'upgrade i seed: comptes, perfils, assignacions, registres, visita inicial, tractament i presa existents preservats; cap compte nou. `foreign_key_check` buit i `db check` sense divergències. Tests històrics de migració usen SQL independent de les columnes ORM noves i continuen comparant totes les dades originals.

**Verificació del flux:** `tests/integration/test_visit_requests.py` cobreix motius/modalitats, permisos i URL/ids manipulats, CSRF, XSS, formats/longituds, dates futures i DST, persistència entre aplicacions, reintents idèntics, rollback després de flush, coherència de DB i independència dels quatre estats del registre. La prova d'aprovació confirma que una visita sol·licitada no substitueix la inicial. L'assert del dashboard buit s'amplia amb `visit_requests=[]`, sense retirar les comprovacions anteriors. El test de targetes comprova enllaços semàntics, sis entrades i absència de controls niats.

**Comprovacions finals:** `.venv\Scripts\python.exe -m pytest --cov=src/app --cov-report=term-missing -q --tb=short`: **143 passed**, **98%** (1440 instruccions, 35 no cobertes), **240,73 s**; inclou els 124 casos anteriors i 19 de nous. Ruff: **All checks passed**; format: **70 files already formatted**; pip check: **No broken requirements found**. `git diff --check` sense errors d'espais. Es continua reproduint l'avís preexistent `ResourceWarning: unclosed database` de sqlite3; no s'ha suprimit ni s'afirma resolt.

**Demo:** únic servidor de SeniorLife al port **5000**, amb la base de revisió preservada. HTTP real comprovat: petició B → programació pel metge B → resposta visible al pacient B, aïllament dels comptes A i logout. Es deixa una visita fictícia confirmada i una petició pendent de medicació presencial per a revisió humana. El README conserva només l'arrencada breu i les credencials, amb el port actualitzat. Revisió visual dels nous ajustos a càrrec de l'equip; no s'ha reprès l'automatització del navegador.

**Límit:** sense calendari avançat, disponibilitat, reserves automàtiques, reprogramació, diagnòstics ni videotrucades reals. Sol·licitar o programar no modifica registre, consentiment, monitoratge ni medicació. Sense commits/push ni canvis als originals.

### 10.5 Monitoring & alerts — 05/12/2026

**Autorització:** revisió humana satisfactòria de la versió anterior (simplificació,
medicació, targetes i visites). Fase 4 autoritzada i implementada; l’aprovació
humana d’aquesta nova fase continua pendent.

**Resultat:** rellotge simulat, consentiment amb historial i activació explícita,
connexió/desconnexió, mesures cardíaques persistents, llindars personalitzats,
Simple Factory MEDICAL i Strategy interna. Mesura/alerta/notificació es desen
atòmicament; reintents idèntics no dupliquen i els conflictius fallen. Cap
reconnexió ni concessió de permís reactiva el seguiment. Salut mostra última
mesura simulada, historial secundari i privacitat; el detall mèdic concentra
configuració, demostració i revisió. Avisos agrega medicació, visites i salut
amb targetes enllaçables i una macro reutilitzable per a categories futures.

**Traçabilitat:** `tests/integration/test_monitoring.py` cobreix RF-M2-01–03,
RF-M4-01–03 i RF-M5-01–02: tots els prerequisits, permisos entre rols/pacients,
retirada/reconnexió, valors i dates invàlids, extrems inclusius, snapshots,
UUID coincident/conflictiu, rollback després de flush, revisió idempotent,
CSRF, XSS, lectura sense escriptura, agregació d’avisos i persistència entre
aplicacions. Inclou el recorregut d’un pacient des de DRAFT fins a alerta
revisada i presa de medicació. `tests/unit/test_simulator.py` cobreix intervals
numèrics extrems i simulació no disponible. Els tests previs es conserven;
els de migració enumeren les taules físiques històriques, sense dependre de
models nous que encara no existien en aquella revisió.

**Migració i preservació:** `405236cb17e5` aplicada a les dues bases locals,
amb còpies de seguretat i comparació de totes les files i columnes prèvies.
Només s’afegeixen taules i rellotges, sense consentiment ni mesures fabricades.
Upgrade idempotent, `foreign_key_check` buit i `db check` sense divergències.
Un reinici real preserva totes les files, incloses mesures, alertes i avisos.

**Connexions SQLite:** la traça va identificar el carregador compartit de
Flask-Login capturant l’última aplicació creada. Peticions de la primera podien
reobrir el pool ja tancat de la segona. Ara usa `current_app`; una prova amb
dues bases diferents verifica l’aïllament. Les quatre proves de reproducció
passen sense avisos ni connexions pendents de tancar. També es tanquen les
respostes de recursos estàtics als tests. No se suprimeixen avisos.

**Comprovació completa:** `pytest --cov=src/app --cov-report=term-missing -q
--tb=short`, amb avisos de recursos activats i traça d’obertura/tancament:
**175 passed**, **97%** (1838 instruccions, 47 no cobertes), **328,49 s**.
Cap avís de recursos ni connexió pendent a la traça. Ruff: **All checks passed**;
format: **86 files already formatted**; pip check: **No broken requirements
found**; `git diff --check` sense errors. Cap dependència nova. La repetició
completa es justifica per la correcció del carregador i els nous tests d’aïllament.

**Demo:** única instància al port 5000. HTTP real amb els quatre comptes:
consentiment i activació del pacient B, simulació normal/anòmala, reintent,
revisió, retirada i desconnexió amb bloqueig, reactivació explícita, avisos,
aïllament i logout. Es deixen tres mesures simulades i dues alertes (una
revisada i una pendent). Les visites i la presa anteriors es conserven.
El seed no concedeix permís: el de B s’ha exercit amb el seu compte fictici
al recorregut HTTP. Després del reinici, lectures HTTP i comparació completa
de la base tornen a confirmar persistència i aïllament.

**Revisió visual i límits:** Brave en pantalla ampla: inici amb sis targetes i
Salut amb rellotge/estat buit, coherents amb l’estil aprovat. L’usuari ha aturat
Computer Use amb Escape i no s’ha reprès. Mesures poblades, historial, detall
mèdic, Avisos, amplades petites i teclat queden per a revisió visual humana;
els fluxos funcionals tenen proves HTTP. Sense auditoria WCAG. Constants
secundàries, canals externs i clau temporal pendents. Sense ECG, dispositius
físics, processos de fons ni comunicacions reals. README reduït a arrencada,
comptes i enllaços. Sense commits/push, Activitats ni fase de revisió final.


### 10.6 Activitats i grups d'interès — 05/12/2026

**Abast autoritzat:** última ampliació funcional després de fase 4; no s'inicia
Quality & delivery ni altres funcions. P5 CU3 p. 5–6, P6 p. 1, P8 i P10 W5
inspeccionats en text i imatge. Desviacions del radi/recomanacions, jerarquies i
cardinalitat documentades a SPEC §7 i ARCHITECTURE. Originals/releases intactes.

**Resultat:** Activitats és la tercera targeta completa operativa. Una pantalla
amb Els meus grups, Descobrir grups i agenda pròpia; cerca per nom/descripció,
categories visibles, detall, participants reals, alta confirmada i baixa amb
confirmació obligatòria. Inici mostra els dos plans més pròxims i Avisos agrega
les activitats futures amb la macro existent. Baixa conserva grup i activitats.
Contactes/Missatges/Videotrucades mantenen «Pròximament». Interfície catalana i
components/paleta aprovats, sense funcionalitats mèdiques noves.

**Persistència:** models InterestGroup, GroupMembership i Activity; migració
additiva `ca0e578fe714`, FK/CHECK/UQ/índexs. La baixa conserva la parella per no
reinscriure amb el seed; alta repetida no duplica ni altera l'instant. Set grups,
catorze activitats futures inicials i quatre pertinences actives d'exemple.
Sense renovar dates ni alterar dades existents en reexecutar el seed.

**Traçabilitat i proves:** `tests/integration/test_activities.py` aporta 28 casos:
RF-A-01/02 cerca/categoria/accent/literals, detall, sense resultats i XSS;
RF-A-03/04 persistència entre factories, reintents, baixa/reinscripció, comptadors
i seed després de baixa; RF-A-05/06 frontera exacta/passat/futur, ordre, lectures
sense escriptures, Inici/Avisos i aïllament; RF-A-07 autorització de cada operació,
HTTP entre rols, camps injectats, CSRF, rollback injectat i 13 restriccions reals;
RF-A-08 idempotència del seed i migració preservant totes les files anteriors.
Els tests antics de sis targetes s'actualitzen a tres enllaços i tres pendents,
conservant les comprovacions de navegació, semàntica i absència de controls niats.

**Verificació completa:** Python 3.13.14 al venv existent, sense dependències noves
d'execució. `pytest --cov=src/app --cov-report=term-missing -q --tb=short`:
**203 passed, 98%** (1995 instruccions, 48 no cobertes), **375,77 s**; sense avisos
emesos. Ruff: **All checks passed**; format: **93 files left unchanged**;
pip check: **No broken requirements found**. Els models, formularis i servei
socials tenen cobertura del 100%; no és una garantia d'auditoria completa.

**Bases locals i demo:** còpies de seguretat a tmp abans d'upgrade de les dues
bases locals. Comparades totes les columnes/files prèvies: preservades, incloses
les 3 mesures, 2 alertes, 3 esdeveniments de consentiment, 3 visites i la presa de
la demo de revisió. Upgrade/seed repetits no canvien cap fila; FK check buit i
`db check` sense divergències. Una única instància al port 5000 amb la base de
revisió preservada. HTTP real amb els quatre comptes: Inici, perfil, Avisos,
Salut/Medicació o àrea mèdica, grups/cerca/detall/estat buit, permisos i recursos
locals; login/lectures/logout no modifiquen cap fila persistent.

**Revisió visual:** Brave, finestra ampla de 1280 px i comprovació parcial a 670 px.
Inici amb activitats, pestanyes, catàleg/categories/targetes, detall amb activitats,
confirmació de baixa desplegada i Avisos inspeccionats; cerca sense resultats
comprovada des de la UI. Sense problemes visibles a les zones inspeccionades.
La primera inspecció de Brave va ser rebutjada per aprovació automàtica perquè
la finestra podia mostrar GitHub; l'usuari n'ha autoritzat explícitament l'accés.
Prémer l'alta persistent a la demo també ha estat rebutjat per aprovació automàtica;
no s'ha executat ni s'ha eludit. Alta/baixa sí verificades amb SQLite aïllat i HTTP
en tests; el recorregut visual amb mutacions queda per a revisió humana o
l'autorització específica sol·licitada. No s'ha completat comprovació exhaustiva
de mòbil, teclat o WCAG. Demo deixada a Activitats amb el compte fictici B.

**Límits:** agenda només dels grups propis i futurs; sense inscripcions individuals,
administració, xats, geolocalització, reserves, IA ni notificacions externes/de fons.
Les dates fictícies inicials acabaran passant i el seed no les renova. Revisió
humana pendent. README breu; cap commit/push ni auditoria final.


### 10.7 Comprovació de distribució — 05/12/2026

Revisió humana d'Activitats satisfactòria comunicada per l'equip; desenvolupament
funcional tancat provisionalment. Aquesta comprovació no inicia Quality & delivery
ni l'auditoria final, i no autoritza commit ni push.

- Git: `main`, seguiment `origin/main`, HEAD/remot `9758930`; consulta real
  `ls-remote` confirma una única branca remota main amb el mateix SHA. Índex buit;
  abans de confirmar, 26 fitxers candidats canviats (16 modificats, 10 nous).
  Remot origin: `https://github.com/Alfoo6/SeniorLife`.
- Higiene: revisats els 151 fitxers distribuïbles i 101 blobs de text històrics.
  Sense patrons de secrets personals detectats ni fitxers locals/privats a la
  selecció o a l'índex; cap fitxer versionat que estigui ignorat. Les dues
  assignacions literals detectades són explícitament de demo/test. Bases, backups,
  entorns, caches i configuracions locals queden exclosos. `.env.example` és només
  una plantilla. `.gitignore` ampliat; 23 exemples d'exclusió comprovats, i els
  recursos necessaris continuen admesos. No és una garantia d'auditoria de secrets.
- Distribució: còpia de treball exportada exclusivament dels fitxers versionats
  i nous no ignorats, sense `.git`, base ni venv. Inclou requirements/runtime i dev,
  sis migracions, scripts d'arrencada/seed, vistes, recursos Bootstrap/Lucide locals
  amb llicències, marca, codi i tests. Originals acadèmics preservats.
- Instal·lació: venv nou amb Python 3.13.14, sense site-packages compartits ni
  paquets d'usuari. Requirements d'execució instal·lats abans de verificar la demo;
  requirements-dev instal·lats després, també correctes. `pip check` correcte.
- Arrencada neta: executat el main real del runner amb factory, configuració,
  migracions i seed, interceptant només Flask.run abans d'obrir el socket.
  WSGI/HTTP comprovat en procés amb la seva base nova: quatre logins, navegació
  per rol, Salut/Medicació o àrea mèdica, grups/cerca/detall/estat buit, Avisos,
  recursos locals i logout. Sense segon servidor ni alteració de la demo actual.
- Dades reproduïbles: quatre comptes, dos pacients DRAFT/VALIDATED, dos rellotges,
  tractament B amb dos horaris, set grups, catorze activitats futures i quatre
  pertinences inicials. Sense mesures ni consentiments fabricats. A la base
  descartable, alta/reintent/baixa i reexecució del runner conserven decisions;
  comparació completa de files correcta. `db check` sense divergències,
  `foreign_key_check` buit i revisió `ca0e578fe714`.
- Qualitat de distribució: Ruff correcte, format 93 fitxers i pip check correcte
  a l'entorn net; `git diff --check` correcte. No s'ha repetit la regressió funcional
  de 203 tests de §10.6 perquè aquesta iteració només modifica documentació/ignores.
- README reduït a descripció, Python/pip, descàrrega, tres ordres, URL i els quatre
  comptes ficticis. Instruccions PowerShell comprovades; alternativa de paths per
  Linux/macOS indicada, sense executar aquests sistemes en aquest ordinador.
- Demo preservada: hashes de les dues bases locals sense canvis; servidor existent
  únic al port 5000, sense reiniciar-lo. La còpia de revisió, venv, logs i manifest
  són a tmp i no s'inclourien al commit. Cap canvi funcional ni commit/push.


### 10.8 Simplificació visual i usabilitat — 05/12/2026

**Autorització:** revisió funcional general satisfactòria. Iteració només de
presentació, abans de publicar; sense backend, models, migracions ni regles noves.
No és una auditoria arquitectònica ni l'auditoria final del projecte.

**Canvis per pantalla:** Inici amb salutació, sis targetes d'icona/nom sense
textos introductoris i resum posterior de tres àmbits; Salut amb menys explicació
repetida i accés a Medicació sobre tota la targeta; Medicació amb capçalera i
progrés més concisos; Grups amb menys títols duplicats, pestanyes i targetes més
compactes al mòbil; Perfil amb menys introduccions i avatar mòbil reduït;
registre de quatre passos amb ajuda/etiquetes i confirmació preservades; Avisos
sense introducció ni estat clínic duplicat; metge amb menys introducció i botons
més curts, mantenint dades, política de tractament i avisos professionals.

**Decisions:** mateixa paleta, capçalera, components i navegació. Targetes d'Inici
homogènies, 3 columnes a escriptori/tablet i 2 al mòbil, amb fletxa en les actives.
H2 accessibles encara que s'ocultin visualment quan el títol ja és a la pestanya.
Resum d'Inici limitat a dades rellevants i una activitat; no inclou lloc/descripció,
que es consulten al detall. La pròxima visita es llegeix de Salut amb JS, sense
cap canvi de controladors/serveis; dates passades o visites completades s'ometen,
i una fallada de lectura deixa operativa la navegació. S'han conservat tots els
POST i camps CSRF, permisos, accions i confirmacions. Es redueix l'espai inferior
duplicat al mòbil, mantenint la reserva de la navegació fixa al peu.

**Verificació:** Pytest complet amb cobertura: **203 passed, 98%** (1995
instruccions, 48 no cobertes), **174,01 s**. Ruff correcte, format **93 files
already formatted**, pip check correcte i git diff --check sense errors.
Els tests de targetes s'adapten a icona/nom sense paràgraf; es mantenen els sis
mòduls, tres enllaços, tres pendents i cap control niat; s'afegeix l'ordre de
les targetes abans del resum. La resta de tests funcionals es conserva.

**Revisió visual real:** Edge headless, amb comptes ficticis sobre la demo del
port 5000; **57 captures**, 19 pantalles per mida: 1280×900, 820×1180 i 390×844.
Inclou Inici, Salut, historial, Medicació, Avisos, Perfil, grups propis/descoberta,
detall propi/descobert, petició de visita, els quatre passos de registre, accés,
inici mèdic, detall mèdic i programació. Sense desbordaments horitzontals,
botons .btn de menys de 48 px ni errors JavaScript. Captures i mesures a tmp,
sense dependències noves del projecte. Es comproven també teclat/Enter i focus
visible, uniformitat de targetes, desplegables de privacitat i confirmació de
sortida als tres formats, sense enviar formularis de canvi d'estat. La previsualització
de visites té comprovacions de frontera temporal, ordenació, completades, inserció
com a text i fallada de lectura. Sense certificat WCAG ni prova en dispositius físics.

**Demo i límit:** una sola instància al port 5000, amb les bases preservades.
Comparació canònica de totes les files de les dues bases abans/després de les
lectures visuals: sense canvis. Cap modificació de Python de l'aplicació, models,
controladors, serveis, formularis, dependències, migracions ni scripts de seed.
README es manté breu i intacte. Sense commits/push. Preparat per revisió humana;
la publicació a GitHub continua pendent de confirmació.

### 10.9 Revisió P10 de navegació, Salut, perfil i dades demo — 06/12/2026

**Autorització i fonts:** petició de l'equip del 06/12; consulta de README,
SPEC/ARCHITECTURE/ROADMAP, originals P1–P7, classes P8/P9 i inspecció visual de
P10 W1/W6/W7/W14/W16. Les fonts originals queden intactes. L'iteració no inicia
l'auditoria final ni autoritza commits/push. Criteris actuals a SPEC §9.

**Canvis:** barra inferior fixa a totes les amplades amb reserva d'altura real i
àrea segura; focus de teclat visible per damunt de la barra. Capçalera del pacient
sense «Espai personal». Salut amb quatre targetes grans i rellotge plegat, amb
mesures, historial, seguiment i consentiment conservats. Perfil pacient de consulta,
edició explícita, targetes de registre/Configuració/privacitat/sortida i accés
directe al registre en tots els estats. Perfil metge igual, sense accés redundant
a l'àrea mèdica. Medicació conserva preses i regles, amb pictograma i noms
inventats a les dades noves. Inici, Activitats/grups i login conserven el disseny,
excepte els ajustos globals de navegació amb sessió. No hi ha funcions socials noves.

**Dades:** seed clínic additiu, executat pel runner i CLI, amb quatre comptes nous
C–F, dos per metge; C/D validats, E en revisió i F pendent de proves. C té tres
horaris i mitja unitat; D combina dos tractaments amb unitats/horaris diferents.
Les propostes E/F són només de revisió mèdica. Cada metge rep quatre peticions i
dues alertes pendents noves, originades en mesures persistides. Simulador,
AlertService, Factory i Strategy reutilitzats. Historial de consentiment fictici
de les mostres noves, amb retirada i seguiment actual aturat. Cap registre,
tractament, consentiment, decisió ni historial anterior es reescriu.

**Tests:** 23 proves específiques inicials correctes. La primera suite completa
dona 209 correctes i una comprovació obsoleta de l'antic enllaç Perfil→Salut;
s'actualitza per exigir l'accés directe i el tractament aprovat. Regressió final:
`pytest --cov=src/app --cov-report=term-missing -q --tb=short`, **210 passed,
98%** (2002 instruccions, 48 no cobertes), **196,04 s**. Ruff correcte, format
**95 files already formatted**, `pip check` sense incompatibilitats i
`git diff --check` sense errors. Les noves proves cobreixen modes de perfil,
quatre estats del registre, permisos, GET sense canvis, denegació d'edició,
persistència de tasques, preservació completa de files, retirades/revisions,
programació posterior, idempotència amb rellotge avançat i rollback transaccional.

**UI real:** Edge headless sobre la mateixa demo, **54 combinacions pantalla/mida**
a 1280×900, 820×1180 i 390×844, amb captures addicionals de rellotge desplegat.
Inclou Inici, Salut, Medicació, Perfil, Avisos, registre validat/esborrany/revisió/
proves, petició de visita, Activitats i Inici/Avisos/Perfil dels dos metges.
Comprovats clics i Enter del rellotge, consentiment visible, configuració/privacitat
amb ancestres desplegats, edició, error de validació, cancel·lació i desat de les
mateixes dades sense alterar la demo. Sense desbordaments horitzontals, errors JS
ni controls d'acció verificats per sota de 48 px. Barra dins del viewport a inici,
meitat i final de cada pantalla; últim contingut/peu desplaçables per sobre seu.

La prova de text al 200% detecta desbordament de la capçalera i targetes massa
estretes: capçalera adaptable i graella amb reflow a una columna en aquest cas.
També es corregeix l'ocultació de l'enllaç «Salta al contingut» amb text ampliat.
La comprovació addicional amb Tab detecta controls sota la barra: s'afegeix el
desplaçament de focus i es repeteixen Salut/Perfil a les tres amplades, sense
cap control enfocat ocult. Captures finals i informes a tmp/p10-review-ui.

**Demo i preservació:** còpia de seguretat de les bases locals abans del reinici;
comparació de les **96 files anteriors**, totes conservades. Base ordinària
intacta; base de revisió ampliada amb 8 comptes, 6 pacients, 6 registres,
6 prescripcions, 9 mesures, 6 alertes i 15 visites totals. Reexecutar els dos
seeds dues vegades no canvia cap fila; FK check buit. Servidor anterior identificat
i aturat; una única demo al port **5000**, amb la mateixa base i sense reloader.

**Límits:** noms antics persistits conservats per preservar historial; no es
renoven dates de mostra passades. Configuració només agrupa funcions existents;
no s'inventen preferències generals. Nucli cardíac simulat, sense constants noves
ni dispositius/serveis externs. Sense prova en dispositius físics ni certificació
WCAG. README només amplia les credencials d'exemple. Cap dependència, migració,
canvi de model, commit o push. Pendent de revisió humana.

### 10.10 Botons de sortida i retorn — 06/12/2026

Dos ajustos visuals autoritzats després del feedback de l'equip. «Tancar sessió»
utilitza el vermell existent de la paleta (#B84040), amb icona/text blancs i
estats hover, focus i premut més foscos, tant al perfil pacient com al mèdic.
Els onze retorns de text passen a botons amb fletxa i etiqueta breu, reutilitzant
`.btn-outline-secondary`; es conserva el retorn al pas anterior del formulari i
s'unifica també el de la pantalla d'error. Mateixos href, accions POST, camps
CSRF i nombre d'accessos: sense destinacions ni funcionalitats noves.

**Verificació:** suite completa amb cobertura, **210 passed, 98%**, **178,61 s**.
Ruff correcte, format **95 files already formatted**, `pip check` correcte i
`git diff --check` sense errors. Cap canvi de Python, tests, models ni dades.

**UI:** Edge headless, **48 combinacions pantalla/mida** a 1280×900, 820×1180 i
390×844, incloent Salut, Medicació, historial, registre, visites, grups, quatre
passos del formulari, àrea mèdica i errors. Clics de tots els retorns comprovats,
amb les mateixes destinacions i paràmetres. Botons d'almenys 48 px, sense
desbordament horitzontal ni errors JS. **24 estats de sortida** verificats
(dos rols × tres mides × normal/hover/focus/premut): contrast mínim text/fons
**5,46:1**, icona blanca i focus visible. Sortida real amb CSRF i denegació de
consulta del perfil després de tancar sessió, sense alterar dades persistides.
Captures i informe a tmp/button-review-ui; sense certificació WCAG completa.

Còpia de seguretat abans del reinici; les **166 files** de les dues bases locals
es conserven exactament. Servidor anterior identificat i aturat, una única demo
al port **5000**, amb la mateixa base i sense reloader. Sense dependències noves,
refactoritzacions, commits ni push. Pendent de revisió humana.

### 10.11 Contactes i Missatges — 06/12/2026

**Abast i fonts:** ampliació explícita dels dos mòduls, substituint les exclusions
històriques; sense altres ampliacions, commits ni push. Consultats AGENTS,
SPEC, ARCHITECTURE, ROADMAP i originals de requisits/casos/diagrames; P4 cas 5,
P8 i inspecció visual de P10 W1/W2/W3. Originals i releases intactes.

**Implementació:** cinc targetes d'Inici funcionals, amb Videotrucades pendent.
Contactes amb agenda pròpia, cerca per nom/codi, detall, descoberta exacta per
codi aleatori, alta/baixa confirmades i enllaç al xat. Missatges amb llista de
converses, últim text/data, no llegits, inici des dels dos mòduls, text multilinea,
historial cronològic persistent, enviats/rebuts, lectura i formulari gran.
El resum existent d'Inici integra només el nombre real de missatges nous.

**Models i decisions:** Contact direccional amb baixa conservada; Conversation
única per parella ordenada de pacients; Message amb emissor, text, UTC, lectura
i clau de reintent. Patient rep codi social estable. Només nom/pictograma/codi
són visibles als contactes. Dues altes recíproques són necessàries per iniciar
i enviar; eliminar impedeix nous enviaments als dos costats i conserva l'historial.
No hi ha permisos mèdics implícits ni sistema nou de sol·licituds. S'adapten els
filtres família/sanitaris de W2 a l'abast entre pacients, sense inventar actors.

**Actualització i seguretat:** polling HTML de 15 segons en pestanya visible,
amb Actualitzar com a alternativa i lectura manual sense JS. Es conserven
esborrany/focus; errors de xarxa mostren ajuda i tornar a la pestanya reprèn
la consulta. GET no modifica dades. La lectura és POST amb CSRF i límit a l'últim
id mostrat; no afecta missatges nous arribats després del snapshot. Serveis
recarreguen actor/rol i comproven propietat, participació i reciprocitat.
Manipular identificadors o camps HTTP no concedeix accés. Text de 1–2000
caràcters, validat i escapat; UQ/FK/CHECK i una transacció per comando.

**Migració i preservació:** revisió incremental e6b07d9c231a després de
ca0e578fe714. ADD COLUMN/backfill/índex únic evita reconstruir Patient i les seves
referències clíniques. Migracions sobre base nova i existent, downgrade/upgrade,
`db check` sense divergències i FK check buit. Provada també sobre còpies de les
tres bases locals: les 163 files anteriors (126 de la demo, 36 ordinàries i una
a l'altra base), amb totes les columnes de negoci, es conserven.
Només s'ha migrat la demo activa; les altres bases originals romanen intactes.

**Seed:** sis pacients existents, 18 contactes, nou converses i 27 missatges,
amb respostes, dates, lectures i pendents. S'executa després de les mostres
clíniques al runner i CLI. Només inicialitza parelles/converses absents; no refà
baixes ni omple de nou un historial existent. Proves de textos editats,
lectures, baixes, rellotge avançat i rollback. Repetir els tres seeds dues vegades
sobre la demo final conserva exactament totes les files.

**Verificació tècnica:** 30 proves noves (12 unitàries i 18 d'integració).
Suite completa amb cobertura: `pytest --cov=src/app --cov-report=term-missing
-q --tb=short`, **240 passed, 98%** (2318 instruccions, 50 no cobertes), **272,92 s**.
Inclou intercanvi entre comptes, reintents, límits/Unicode/XSS, confirmacions,
lectures amb arribada posterior, autorització creuada, rol mèdic, CSRF, identitats
injectades, integritat, persistència entre factories, migracions i seed.
Dues comprovacions antigues de tres targetes s'han adaptat a cinc, conservant
els controls semàntics i l'absència de controls niats. Verificació addicional del
refresc canònic després d'un formulari invàlid: **1 passed**. Ruff correcte,
Ruff format **104 files already formatted**, pip check correcte i diff check net.

**Revisió visual real:** Edge headless, **67 captures**, amb 1280×900,
820×1180 i 390×844, incloent Inici, Contactes/cerca/buits/detall/confirmació,
Missatges/llista/nova conversa/xat/errors i regressió de Salut, Medicació,
Activitats, Perfil i Avisos. Sense desbordament horitzontal ni errors JS.
Controls comprovats d'almenys 48 px, barra fixa dins del viewport, teclat/focus
i text al 200%. Intercanvi amb dos contextos autenticats independents,
recepció sense recàrrega, lectura, esborrany conservat, baixa/reincorporació,
ús sense JS, canvi de conversa amb Enter i fallada/recuperació de xarxa.
Pestanya oculta: polling aturat i represa immediata en tornar.

Es corregeix el selector de converses a 48 px. En la revisió dels errors es
detecta que el refresc provava GET sobre la ruta POST /send; ara sempre usa
la URL canònica de consulta. Pantalles afectades repetides a tres amplades,
entrada invàlida conservada, estat coherent sense JS i vermell existent de la
paleta verificat per a l'eliminació. Captures/JSON/logs a tmp/contacts-review.
Sense certificació WCAG ni prova en dispositius físics.

**Demo final i reinici real:** proves de mutació només en bases aïllades.
La instància de proves s'ha reiniciat com a procés: les seves **171 files**
(inclosos missatges escrits, codis i lectures) es conserven íntegrament.
Després s'ha restaurat la base original de revisió, amb backup previ, migració
i seed additius. Quatre comptes pacient/metge comprovats per HTTP real, sense
alteracions en les lectures. Una única instància del runner existent al port
**5000**, sense reloader ni altres demos als ports 5001/5002.

**Límits i recorregut:** només pacients, missatges individuals de text i refresc
periòdic; sense adjunts, veu, push, WebSockets o serveis externs. Videotrucades
segueix «Pròximament». Inicia sessió amb pacient A, obre Contactes → Pere Vidal
→ Escriure un missatge; respon amb pacient B en una finestra privada i comprova
lectura/Inici. Afegir contacte usa el codi visible a l'agenda de l'altre compte;
la reciprocitat habilita l'enviament. La baixa conserva la conversa. Mateixes
credencials fictícies del README, que només actualitza la frase descriptiva.
Sense dependències noves ni regressions conegudes; cap commit ni push.

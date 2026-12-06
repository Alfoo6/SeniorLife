# SeniorLife — Especificació funcional V1

**Abast vigent del 06/12/2026:** Contactes i Missatges queden autoritzats segons
§10; aquesta instrucció substitueix les exclusions històriques corresponents.
Cinc targetes d'Inici són funcionals. Només Videotrucades manté «Pròximament».

**Revisió P10 autoritzada el 06/12/2026:** ajustos de navegació, Salut, perfil i
dades fictícies, descrits a §9. Aquesta autorització substitueix el tancament
provisional anterior només per a aquesta iteració. Sense commits/push.

**Revisió humana del 05/12/2026:** Activitats satisfactòria; desenvolupament
funcional tancat provisionalment. Només es prepara la distribució de la demo,
sense noves funcionalitats ni auditoria final. Commit/push pendents de confirmació.

**Activitats i grups autoritzats el 05/12/2026:** última ampliació abans de
la demo compartible. Substitueix les exclusions de grups/Activitats dels apartats
històrics; només Contactes, Missatges i Videotrucades mantenen «Pròximament».
No s'inicia l'auditoria final ni cap altra ampliació. Abast i acceptació a §7.

**Fase 4 autoritzada el 05/12/2026:** aprovades per l'equip la simplificació,
medicació, targetes clicables i sol·licituds de visita de la versió anterior.
El nucli de monitoratge és cardíac, amb consentiment i activació separats,
simulació mèdica manual i dades identificades com a simulades. Salut presenta
rellotge, última mesura, historial secundari i privacitat; només el metge veu
llindars, risc i simulador. Avisos agrupa preses pendents d'avui/pròximes 24 hores,
peticions i confirmacions de visita i alertes de salut, reutilitzant les dades
existents. No hi ha motor de notificacions ni processos de fons. Les constants
secundàries queden pendents per prioritzar el recorregut cardíac complet.
Activitats i grups s'incorporen amb l'autorització posterior indicada més amunt;
tampoc s'inicia la fase de revisió final.

Estat: especificació de planificació, 04/12/2026. Destinataris: equip Gonzalo&Co. Lliurament previst: 18/12/2026. Aquest document defineix comportament verificable; les normes de desenvolupament són a `AGENTS.md`. L'arquitectura i la persistència física es definiran posteriorment a `ARCHITECTURE.md`.

## 1. Fonts i caràcter dels requisits

| Referència | Font original |
| --- | --- |
| COM | [Compromís d'entrega](<docs/00-commitment/Proposta_de_Servei_i_Compromís_de_Entrega_Gonzalo&Co.pdf>), pàg. 5–8 |
| P1–P3 | [Requisits, conflictes i dependències](<docs/01-requisits/Requisits, conflictes i dependències.pdf>) |
| P4 | [Llista de casos d'ús](<docs/02-casos-us/Pregunta 4.pdf>); els números de cas citats són els d'aquesta llista |
| P5 | [DCUS i diagrames](<docs/02-casos-us/Pregunta 5.pdf>); CU1 registre mèdic, CU2 perfil, CU3 grups |
| P6 | [Activitats](<docs/03-diagrames-dinamics/Diagrames d'activitat-P6.pdf>) |
| P7 | [Seqüències](<docs/03-diagrames-dinamics/Diagrames de seqüència.pdf>) |
| P8 | [Classes: xarxa social i visites](docs/04-model-domini/DiagramaClasses-P8.png) |
| P9 | [Classes: salut, wearables i alertes](docs/04-model-domini/DiagramaClasses-P9.png) |
| P10 | [Wireframes](docs/05-disseny-ui/Wireframes-P10.pdf); W indica el número de pantalla, no la pàgina |
| V1 | Instruccions funcionals de l'equip del 04/12/2026, concretades en aquest document |

**Evidència acadèmica disponible:** no s'ha incorporat `Projecte_EP_2627.pdf` ni una rúbrica de P11. COM compromet un prototip amb codi i tests al tercer sprint; les 12 hores són una estimació de l'equip. No es pot atribuir al professor una exigència més detallada sense l'enunciat. La selecció mèdica de V1, les prioritats i les decisions D1–D8 són pròpies del prototip. Les fonts originals i els gràfics s'han consultat sense modificar-los; es conserven en els directoris actuals.

## 2. Abast, prioritats i permisos

**Imprescindible (I):** autenticació, perfil, permisos per pacient assignat, registre de quatre passos i revisió mèdica, freqüència cardíaca completa, consentiment, simulació manual, llindars, alertes mèdiques, tractament amb horaris diaris, preses del dia i àrea mèdica. Han de funcionar amb persistència real.

**Secundari (S):** temperatura, saturació d'oxigen, passos i son amb la mateixa lògica genèrica; consulta de preses de dies anteriors; alertes simulades de cuidador/urgències i clau mèdica temporal de P9. Es defineixen per poder implementar-les després del nucli I; la seva absència s'ha de declarar i no impedeix demostrar el nucli. Una funcionalitat S implementada ha de respectar totes les seves regles i permisos.

**Fora d'abast:** Contactes, Missatges, videotrucades reals, seguiment familiar, estadístiques, pagaments, aplicacions natives, ECG, gràfiques avançades, catàleg farmacològic real, posologies complexes, processos periòdics, dispositius físics i comunicacions externes reals. Tampoc registre públic, recuperació de contrasenya, portal per clau temporal, calendaris avançats, assignació automàtica de metges ni administració de comptes.

L'inici conserva les sis entrades de W1. Salut, Medicació i Activitats són enllaços complets operatius; Contactes, Missatges i Videotrucades mostren «Pròximament» i no ofereixen operacions. La resta d'exclusions no introdueixen entrades noves al menú.

**Orientació de producte confirmada el 05/12/2026:** SeniorLife és una aplicació d'acompanyament quotidià per a persones grans. L'inici del pacient mostra una salutació breu i les sis targetes; després, «El teu dia» resumeix dades reals de medicació, visites i activitats. La medicació presenta hora, nom, dosi, acció gran per marcar/desmarcar i progrés senzill; el tractament complet és una consulta secundària. El registre és inicial i, després de validar-lo, queda al perfil o desplegable a Salut. No s'exposen enums, llindars ni administració clínica al pacient. El metge disposa d'una àrea professional diferenciada, centrada en pacients assignats, registres, tractaments i avisos, sense obligació de reproduir les sis entrades del pacient. El monitoratge futur mantindrà configuració tècnica mèdica i consulta senzilla del pacient. Activitats i grups tenen l’autorització posterior de §7; la resta social continua exclosa. No es canvien les regles de negoci ni la identitat visual aprovada.

| Actor | Accés i operacions autoritzades |
| --- | --- |
| Visitant | Només inici de sessió amb comptes ficticis precreats. |
| Pacient | Només dades pròpies; perfil bàsic; esborrany i enviament mèdic; sol·licitud de visita i consulta de la resposta; consulta del tractament, mesures i avisos; registre de preses; consentiment i activació/desactivació del monitoratge. |
| Metge | Perfil propi i pacients assignats: revisió mèdica, proves, validació, programació de visites sol·licitades, prescripcions, llindars, consulta de mesures, simulador i revisió d'alertes. No pot consentir ni activar el monitoratge en nom del pacient. |

Cada pacient té exactament un metge assignat; un metge pot tenir diversos pacients o cap. L'assignació és preconfigurada i no editable des de la V1. Cuidador i urgències són destinataris ficticis, sense comptes ni accés.

Totes les lectures i escriptures exigeixen autorització al servidor. Sense sessió es demana iniciar-la; un recurs aliè o inexistent no revela dades i retorna una resposta equivalent de recurs no disponible. Una acció de rol no autoritzat es denega. Cap denegació modifica dades. Manipular identificadors, rol o assignació en una petició no concedeix permisos.

## 3. Regles funcionals i transicions

### M0 — Accés i perfil

Les credencials correctes obren l'inici corresponent al rol; les incorrectes mostren un error genèric. Tancar sessió impedeix continuar consultant contingut protegit mitjançant una nova petició.

El perfil permet editar nom, telèfon i, per al pacient, data de naixement. El nom és obligatori; el telèfon és obligatori per al metge, respectant P8, i opcional per al pacient. Quan s'informa, admet de 9 a 15 dígits amb prefix `+` opcional; la data és opcional i no pot ser futura. El correu identificador del compte, el rol i el metge assignat són de només lectura. Desar dades invàlides conserva els valors persistits i assenyala els camps; cancel·lar descarta només els canvis no desats. Aquests camps i formats són una concreció V1 de W16 (D1).

### M1 — Registre mèdic

Hi ha un registre mèdic vigent per pacient (D2). Els quatre passos són: dades mèdiques (malalties, símptomes i observacions), medicació declarada, data/hora de visita i resum/enviament. La declaració de medicació no és una prescripció aprovada. Es pot indicar explícitament «Sense malalties conegudes» i «Sense medicació».

L'esborrany admet camps incomplets i es recupera després d'una nova sessió; els camps presents han de tenir format vàlid. Per enviar cal una declaració de malalties o absència, medicació declarada o absència, visita amb data/hora futura i confirmació del resum. Els símptomes i les observacions són opcionals. Un error no envia ni aprova el registre.

| Origen → destí | Actor | Precondicions i efecte |
| --- | --- | --- |
| DRAFT → DRAFT | Pacient propietari | Desar parcialment o corregir dades vàlides; continuar més tard. |
| DRAFT → PENDING_REVIEW | Pacient propietari | Quatre passos complets; enviament explícit. Es bloqueja l'edició del pacient i es programa la visita. |
| PENDING_REVIEW → PENDING_REVIEW | Metge assignat | Corregir dades, revisar medicació, configurar llindars o completar videoconsulta simulada. |
| PENDING_REVIEW → PENDING_TESTS | Metge assignat | Motiu o petició d'informació/proves no buit; encara no es pot activar el monitoratge. |
| PENDING_TESTS → PENDING_TESTS | Metge assignat | Afegir informació/resultats en text i, opcionalment, concertar una altra visita. |
| PENDING_TESTS → PENDING_REVIEW | Metge assignat | Deixar constància dels resultats/informació sol·licitats i reprendre la revisió. |
| PENDING_REVIEW → VALIDATED | Metge assignat | Dades revisades; medicació confirmada o absència explícita; última visita simulada completada; llindars i política d'alertes cardíacs vàlids. Aprovar activa les prescripcions preparades, però no el monitoratge. |
| VALIDATED → VALIDATED | Metge assignat | Actualitzar dades mèdiques aprovades, tractament o configuració vàlids. Els canvis no reobren el registre ni reescriuen l'historial. |

Les altres transicions es deneguen sense canvis, inclosa la validació directa des de PENDING_TESTS. Repetir l'enviament o l'aprovació ja efectuats no duplica registres, visites ni prescripcions. El pacient consulta el registre enviat però no el modifica; la informació addicional la incorpora el metge durant la revisió simulada (D2).

Una visita passa de SCHEDULED a COMPLETED només per acció del metge assignat. La pantalla indica «Videoconsulta simulada» i permet completar-la immediatament per demostrar el flux, encara que la cita sigui futura (D3). No hi ha àudio, vídeo ni prova mèdica real. Una visita addicional conserva l'anterior; no s'implementa gestió avançada d'agenda. El pas 4 es presenta com «Revisió i enviament», per distingir-lo de l'aprovació mèdica.

**Ampliació autoritzada després de la revisió humana de fase 3 (05/12/2026):** les targetes actives de l'inici són enllaços complets amb fletxa, hover i focus; sense «Disponible» ni «Obrir…», sense controls niats. Les quatre pendents conserven «Pròximament» i no tenen enllaç.

**Sol·licitar visita:** des de Salut, el pacient propietari tria un únic motiu (revisió general, dubtes sobre medicació, no em trobo bé o altres consultes), una modalitat preferida (videotrucada o presencial) i una nota opcional de fins a 2000 caràcters. La petició queda pendent, vinculada al pacient i al seu metge assignat; s'explica que no és un servei d'urgències. El metge assignat consulta les pendents i confirma data/hora futures d'Europe/Madrid i resposta opcional (2000 caràcters). El pacient veu la confirmació, modalitat, data/hora i resposta a Salut. Repetir una programació idèntica no duplica la visita; una petició ja programada no es reprograma en aquesta ampliació. Les visites sol·licitades són independents de les inicials i no intervenen en els prerequisits de validació. No modifiquen registre, consentiment, monitoratge ni tractament. Sense disponibilitat, reserves automàtiques, calendari avançat, diagnòstic ni connexions reals; modalitats i programació són dades del prototip amb persones fictícies.

### M2 — Salut, consentiment i simulació

La salut mostra últim valor, unitat i instant, historial ordenat del més recent al més antic, metge assignat i estat explícit del monitoratge i del wearable simulat. Sense valors es mostra «Encara no hi ha mesures», mai un zero inventat.

| Constant | Unitat i validació del valor | Prioritat |
| --- | --- | --- |
| Freqüència cardíaca | bpm; nombre finit major que zero | I |
| Temperatura | °C; nombre finit | S |
| Saturació d'oxigen | %; nombre finit entre 0 i 100 | S |
| Passos | passos; enter no negatiu | S |
| Durada del son | minuts per dia; nombre finit entre 0 i 1440, presentat en hores/minuts | S |

Els formats i límits són de demostració i no constitueixen una validació clínica. No s'inclou ECG. Cada esdeveniment conté un únic valor i unitat de la constant, pacient, wearable i instant; aquesta simplificació escalar de P9 manté la correspondència valors/unitats (D4).

Un pacient té un wearable simulat preconfigurat, CONNECTED o DISCONNECTED. El metge pot canviar-ne l'estat i generar manualment mesures normals o fora de llindar des del detall del pacient. Una constant queda habilitada quan té un interval vàlid configurat; la cardíaca és obligatòria per activar el monitoratge. No hi ha generació automàtica. Els controls han d'indicar que són de demostració i mostrar el valor que s'ha generat; si no existeix un valor vàlid normal o fora de l'interval, l'acció corresponent s'informa com a no disponible.

**Activació:** consentiment inicialment absent i monitoratge inicialment desactivat. Només el pacient pot activar-lo, amb registre VALIDATED, consentiment explícit vigent, wearable CONNECTED i configuració cardíaca vàlida. Es conserva constància de la concessió/retirada del consentiment. El metge configura però no activa.

**Desactivació:** retirar consentiment o desactivar el monitoratge l'atura immediatament. La desactivació manual conserva el consentiment; retirar-lo l'elimina. Una desconnexió també atura el monitoratge. Recuperar consentiment o connexió no el reactiva: cal una nova acció explícita del pacient (D4). Les dades i alertes existents es poden consultar i revisar.

**Recepció:** abans de desar una mesura es comproven rol/assignació, registre validat, consentiment, monitoratge actiu, connexió, constant habilitada, unitat exacta, valor vàlid i llindars configurats. L'instant l'assigna el simulador en generar-la i no pot ser futur respecte de la recepció. Una entrada invàlida no desa mesures, alertes ni notificacions. Retirar consentiment bloqueja també noves alertes associades a mesures de monitoratge.

### M3 — Tractament i preses

El metge revisa la medicació declarada i prepara prescripcions amb nom fictici no buit, dosi numèrica finita positiva, unitat de dosi no buida i un o més horaris diaris fixos diferents en format HH:MM. També pot confirmar que no cal tractament. No hi ha pauta setmanal, condicional ni càlcul farmacològic.

Les prescripcions són PROPOSED durant la revisió, ACTIVE després de l'aprovació mèdica i WITHDRAWN quan es retiren. El metge pot descartar una proposta passant-la a WITHDRAWN; no es reactiven prescripcions retirades. Només el metge assignat pot crear/modificar/retirar; després de validar el registre, una nova prescripció aprovada és activa immediatament. El pacient només consulta el tractament aprovat i registra preses.

Cada presa programada s'identifica funcionalment per prescripció lògica, data i hora: només hi ha un resultat, NOT_RECORDED o TAKEN. Marcar/desmarcar actualitza aquest resultat; repetir una mateixa acció és idempotent. Es pot modificar una presa del dia actual quan ja ha arribat l'hora prevista; preses futures i dies passats són de consulta (D5). No registrar no significa confirmar que no s'ha pres el medicament.

Crear o modificar una prescripció té efecte des de l'instant de confirmació: només canvia els horaris encara futurs; retirar-la suprimeix les preses futures. Les preses ja vençudes, tant registrades com no registrades, conserven nom, dosi, unitat, horari i resultat anteriors. No s'afegeixen preses retroactives. Les revisions d'una prescripció no creen duplicats per a la mateixa data/hora (D5); l'esquema per conservar aquest historial queda per a arquitectura.

La medicació mostra tractament vigent, preses d'avui i pròximes preses encara no registrades, ordenades, dins les 24 hores següents, inclòs el canvi de dia. La consulta de dies anteriors és S. Si no hi ha tractament o preses, s'explica amb un estat buit. Els avisos de pròxima medicació es calculen en consultar la pantalla; no hi ha alertes automàtiques d'incompliment ni processos en segon pla. Les dates i horaris de l'usuari són d'Europe/Madrid (D5).

### M4 — Llindars, alertes i avisos

El metge defineix **un interval vigent per pacient i constant**, amb extrems finits i unitat corresponent, `minimum < maximum`, un risc LOW/MEDIUM/HIGH (baix/mitjà/alt) i un conjunt de tipus de destinatari sense repeticions. Els extrems han de respectar el domini del valor. MEDICAL sempre és present; CAREGIVER i EMERGENCY són opcionals S. EMERGENCY només es pot seleccionar amb risc HIGH; una combinació invàlida es rebutja. Totes les xifres són fictícies, sense valors clínics oficials ni motor de regles (D6).

Una mesura és normal si `minimum <= value <= maximum`. A igualtat amb qualsevol extrem no hi ha alerta. Fora d'aquest interval, es desa una alerta per tipus de destinatari configurat, totes amb el risc escollit. No es dedueix la gravetat a partir de la distància al llindar. Les alertes retenen valor, unitat, instant i configuració avaluada; canviar els llindars afecta només mesures noves.

**Unicitat i resultat complet:** el simulador identifica establement cada esdeveniment. Reenviar-lo amb el mateix contingut no duplica la mesura, les alertes ni la constància de notificació; reutilitzar-ne la identitat amb dades diferents és un conflicte sense canvis. Dos esdeveniments diferents poden tenir el mateix instant/valor. Com a màxim existeix una alerta per esdeveniment i tipus destinatari. La recepció vàlida desa conjuntament mesura i alertes requerides, o no desa cap canvi; no es deixa una mesura pendent d'avaluació. També s'exigeixen els permisos i les condicions actuals en un reintent (D6).

Cada alerta comença PENDING. Només el metge assignat la passa a REVIEWED; repetir la revisió no crea efectes i no hi ha retorn a pendent. El pacient veu els avisos propis i el seu estat, però no els revisa clínicament. CAREGIVER i EMERGENCY tenen destinataris ficticis preconfigurats, sense gestió de contactes ni receptors reals. Les notificacions es registren com a simulades i no provoquen trucades ni enviaments externs. La revisió mèdica no representa una actuació real d'urgència.

**Clau temporal (S):** cada alerta MEDICAL té una clau pròpia, instant d'emissió i caducitat exactament 24 hores després. És vàlida només si correspon a aquella alerta i `issued_at <= now < expires_at`; una clau incorrecta o caducada es rebutja. Revisar l'alerta no renova la clau i un reintent no n'emet una altra. Es representa en el model i es verifica amb temps controlat als tests; no hi ha portal ni ruta d'accés amb clau, i no substitueix els permisos de sessió (D7).

### M5 — Àrea mèdica

L'inici del metge ofereix accés a l'àrea mèdica, amb pacients assignats, registres PENDING_REVIEW/PENDING_TESTS i alertes pendents. El detall del pacient agrupa registre, visites simulades, medicació, configuració, mesures, simulador i alertes. Les mateixes regles M1–M4 s'apliquen a qualsevol entrada de navegació; aquest mòdul no defineix operacions duplicades. Les llistes i els comptadors exclouen els pacients aliens i disposen d'estat buit.

## 4. Pantalles i navegació

| Pantalla V1 | Referència P10 i navegació |
| --- | --- |
| Inici de sessió | Complementària: necessària per distingir els dos rols; després porta al seu inici. |
| Inici del pacient | W1: sis entrades i «El teu dia» amb preses i recordatoris reals. |
| Inici del metge | W14: pacients assignats, registres pendents, accés als tractaments i estat dels avisos. Experiència professional diferenciada. |
| La meva salut | W6: últims valors, connexió, consentiment/monitoratge, metge assignat i historial; l'ECG original s'omet. |
| La meva medicació | W7: tractament, preses d'avui i pròximes; historial anterior si s'implementa S. |
| Registre, passos 1–4 | W8–W11: dades, medicació declarada, cita i resum/enviament; accés des del perfil i de Salut quan el registre encara no està validat. |
| Avisos | W12: alertes pròpies i recordatoris mèdics/medicació; sense missatges socials fictíciament operatius. |
| El meu perfil | W16: dades bàsiques, registre mèdic, consentiment i tancament de sessió. No es creen pantalles de preferències generals sense funcionalitat definida. |
| Àrea mèdica | W14: llistes de pacients, registres i alertes; cada fila obre el detall autoritzat. |
| Detall i revisió del pacient | Complement de W14: necessari per executar revisió, prescripcions, llindars, simulació i alertes; pot usar seccions/formularis de la mateixa pantalla. |
| Videoconsulta simulada | Complement de W10 i del flux P5/P7: estat i acció de completar dins del detall; no cal una pantalla audiovisual W4 operativa. |

Es manté la navegació comuna Inici / Avisos / El meu perfil. En context mèdic, tornar recupera l'àrea o pacient corresponent. No es perd un esborrany desat; cancel·lar un formulari no aplica canvis. Historials, edició i consentiment es poden integrar en aquestes pantalles. Interfície en català i comprovació visual en tauleta i mòbil, seguint els criteris d'`AGENTS.md`, sense afirmar certificació d'accessibilitat.

## 5. Requisits, acceptació i traçabilitat

Els identificadors són estables. Cada fila associa funcionalitat, origen i criteri d'acceptació (CA amb el mateix sufix). Tots els criteris incorporen les regles de la secció 3 i els permisos de la secció 2. I i S tenen el significat de la secció 2; una ampliació indicada com V1 no s'atribueix al document original.

| Requisit | Funcionalitat | Origen | Criteri d'acceptació verificable | Prioritat |
| --- | --- | --- | --- | --- |
| RF-M0-01 | Sessió i inici per rol | V1; W1/W16 | CA-M0-01: credencials de pacient/metge vàlides obren el seu inici; credencials incorrectes fallen; després de sortir, una nova petició protegida exigeix sessió. | I |
| RF-M0-02 | Aïllament i assignació | V1; P4 casos 11–12; P8 | CA-M0-02: amb dos metges i pacients de cadascun, accedir o escriure sobre un pacient aliè falla també amb URL/petició manipulada; les dades persisteixen intactes. | I |
| RF-M0-03 | Perfil bàsic | P4 cas 2; P5 CU2; P7; P8; W16 | CA-M0-03: editar i desar reapareix en una altra sessió; nom buit, telèfon invàlid, telèfon de metge absent o naixement futur fallen; telèfon de pacient absent és vàlid; cancel·lar manté els valors anteriors; rol/assignació no són editables. | I |
| RF-M0-04 | Sis entrades i estats buits | W1; V1 | CA-M0-04: Salut/Medicació/Activitats tenen flux funcional; les altres tres indiquen «Pròximament»; sense dades les pantalles mostren l'estat buit corresponent. | I |
| RF-M1-01 | Quatre passos i esborrany | P5 CU1; P6/P7; W8–W11 | CA-M1-01: desar dades parcials i tornar a entrar les recupera; avançar/resumir no aprova el registre ni activa monitoratge. | I |
| RF-M1-02 | Enviament i bloqueig | P5 CU1; W11; V1 | CA-M1-02: formulari complet amb visita futura passa a PENDING_REVIEW; sense visita o declaració requerida falla; el pacient ja no pot editar-lo i reenviar no el duplica. | I |
| RF-M1-03 | Revisió i proves | P4 casos 11–12; P5 CU1 alternatives; P7 | CA-M1-03: el metge corregeix dades i demana proves amb motiu; sense motiu falla; PENDING_TESTS només torna a revisió amb resultats; no permet validació directa. | I |
| RF-M1-04 | Visita simulada i aprovació | P5 CU1; P6/P7; P8; W10/W14 | CA-M1-04: completar explícitament la visita, revisar medicació i configurar llindars permet validar; si falta un prerequisit falla; VALIDATED no activa monitoratge sense acció del pacient. | I |
| RF-M1-05 | Actualització mèdica posterior | P2 història mèdica; V1 | CA-M1-05: el metge actualitza dades aprovades mantenint VALIDATED; la mateixa petició del pacient es denega; l'historial de mesures, preses i alertes no canvia. | I |
| RF-M2-01 | Consentiment i activació | P3a/P3b; P5 CU2; W6/W16; V1 | CA-M2-01: provar cada prerequisit absent impedeix activar; amb tots presents el pacient activa; desactivar, retirar consentiment o desconnectar bloqueja mesures/alertes noves i conserva les existents; recuperar consentiment/connexió exigeix reactivació explícita. | I |
| RF-M2-02 | Simulació cardíaca completa | P4 casos 7/10; P9; W6; V1 | CA-M2-02: amb monitoratge actiu el metge genera una mesura cardíaca normal i una fora de llindar; apareixen amb bpm i instant; la segona produeix les alertes definides. Un pacient no pot operar el simulador. | I |
| RF-M2-03 | Mesures vàlides i historial | P9; W6 | CA-M2-03: valor no finit, unitat incorrecta, instant futur o dispositiu aliè falla sense persistència; valors vàlids es recuperen ordenats, fins i tot després de retirar consentiment. | I |
| RF-M2-04 | Altres constants genèriques | P3a; P9; W6; V1 | CA-M2-04: temperatura, oxigen, passos i son es mostren amb les unitats definides; oxigen 101, passos fraccionaris o son superior a 1440 fallen; cada constant usa el seu interval. | S |
| RF-M3-01 | Revisió i prescripcions | P2; P5 CU1 alternativa 6a; P8; W9 | CA-M3-01: la medicació declarada no genera preses abans d'aprovar-la; el metge confirma tractament o absència; crea/modifica/retira prescripcions amb efecte visible per al pacient. | I |
| RF-M3-02 | Dosis i horaris | P2; W7/W9; extensió V1 | CA-M3-02: una dosi positiva amb dues hores diferents crea dues preses diàries; dosi zero, unitat buida, hora invàlida o repetida es rebutgen sense canvis. | I |
| RF-M3-03 | Marcar/desmarcar preses | W7; extensió V1 | CA-M3-03: una presa vençuda d'avui passa NOT_RECORDED → TAKEN → NOT_RECORDED; repetir cada acció no crea files lògiques noves; no s'admet una presa futura o aliena. | I |
| RF-M3-04 | Vigència i preservació | P2; extensió V1 respecte P8 | CA-M3-04: canviar dosi/horari o retirar a mig dia conserva les preses anteriors, incloses les no registrades, i afecta només les futures; les pròximes 24 hores inclouen el dia següent sense duplicats. | I |
| RF-M3-05 | Historial de dies anteriors | W7; extensió V1 | CA-M3-05: consultar un dia anterior mostra les dades vigents aleshores, incloses prescripcions retirades; no permet modificar-ne les preses. | S |
| RF-M4-01 | Política de llindars | P4 cas 10; P9; V1 | CA-M4-01: es desen interval, risc i destinataris del pacient; `minimum >= maximum`, unitat incorrecta o urgències amb risc no alt fallen; un altre pacient conserva la seva configuració. | I |
| RF-M4-02 | Generació mèdica i unicitat | P3b; P9; V1 | CA-M4-02: límits inclusius no alerten; fora d'interval genera una alerta mèdica del risc configurat; repetir l'esdeveniment no duplica res i canviar-ne el contingut falla; canviar llindars no reavalua l'historial. | I |
| RF-M4-03 | Avisos i revisió | P4 cas 15; W12/W14; V1 | CA-M4-03: el pacient consulta només avisos propis; el metge assignat passa PENDING → REVIEWED de forma idempotent; pacient/metge aliè no poden revisar. | I |
| RF-M4-04 | Cuidador i urgències simulats | P9; adaptació V1 | CA-M4-04: amb tres tipus configurats i risc alt, un esdeveniment fora d'interval genera tres alertes i les seves notificacions simulades; reenviar no les duplica; no hi ha comunicació externa. | S |
| RF-M4-05 | Clau mèdica de 24 hores | P9; adaptació V1 | CA-M4-05: la clau correcta és vàlida a l'emissió i just abans de 24 h; falla abans de l'emissió, exactament a 24 h, després i amb clau incorrecta; no hi ha accés extern. | S |
| RF-M5-01 | Llistes mèdiques | P4 casos 11/12/15; W14 | CA-M5-01: llistes i comptadors reflecteixen només pacients assignats i canvien després d'enviar/validar un registre o revisar una alerta; un metge sense pacients veu estat buit. | I |
| RF-M5-02 | Detall del pacient | W14; P5 CU1; extensió V1 | CA-M5-02: des del detall es pot completar M1–M4 amb els mateixos resultats i denegacions que els criteris anteriors; cap secció permet evitar els permisos o les precondicions. | I |

Els casos originals de P4 3–6, 8, 13–14, P5 CU3, l'activitat de grups P6 i W2–W5/W13/W15 queden fora d'abast. Les videoconsultes mèdiques són la simulació específica de M1, diferenciada de la funció general Videotrucades pendent. El cas P4 9 s'implementa només per al pacient, sense accés familiar.

**Demostració mínima verificable:** amb dades fictícies, un pacient desa i envia el registre; el metge assignat completa la visita simulada, prepara medicació/llindars i valida; el pacient consent i activa; el metge genera una mesura normal i una anòmala; el pacient veu l'avís i el metge el revisa; el pacient registra/desmarca una presa vençuda; retirar consentiment impedeix una altra mesura. Un segon metge/pacient permet provar l'aïllament.

La verificació ha de cobrir èxits, permisos, transicions prohibides, reintents, límits i preservació de l'historial. Els tests poden controlar l'hora per verificar cites, preses, retirada de consentiment i caducitat de claus. La cobertura del 80% és una orientació de l'equip, no un requisit del professor ni un substitut de proves significatives. Aquesta fase defineix criteris; encara no hi ha aplicació ni tests executables.

## 6. Decisions, adaptacions i qüestions pendents

Les decisions següents fixen les ambigüitats amb l'alternativa funcional senzilla i són revisables explícitament abans d'implementar-les:

| Decisió | Adaptació respecte als originals |
| --- | --- |
| D1 | Dos rols i comptes precreats; edició bàsica de perfil amb telèfon obligatori per al metge segons P8 i opcional per al pacient; assignació fixa pacient–metge. Se separa l'autenticació del «Registrar-se» mèdic de P5/P7. |
| D2 | Un registre vigent amb quatre estats i transicions explícites. El pacient només edita DRAFT; el metge incorpora resultats. P10 W11 envia i P5 aprova: són operacions diferents. |
| D3 | Visita simulada completable immediatament per a la demostració, sense respectar l'espera real fins a la cita. Les dates continuen sent dades persistents. |
| D4 | Un wearable per pacient, mesures escalars i activació explícita. S'admet un pacient sense constants actives abans de validar, adaptant la cardinalitat derivada 1..* de P9. S'omet ECG i s'acota el son a durada. |
| D5 | Prescripcions i preses explícites, amb vigència i historial immutable per a canvis de tractament, amplien la llista textual de medicaments de P8. Horaris diaris simples, edició de preses només avui i regles horàries de demostració. |
| D6 | Un interval/risc per pacient i constant; una alerta per tipus destinatari i esdeveniment. S'afegeixen identitat d'esdeveniment, estats i dades de l'emissió: el nom d'alerta de P9 no és suficient per identificar episodis repetits. |
| D7 | La clau de P9 es tracta com a valor temporal amb caducitat verificable; el tipus concret es decidirà en arquitectura. No s'implementa el portal extern ni s'atorga accés amb aquesta clau. |
| D8 | L'abast social/familiar original i els serveis reals s'ajornen; l'accessibilitat es revisa segons `AGENTS.md` i no es declara compliment íntegre de WCAG/RGPD. Les funcionalitats S no s'eleven automàticament a I. |

**Pendent acadèmic:** contrastar aquesta especificació amb l'enunciat/rúbrica de P11 quan estigui disponible, especialment l'abast mínim i els lliurables exigits. Les decisions V1 no poden presentar-se com a criteris acadèmics confirmats.

**Contradicció documental pendent:** les còpies de COM a `docs/` i `releases/` intercanvien Product Owner i Scrum Master entre Alfons i Héctor, tot i indicar la mateixa versió/data. Cal que l'equip determini la còpia de referència; no afecta les regles de negoci aquí definides. L'estimació original de 12 h no garanteix executar tot el conjunt I+S amb la qualitat acordada; les fases i la selecció efectiva de S es decidiran a `ROADMAP.md`.

Les decisions de persistència, estructura interna, migracions i mecanismes tècnics d'integritat queden per a `ARCHITECTURE.md`; no són decisions funcionals pendents ni autorització per començar la implementació.


## 7. Activitats i grups d'interès — ampliació autoritzada 05/12/2026

P5 CU3 (p. 5–6), P6 (p. 1), P8 i P10 W5 revisats també visualment.
Es conserva accés → cerca/filtres → llista → detall → inscripció persistent,
la cerca buida (4a) amb proposta de treure filtres i cancel·lar/netejar (5a).
Les recomanacions inicials són el catàleg real sense filtres: no hi ha recomanador.
El radi de P5 es substitueix per ampliar criteris, sense geolocalització; familiar
opcional i les jerarquies socials de P8 no s'implementen. W5 es concreta amb dues
pestanyes, agenda a la mateixa pantalla i detall imprescindible, sense xat.

| RF / CA | Comportament verificable |
| --- | --- |
| RF-A-01 / CA-A-01 | Cerca literal per nom/descripció, sense distingir majúscules amb accents; categoria combinable visible; cap resultat mostra ajuda per ampliar criteris i netejar permet tornar al catàleg. |
| RF-A-02 / CA-A-02 | Targetes completes amb icona, categoria, descripció i participants reals; detall amb activitats futures, alta gran i confirmació; només pacient autenticat. |
| RF-A-03 / CA-A-03 | Alta persisteix entre aplicacions; repetir-la conserva data i una sola parella pacient/grup. Els meus grups només inclou pertinences actives pròpies; buit amb accés a descobrir. |
| RF-A-04 / CA-A-04 | Baixa exigeix confirmació i CSRF; elimina activitats de la vista pròpia sense eliminar grup/activitats. Repetir baixa conserva data; reinscriure reactiva la parella. |
| RF-A-05 / CA-A-05 | Agenda > now ordenada per instant/id, nom, data/hora local, lloc i descripció. Només grups propis actius, sense inscripcions individuals ni escriptures en GET. |
| RF-A-06 / CA-A-06 | Inici resumeix la pròxima activitat amb enllaç al grup; Avisos agrega les futures amb la macro existent. Alta/baixa s'hi reflecteixen immediatament. Metges sense secció social. |
| RF-A-07 / CA-A-07 | Servei comprova rol/propietat en cada operació; cap identificador d'un altre pacient al formulari concedeix accés. FK, CHECK i unicitat també a SQLite; error fa rollback. |
| RF-A-08 / CA-A-08 | Set grups, catorze activitats futures inicials i pertinences d'exemple; seed repetit conserva totes les dades, dates i baixes. No renova activitats que ja hagin passat. |

Tot és fictici. Sense creació/administració de grups, inscripcions individuals,
capacitat/reserves, perfils públics, xat, contactes, videotrucades, IA, pagaments,
processos de fons ni canvis mèdics. Models i adaptacions a ARCHITECTURE.


## 8. Simplificació visual autoritzada — 05/12/2026

Inici conserva la capçalera i l'ordre de W1: salutació breu, sis targetes grans
amb icona/nom, tres enllaços complets i tres «Pròximament». Sense descripcions,
hero ni blocs previs. «El teu dia» va després: progrés/pendent/pròxima presa,
pròxima visita confirmada futura i pròxima activitat, només amb dades disponibles.
Les files enllacen a les pantalles completes; no reprodueixen la llista d'Avisos.

La resta de pantalles redueixen frases decoratives, títols i estats repetits;
es conserven etiquetes de formulari, ajudes útils, confirmacions, privacitat,
avisos de seguretat i dades mèdiques. Salut té una targeta de medicació plenament
clicable, amb el desplegable del tractament com a control separat. Cap canvi de
backend, permisos, models, regles o funcionalitats. No es declara certificació
WCAG; verificació responsive i funcional registrada a ROADMAP §10.8.

## 9. Revisió d'usabilitat P10 — 06/12/2026

- W1: barra inferior fixa a totes les amplades, amb espai reservat segons l'altura
  real i l'àrea segura del dispositiu. S'elimina «Espai personal» de la capçalera;
  la resta d'Inici es conserva.
- W6: graella de targetes amb icona/títol per a freqüència cardíaca, medicació,
  visita i registre. Rellotge compacte, plegat inicialment, amb mesures, historial,
  activació i consentiment existents. No s'incorporen les constants secundàries
  ni ECG dels originals; es respecta l'abast cardíac vigent.
- W7: estructura i preses conservades, amb pictograma de medicació. Noms inventats,
  dosis i horaris diversos a les dades noves; sense indicacions terapèutiques.
- W16: pacient en mode consulta; «Editar perfil» obre els mateixos camps i
  validacions. Error manté el formulari; desar retorna a consulta i cancel·lar
  descarta els canvis. Targetes de registre, Configuració, privacitat i sortida.
  No existien preferències generals implementades: Configuració dona accés al
  seguiment existent, sense crear ajustos nous. Metges mantenen el seu perfil,
  excepte l'eliminació de l'accés redundant a l'àrea mèdica.
- `/medical-record` accedeix directament als passos si DRAFT i a consulta si
  PENDING_REVIEW/PENDING_TESTS/VALIDATED. Cap reinici ni registre nou en GET;
  edició/enviament posteriors continuen sota les regles M1 existents.
- W14: mateix disseny i models. Quatre pacients addicionals (C–F), dos per metge:
  C/D validats amb tractaments i historial; E en revisió i F pendent de proves.
  Cada metge rep quatre peticions de visita i dues alertes pendents persistides.
  Les mostres noves tenen historial de consentiment fictici concedit i retirat;
  el seguiment actual queda aturat. Cap consentiment d'un compte existent canvia.
- Seed base i ampliació clínica són idempotents. Cada mostra nova es crea en una
  transacció; l'existència del compte impedeix reomplir tasques o tractaments,
  fins i tot si s'han retirat, revisat o modificat. No es renoven dates caducades.
  Els noms antics persistits es conserven, per no reescriure historial de preses.

Fonts: P10 W1/W6/W7/W14/W16, DCUS CU1/CU2 i seqüències P7; sense canvis als
originals, models, migracions, serveis de negoci ni dependències. Activitats,
grups i login es conserven, excepte la navegació global de les pàgines amb sessió.
Contactes, Missatges i Videotrucades continuen fora d'abast. Resultats a ROADMAP §10.9.

## 10. Contactes i Missatges — 06/12/2026

Fonts: P4 cas 5 (enviar missatges), xarxa personal de P8 i P10 W1/W2/W3.
Els originals no especifiquen consentiment social ni persistència del xat;
les decisions següents concreten l'encàrrec actual, sense modificar els originals.
W2 s'adapta als comptes de pacient existents: no s'inventen comptes de familiars
ni contactes sanitaris, categories, dades públiques o funcions de videotrucada.

| Criteri | Comportament verificable |
| --- | --- |
| CA-S-01 | Inici manté sis targetes completes: Contactes, Missatges, Salut, Medicació i Activitats actives, Videotrucades pendent. El resum existent mostra el nombre real de missatges no llegits quan n'hi ha. |
| CA-S-02 | Agenda pròpia amb nom, pictograma, codi i cerca literal per nom/codi amb accents. Detall amb data d'alta i accés al xat. Estats buits amb acció clara. |
| CA-S-03 | Cerca exacta per codi SeniorLife aleatori i estable, disponible a Contactes. No cerca per correu/telèfon ni publica un directori; només retorna nom i codi d'un altre pacient. Alta confirmada, sense duplicats ni autocontactes. |
| CA-S-04 | Cada alta afecta només l'agenda pròpia. Calen dues altes recíproques per iniciar/enviar missatges. Baixa confirmada i idempotent; es conserva com a baixa perquè el seed no la desfaci. No dona permisos clínics. |
| CA-S-05 | Una conversa per parella, accessible només als dos pacients participants. Llista amb nom/pictograma, últim text, data i recompte no llegit. Nova conversa des de Contactes o Missatges. |
| CA-S-06 | Text de 1–2000 caràcters, sense missatges buits ni NUL; multilinea i Unicode conservats. Escapat HTML. Historial ordenat per instant i id; enviats/rebuts diferenciats i lectura visible. Reenviar el mateix formulari no duplica el missatge. |
| CA-S-07 | GET no modifica lectures. POST amb CSRF marca només missatges rebuts fins a l'últim id mostrat; no marca els arribats després del snapshot ni reescriu lectures anteriors. |
| CA-S-08 | HTML actualitzat cada 15 segons en pestanya visible; es conserva l'esborrany i el focus. Botó Actualitzar i lectura manual sense JS. Errors de xarxa comprensibles. No hi ha infraestructura en temps real. |
| CA-S-09 | Baixa conserva converses/historial per als participants i n'impedeix nous enviaments als dos costats. Tornar a afegir recupera la mateixa conversa si hi ha reciprocitat. |
| CA-S-10 | Rols, propietat, participació i reciprocitat es revaliden al servei amb identitat persistent. Recursos aliens/inexistents: 404 equivalent; rol mèdic: 403. Identitats injectades al POST es rebutgen. CSRF, FK, CHECK, unicitat i transaccions. |
| CA-S-11 | Migració incremental sobre bases noves/existents, sense canviar columnes ni files mèdiques anteriors. Seed social additiu després del seed clínic: sis pacients reutilitzats, 18 contactes, nou converses i 27 missatges inicials; no refà baixes, textos ni lectures. |
| CA-S-12 | Paleta, components, català i navegació fixa conservats. Escriptori/tablet amb llista lateral; mòbil amb selector plegable. Controls grans, focus visible, teclat i text ampliat verificats. |

Només missatgeria individual entre pacients, independent de l'estat del registre
mèdic. Sense grups de xat, adjunts, veu, trucades, push, serveis externs ni
dependències noves. Arquitectura i adaptacions a ARCHITECTURE; evidència a ROADMAP.

# SeniorLife: normes de desenvolupament

**Autorització vigent del 06/12/2026:** completar Contactes i Missatges entre
pacients, persistència, integració i verificació completa segons SPEC §10.
Substitueix les exclusions antigues d'aquests dos mòduls i els límits de subfase.
Videotrucades segueix «Pròximament». Sense commits/push ni altres ampliacions.

**Simplificació visual autoritzada el 05/12/2026:** Inici mostra salutació breu,
sis targetes sense descripcions i després un resum compacte. Revisió de textos i
presentació de pacient/metge, sense backend, models, regles ni funcionalitats noves.
Mateixa identitat visual; tres amplades, regressió completa i demo única al port
5000. Sense commits/push; pendent de revisió humana d'aquests ajustos.

**Distribució autoritzada el 05/12/2026:** revisió humana d'Activitats satisfactòria;
desenvolupament funcional tancat provisionalment. Només comprovació de distribució
amb entorn/base nous, higiene de Git i README breu. No és l'auditoria final.
Mantén la demo actual al port 5000; commit i push requereixen confirmació posterior.

**Excepció explícitament autoritzada el 05/12/2026:** després de fase 4,
implementar Activitats i grups d'interès (cerca, detall, pertinença i agenda),
amb integració de dades reals a Inici/Avisos. Aquesta autorització substitueix
només les exclusions antigues d'Activitats/grups i el límit de fase inicial.
Contactes, Missatges i Videotrucades continuen amb «Pròximament». Sense altres
ampliacions, auditoria final, commits ni push; resultat pendent de revisió humana.

## Context i fonts

- Projecte universitari d'Enginyeria del Programari (UAB), equip Gonzalo&Co. Lliurament de P11: 18/12/2026. És un prototip funcional, no una aplicació de producció; prioritza qualitat, simplicitat, coherència i testabilitat.
- Consulta `README.md` i els originals de `docs/00-commitment/` a `docs/05-disseny-ui/`, especialment requisits, DCUS, activitats, seqüències, UML P8/P9 i wireframes P10. Actualment no existeix `docs/original/`. Inspecciona també les imatges; no et limitis al text dels PDF.
- No modifiquis els originals ni les còpies de `releases/`. Informa de fonts absents o il·legibles, contradiccions i ambigüitats; no les resolguis silenciosament. Les instruccions explícites vigents de l'usuari delimiten l'abast autoritzat.
- Quan existeixin, consulta `SPEC.md` per a requisits i criteris d'acceptació, `ARCHITECTURE.md` per a estructura, contractes i decisions tècniques, i `ROADMAP.md` per a fases i comprovacions. Mantén-hi la traçabilitat amb els originals i documenta desviacions o extensions dels UML; evita duplicar-ne el contingut aquí.

## Abast autoritzat de la V1

- Implementa exclusivament l'àrea mèdica i de salut: M0 core, autenticació i perfil; M1 registre mèdic, formulari, visita i validació; M2 monitoratge, wearables simulats i mesures vitals; M3 medicació, prescripcions i preses; M4 alertes, llindars i notificacions; M5 gestió mèdica dels pacients.
- Dos rols inicials: pacient i metge, amb comptes de demostració precreats.
- Conserva les sis entrades d'inici de P10: Salut i Medicació actives; Contactes, Missatges, Videotrucades i Activitats amb «Pròximament». Seguiment familiar, grups d'interès i altres funcions alienes a l'àrea mèdica queden fora de V1.
- Simula les videoconsultes mèdiques, els wearables i les notificacions externes. La persistència, els canvis d'estat, la validació, els permisos i la generació d'alertes han de funcionar realment. Identifica les simulacions a la interfície.
- Utilitza només dades fictícies. No connectis dispositius mèdics ni serveis d'emergència reals. No ampliïs l'abast sense autorització.

## Stack i arquitectura

- Python 3.13, Flask, Jinja2, HTML5, CSS3, JavaScript vanilla, Bootstrap 5, CSS personalitzat i Lucide Icons.
- SQLite amb Flask-SQLAlchemy i Flask-Migrate; Flask-Login; Flask-WTF amb protecció CSRF; Pytest, pytest-cov i Ruff. Entorn `venv` amb `pip`; Git i GitHub.
- No utilitzis React, Vue, Angular, microserveis, Redis, Celery ni una API REST independent. Evita dependències innecessàries. Docker i GitHub Actions són ampliacions opcionals.
- Monòlit modular MVC amb Application Factory i controladors organitzats en Blueprints. Separa models/persistència, controladors, serveis de negoci, interfícies/contractes, formularis/validacions, vistes Jinja2, simuladors i tests.
- La lògica de negoci correspon als serveis. Utilitza Factory per crear els tipus d'alerta i Strategy per als mecanismes de notificació quan s'implementin aquests mòduls. No introdueixis patrons artificials ni abstraccions innecessàries.

## Codi, integritat i seguretat

- Noms de fitxers, classes, variables i funcions en anglès; interfície i documentació acadèmica en català. Escriu codi llegible, modular i sense duplicacions; afegeix type hints quan aportin valor.
- Documenta contractes, precondicions i postcondicions de les operacions principals. Aplica les cardinalitats i restriccions UML pertinents a l'abast, inclosos `minimum < maximum` i la correspondència entre valors i unitats de les mesures. Explicita qualsevol adaptació del model abans d'implementar-la.
- Valida les dades al servidor i comprova els permisos al backend, inclòs l'accés a les dades de cada pacient. Emmagatzema contrasenyes amb hash i protegeix les operacions que modifiquen estat amb CSRF.
- No activis el monitoratge sense registre mèdic validat i consentiment corresponent. No confonguis l'enviament del formulari pel pacient amb l'aprovació mèdica.
- No incorporis secrets, dades personals reals ni bases de dades locals al repositori.

## Interfície

- SeniorLife acompanya la vida quotidiana de les persones grans. L'àrea del pacient ha de ser propera i molt senzilla: «El teu dia», recordatoris reals i preses de medicació. El registre de quatre passos és inicial; un cop validat, queda al perfil o com a consulta secundària de Salut. Presenta estats amb llenguatge natural, sense enumeracions ni configuració clínica.
- L'àrea professional del metge té navegació pròpia centrada en pacients assignats, registres pendents, tractaments i avisos. La configuració tècnica del monitoratge futur correspon al metge; el pacient en tindrà una consulta senzilla. Conserva models, contractes i regles de negoci sense traslladar-ne tota la complexitat a la UI del pacient.
- Activitats i la branca social continuen fora d'aquesta iteració; són ampliacions prioritàries després del nucli, amb autorització posterior. Les funcions pendents indiquen «Pròximament»; mai inventis recordatoris, cites o activitats operatives.
- Respecta l'estructura i la navegació dels wireframes P10, amb disseny tablet-first i responsive, mode clar, tipografia del sistema i interfície íntegrament en català.
- Paleta: principal `#246B5B`, secundari `#E0F0E9`, fons `#F7FAF9`, text `#263B40`, alertes `#B84040`.
- Text general de 18–20 px, botons d'almenys 48 px d'altura, bon contrast, focus visible i icones sempre amb text. Mantén la navegació senzilla i consistent i mostra confirmacions i errors comprensibles.
- No afirmis compliment íntegre de WCAG o RGPD sense verificació específica.

## Treball i verificació

- Treballa incrementalment i mantén una versió executable al final de cada fase d'implementació. Desenvolupa tests unitaris i d'integració durant cada fase, amb bases de dades aïllades.
- Mantén només un servidor local de SeniorLife obert per a la revisió humana. Abans de canviar de demo, identifica i atura els servidors anteriors del projecte, conserva les seves bases de dades i comunica una única URL de revisió.
- Al README, limita la demo a instruccions molt breus d'arrencada en un dispositiu nou i credencials d'exemple. No hi afegeixis rutes personals, estats dels servidors locals, guions de revisió ni ordres/resultats de proves; comunica aquests detalls al xat.
- Verifica especialment els permisos entre rols i pacients, les validacions, els canvis d'estat, el bloqueig del monitoratge sense requisits previs i la generació d'alertes. No modifiquis ni eliminis tests només perquè passin.
- Executa Pytest amb cobertura i les comprovacions de Ruff abans de donar una fase d'implementació per completada; revisa també les pantalles afectades. Informa dels resultats, les limitacions i les comprovacions no executades. No inventis llindars de cobertura ni ordres de projecte encara inexistents.
- No facis commits, push ni modificacions destructives sense autorització explícita, encara que el README descrigui pushes directes a `main`. Preserva els canvis de l'usuari i limita cada iteració a la tasca autoritzada.

## Límit de la fase inicial

La fase inicial acaba amb la inspecció, aquest `AGENTS.md` i el resum de l'anàlisi. No generis codi de l'aplicació, no instal·lis dependències i no creïs encara `SPEC.md`, `ARCHITECTURE.md` ni `ROADMAP.md`. Espera una nova instrucció per iniciar les iteracions següents.

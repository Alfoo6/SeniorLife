# SeniorLife

## Nota per al professorat

La documentació de les entregues està organitzada per preguntes a `docs/`:

| Entrega / preguntes | Ubicació |
| --- | --- |
| Document de la primera entrega | [Proposta de servei i compromís d’entrega](<releases/Proposta_de_Servei_i_Compromís_de_Entrega_Gonzalo&Co.pdf>) |
| P1–P3 | [Requisits, conflictes i dependències](docs/01-requisits/) |
| P4–P5 | [Casos d’ús, diagrames i DCUS](docs/02-casos-us/) |
| P6–P7 | [Diagrames d’activitat i de seqüència](docs/03-diagrames-dinamics/) |
| P8–P9 | [Models de domini](docs/04-model-domini/) |
| P10 | [Wireframes](docs/05-disseny-ui/) |
| P11 · Prototip funcional | [Codi de l’aplicació](src/app/) i [tests](tests/) |

Prototip universitari d’Enginyeria del Programari · UAB · Gonzalo & Co.
Acompanyament quotidià: salut, medicació, visites, seguiment cardíac simulat i grups amb activitats.

## Iniciar la demo

Requisits: Python 3.13 amb pip i Internet per instal·lar les dependències.
Descarrega i descomprimeix el ZIP del repositori (o clona'l). Des de la carpeta del projecte, en PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.run_medication_demo
```

Obre [http://127.0.0.1:5000](http://127.0.0.1:5000). Les migracions i les dades fictícies es preparen automàticament i es conserven en reiniciar.

En Linux/macOS, crea l'entorn amb `python3.13` i substitueix `.\.venv\Scripts\python.exe` per `.venv/bin/python`.

Pacients: `pacient.a@example.test` i `pacient.b@example.test`.
Metges: `metge.a@example.test` i `metge.b@example.test`.
Contrasenya comuna: `SeniorLifeDemo!13`. A permet provar el registre inicial; B ja té tractament aprovat. Totes les dades són fictícies.

Pacients addicionals: `pacient.c@example.test` i `pacient.d@example.test` amb tractaments variats; `pacient.e@example.test` i `pacient.f@example.test` pendents de revisió. Mateixa contrasenya.

# Guidelines di progetto

> Bozza iniziale. Questo documento è il contesto che viene dato sia agli studenti sia agli agenti AI: se una regola non è scritta qui, l'agente non la conosce.

## 1. Lingua

| Cosa | Lingua |
|---|---|
| Documentazione (`doc/`, `openspec/`, README, messaggi di commit) | **Italiano** |
| Tutto ciò che sta in `src/` (nomi, commenti, docstring, messaggi di errore, test) | **Inglese**, senza eccezioni |

I termini di dominio hanno un nome inglese unico, usato ovunque nel codice. In `doc/` si cita il termine inglese tra apici la prima volta (es. partecipante, `Participant`).

## 2. Principi per il codice

1. **Design pattern appropriati, nessuna scorciatoia "perché il progetto è piccolo".** Se il problema richiede una separazione (es. dominio / persistenza), la separazione si fa.
2. **Pulito, semplice, asciutto.** Solo la logica base richiesta dalle specifiche. Niente funzionalità speculative.
3. **Edge case solo se documentati** nella spec o in `doc/`. Un edge case gestito nel codice deve poter essere ricondotto a un requisito scritto.
4. **Il codice è materiale di studio.** Preferire la soluzione più leggibile a quella più compatta o "furba".
5. **Commenti concisi ma chiari:** spiegano il *perché* e le invarianti, non ripetono il *cosa*. Ogni modulo e ogni classe pubblica ha una docstring di una o due righe.
6. **Type hints ovunque** nel backend.

## 3. Architettura

Architettura a strati; le dipendenze vanno solo verso il basso.

```mermaid
flowchart TD
    API["api: FastAPI (HTTP in/out)"] --> SVC["services: casi d'uso"]
    SVC --> DOM["domain: entità, regole, estrazione"]
    SVC --> REPO["repositories: interfaccia (port)"]
    ADP["adapters: in-memory / SQLAlchemy"] -.implementa.-> REPO
```

- **domain**: Python puro, nessuna dipendenza da framework, HTTP o database. Contiene entità, stato del gioco e algoritmo di estrazione. È la parte che si implementa e testa a mano.
- **services**: orchestrano i casi d'uso (iscrizione, apertura/chiusura, estrazione, rimozione) usando dominio e repository.
- **repositories**: solo interfacce (*port*) definite con `Protocol`/ABC.
- **adapters**: implementazioni concrete delle interfacce. Parte con `InMemory*`; l'adapter SQLAlchemy/SQLite deve poterlo sostituire **cambiando solo la composizione delle dipendenze**, senza toccare services, domain o api.
- **api**: traduce HTTP ⇄ chiamate ai services. **Non contiene regole di business.** Le dipendenze si iniettano con `Depends` di FastAPI.
- **Pattern attesi:** Repository + Adapter (persistenza), Dependency Injection (composizione), Service layer (casi d'uso), Strategy (scelta del destinatario nell'estrazione). Ogni altro pattern va motivato.

Il disegno architetturale completo è in Excalidraw (`doc/diagrams/*.excalidraw`, con export `.svg` committato accanto). Mermaid si usa **solo** per piccoli diagrammi esplicativi inline nei documenti markdown (stati, sequenze brevi).

## 4. Struttura del repository

```
doc/                  documentazione in italiano (requisiti, dominio, guidelines, diagrammi)
openspec/             specifiche SDD in italiano
src/
  backend/            Python + FastAPI
    app/
      domain/
      services/
      repositories/
      adapters/
      api/
    tests/
  frontend/           React (parte secondaria del workshop)
docker-compose.yml    ambiente di sviluppo
```

## 5. Stack e ambiente

- **Backend:** Python 3.12, FastAPI, pytest. Gestione di dipendenze e ambiente con **uv** (`pyproject.toml` + `uv.lock`), non con pip. Persistenza iniziale in memoria; SQLAlchemy 2.x (SQLite) come adapter sostituibile.
- **Frontend:** React (Vite), minimale.
- **Ambiente di sviluppo: Docker.** Gli studenti devono essere operativi con un solo comando (`docker compose up`), senza installare Python o Node in locale. Test eseguibili con `docker compose run --rm backend pytest`.
- **Admin:** utente hardcoded, credenziali da variabili d'ambiente con default documentato per lo sviluppo.

## 6. Test

- `pytest`. Ogni regola di dominio e ogni invariante ha almeno un test.
- I test del dominio non usano HTTP né database.
- Un test per ogni bug corretto (scritto prima della correzione).
- La copertura (`pytest --cov=app --cov-report=term-missing`, con pytest-cov) mostra le righe che nessun test esegue; non dice se i test verificano qualcosa: una copertura del 100% non garantisce test buoni.
- Nome dei test descrittivo: `test_<comportamento>_when_<condizione>`.

## 7. Flusso di lavoro con OpenSpec e agenti AI

- **Prima delle spec, la documentazione.** Prima di generare qualsiasi spec OpenSpec bisogna descrivere in `doc/` gli use case (requisiti, attori, regole di business) e le scelte architetturali (dominio, stack, struttura). Serve a scopo didattico e dà all'agente il contesto necessario per scrivere spec corrette: l'agente legge `doc/` e non deve inventare ciò che non è scritto.
- Ogni funzionalità parte poi da una change OpenSpec (proposal → spec → tasks → apply → verify → archive).
- Le spec sono scritte in italiano; il codice che ne deriva è in inglese (§1).
- Il codice generato dall'agente va **letto e compreso** prima del commit: nessun commit di codice che non si sappia spiegare.
- Un commit per passo logico, messaggio in italiano in stile *conventional commits* (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).

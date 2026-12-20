# Guidelines di progetto

> Bozza iniziale. Questo documento è il contesto che viene dato sia agli studenti sia agli agenti AI: se una regola non è scritta qui, l'agente non la conosce.

## 1. Lingua

| Cosa | Lingua |
|---|---|
| Documentazione (`doc/`, `openspec/`, README, messaggi di commit) | **Italiano** |
| Tutto ciò che sta in `src/` (nomi, commenti, docstring, messaggi di errore, test) | **Inglese**, senza eccezioni |
| Contratto API in `api/` (`openapi.yaml`: nomi, `description`, esempi) | **Inglese**: da esso si genera codice (§5) |
| Testi mostrati all'utente nell'interfaccia | **Italiano**, raccolti **solo** in `src/frontend/src/texts.ts`: è l'unica eccezione alla regola di `src/`; i componenti li importano da lì |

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
api/
  openapi.yaml        contratto HTTP (fonte di verità dell'API), in inglese
doc/                  documentazione in italiano (requisiti, dominio, guidelines, diagrammi)
  design/             design dell'interfaccia: sorgente Penpot + export PNG per schermata
openspec/             specifiche SDD in italiano
src/
  backend/            Python + FastAPI
    app/
      domain/
      services/
      repositories/
      adapters/
      api/            router FastAPI scritti a mano, che seguono il contratto
        generated/    modelli Pydantic generati da api/openapi.yaml (non si modificano a mano)
    tests/
  frontend/           React + TypeScript (parte secondaria del workshop)
    src/api/generated/  client generato da api/openapi.yaml (non si modifica a mano)
docker-compose.yml    ambiente di sviluppo
```

## 5. Stack e ambiente

- **Backend:** Python 3.12, FastAPI, pytest. Gestione di dipendenze e ambiente con **uv** (`pyproject.toml` + `uv.lock`), non con pip. Persistenza iniziale in memoria; SQLAlchemy 2.x (SQLite) come adapter sostituibile.
- **Frontend:** React (Vite) + TypeScript, minimale, solo mobile. React Router per il routing delle pagine; nessuna libreria per la gestione dello stato (stato locale dei componenti).
- **API-first con openapi-generator.** Il contratto `api/openapi.yaml` si scrive prima del codice; da esso [openapi-generator](https://openapi-generator.tech) genera:
  - backend (generatore `python-fastapi`): **solo i modelli Pydantic** di richieste e risposte. Router, cookie e codici di stato si scrivono a mano in FastAPI, in `app/api/` fuori da `generated/`, seguendo il contratto e chiamando i service; un test verifica che percorsi, metodi e codici di stato dell'applicazione siano quelli del contratto. Motivo: i router generati non passano all'implementazione il valore dei cookie, e per ottenerlo andrebbero personalizzati i template del generatore (spike della change `http-api`). Rigenerare non tocca il codice scritto a mano.
  - frontend (generatore `typescript-fetch`): client TypeScript con il `fetch` nativo.
  
  Il codice generato **si committa**, così `docker compose up` resta un solo comando e gli studenti possono leggerlo. Si rigenera con l'immagine Docker `openapitools/openapi-generator-cli`, senza installare nulla in locale.
- **Design dell'interfaccia:** Penpot self-hosted, avviato con un compose separato (`docker-compose.penpot.yml`) insieme al suo server MCP, che permette all'agente di disegnare nel file aperto nel browser. Versioni di Penpot e MCP fissate e allineate. In `doc/design/` stanno il brief di design (`brief.md`, le indicazioni visive date all'agente), il file sorgente `.penpot` e un export PNG per schermata, come i diagrammi Excalidraw (§3). Il file nel repository è la fonte di verità: i dati dei container Penpot sono usa e getta, e si riparte importando il `.penpot`.
- **Ambiente di sviluppo: Docker.** Gli studenti devono essere operativi con un solo comando (`docker compose up`), senza installare Python in locale. Test eseguibili con `docker compose run --rm backend pytest`.
- **Node sull'host.** Node.js, ultima LTS, è un requisito dell'host: serve per gli strumenti (OpenSpec, server MCP di Penpot) e per sviluppare il frontend anche fuori da Docker (il backend resta sempre in Docker). Per evitare differenze tra i due modi di eseguire il frontend: **una sola versione** di Node, dichiarata in `.nvmrc`, nell'immagine del `Dockerfile` del frontend e in `engines` di `package.json`; `package-lock.json` committato e installazione con `npm ci`; il proxy di Vite verso il backend legge l'indirizzo da una variabile d'ambiente (sull'host `localhost`, in Docker il nome del servizio).
- **Admin:** utente hardcoded, credenziali da variabili d'ambiente (`ADMIN_USERNAME`, `ADMIN_PASSWORD`, `ADMIN_SALT`) con default documentato per lo sviluppo.

## 6. Test

- `pytest`. Ogni regola di dominio e ogni invariante ha almeno un test.
- I test del dominio non usano HTTP né database.
- Un test per ogni bug corretto (scritto prima della correzione).
- Nome dei test descrittivo: `test_<comportamento>_when_<condizione>`.
- **Frontend:** Vitest + Testing Library. Gli scenari delle spec dell'interfaccia diventano test dei componenti, con il client API sostituito da uno finto (nessun backend necessario). Nomi dei test descrittivi, in inglese, sul modello `shows <cosa> when <condizione>`.

## 7. Flusso di lavoro con OpenSpec e agenti AI

- **Prima delle spec, la documentazione.** Prima di generare qualsiasi spec OpenSpec bisogna descrivere in `doc/` gli use case (requisiti, attori, regole di business) e le scelte architetturali (dominio, stack, struttura). Serve a scopo didattico e dà all'agente il contesto necessario per scrivere spec corrette: l'agente legge `doc/` e non deve inventare ciò che non è scritto.
- Ogni funzionalità parte poi da una change OpenSpec (proposal → spec → tasks → apply → verify → archive).
- **API-first.** Per l'API HTTP l'ordine è: contratto `api/openapi.yaml` → **revisione umana del contratto** (l'agente si ferma finché non è approvato) → generazione dei modelli del backend → implementazione e test del backend → generazione del client frontend → design e implementazione dell'interfaccia. Una modifica all'API parte sempre dal contratto, mai dal codice.
- **Design prima del frontend.** Il design parte dalle spec (cosa mostra ogni schermata) e da `doc/design/brief.md` (indicazioni visive). Due passi sono umani e l'agente si ferma finché non sono completati:
  1. **preparazione di Penpot:** una persona crea l'account e il file, carica il plugin MCP e lo connette (il tab del browser deve restare aperto mentre l'agente disegna);
  2. **revisione del designer:** dopo la prima versione generata dall'agente, il designer modifica il design in Penpot, scarica il file `.penpot` e ri-esporta i PNG in `doc/design/`.
  
  Il codice React si scrive solo a partire dal design approvato.
- Le spec sono scritte in italiano; il codice che ne deriva è in inglese (§1).
- Il codice generato dall'agente va **letto e compreso** prima del commit: nessun commit di codice che non si sappia spiegare.
- Un commit per passo logico, messaggio in italiano in stile *conventional commits* (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).

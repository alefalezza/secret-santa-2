# Secret Santa

Progetto didattico del corso di ingegneria del software: un'applicazione web (Python/FastAPI + React) per il gioco del Secret Santa.

## Requisiti

- **Docker** (con Docker Compose): esegue l'applicazione e i test. Python non va installato: il backend gira solo in Docker.
- **Node.js**, ultima versione LTS (quella indicata in `.nvmrc`): serve per gli strumenti (OpenSpec, server MCP di Penpot) e per sviluppare il frontend anche fuori da Docker.

## Avvio

```bash
docker compose up --build
```

| Servizio | Indirizzo |
|---|---|
| Frontend (React) | http://localhost:5173 |
| Backend (FastAPI) | http://localhost:8000 |
| Documentazione interattiva dell'API | http://localhost:8000/docs |

Il codice è montato nei container: modificando i file in `src/` l'applicazione si ricarica da sola.

Per fermare tutto: `Ctrl+C`, poi `docker compose down`.

## Test

```bash
docker compose run --rm backend pytest      # backend
docker compose run --rm frontend npm test   # frontend (Vitest)
```

I test del frontend si eseguono anche sull'host, da `src/frontend` (vedi "Frontend sull'host"): `npm test` per i test, `npm run typecheck` per il controllo dei tipi TypeScript.

## API: il contratto viene prima del codice

L'API HTTP è descritta dal contratto [`api/openapi.yaml`](api/openapi.yaml), la sua fonte di verità. **Una modifica all'API parte sempre dal contratto, mai dal codice**: si aggiorna `api/openapi.yaml`, si rigenera il codice e poi si adeguano router e test.

Dal contratto si generano, con un solo comando, i modelli Pydantic del backend in `src/backend/app/api/generated/` e il client TypeScript del frontend in `src/frontend/src/api/generated/` (non si modificano a mano). Per rigenerarli:

```bash
docker compose run --rm openapi-generator
```

I router FastAPI in `src/backend/app/api/` sono scritti a mano; il test `tests/api/test_contract.py` verifica che percorsi, metodi e codici di stato siano quelli del contratto.

## Frontend sull'host

Il frontend si può eseguire anche fuori da Docker, con Node installato sull'host; il backend resta in Docker. La versione di Node è quella di `.nvmrc`, la stessa dell'immagine Docker.

```bash
docker compose up -d backend    # il backend, in Docker
cd src/frontend
nvm use                         # passa alla versione di .nvmrc (con nvm installato)
npm ci                          # installa esattamente le versioni di package-lock.json
npm run dev                     # http://localhost:5173
```

Il dev server inoltra le richieste `/api` al backend indicato dalla variabile d'ambiente `BACKEND_URL`, che sull'host vale `http://localhost:8000` se non è impostata (in Docker vale `http://backend:8000`, vedi `docker-compose.yml`). Prima di `npm run dev`, fermare il frontend in Docker (`docker compose stop frontend`): usa la stessa porta.

## Design con Penpot e MCP

Il design dell'interfaccia si fa in [Penpot](https://penpot.app) self-hosted, avviato con un compose separato insieme al suo server MCP, che permette all'agente di disegnare nel file aperto nel browser. Serve solo durante la fase di design: `docker compose up` dell'applicazione non lo avvia. Penpot è pesante (otto container, qualche GB di RAM).

### Avvio e arresto

```bash
docker compose -f docker-compose.penpot.yml up -d     # avvia Penpot e il server MCP
docker compose -f docker-compose.penpot.yml down      # li ferma (i dati restano nei volumi)
```

| Servizio | Indirizzo |
|---|---|
| Penpot | http://localhost:9001 |
| Manifest del plugin MCP | http://localhost:4400/manifest.json |
| Endpoint MCP per l'agente | http://localhost:4401/mcp |

Al primo avvio il server MCP installa le sue dipendenze: il manifest risponde dopo qualche minuto (`docker compose -f docker-compose.penpot.yml logs -f penpot-mcp` per seguirlo). Il server MCP è già registrato per Claude Code in `.mcp.json`; alla prima sessione nel progetto Claude Code chiede di approvarlo.

### Preparazione del file

1. Aprire http://localhost:9001 e creare un account (nessuna email di verifica).
2. Creare un file vuoto chiamato "Secret Santa" e aprirlo.
3. Dal menu principale del file aprire **Plugins**, inserire `http://localhost:4400/manifest.json` e installare il plugin.
4. Aprire il plugin e premere **Connect to MCP server**: lo stato passa da "Not connected" a "Connected".
5. **Lasciare aperti il tab e il pannello del plugin** mentre l'agente lavora: chiudendo il pannello si chiude la connessione, e un tab sospeso dal browser blocca l'agente. Usare Firefox, oppure Chrome aggiungendo `localhost:9001` in *Impostazioni → Prestazioni → Mantieni sempre attivi questi siti*; se Chrome chiede il permesso di accedere alla rete locale, concederlo.

### Il file nel repository

Il file di riferimento è `doc/design/secret-santa.penpot`: i dati dei container sono usa e getta. Per salvarlo, dal menu principale del file: **File → Scarica file Penpot (.penpot)**, e sostituire `doc/design/secret-santa.penpot`.

Se i volumi sono stati cancellati (`docker compose -f docker-compose.penpot.yml down -v`), dopo aver creato di nuovo l'account si importa il file: nella dashboard, menu **⋯** di *Bozze* → **Importa file Penpot**, scegliendo `doc/design/secret-santa.penpot`.

## Dipendenze Python (uv)

Il backend usa [uv](https://docs.astral.sh/uv/) al posto di pip: le dipendenze sono in `src/backend/pyproject.toml` e le versioni esatte in `src/backend/uv.lock`. Si eseguono i comandi dentro il container:

```bash
docker compose run --rm backend uv add <pacchetto>               # aggiunge una dipendenza
docker compose run --rm backend uv add --dev <pacchetto>         # aggiunge una dipendenza di sviluppo
docker compose build backend                                      # ricostruisce l'immagine con le nuove dipendenze
```

## Dove trovare le cose

- `doc/`: requisiti, dominio e linee guida (**da leggere prima di scrivere codice**)
- `src/backend/`: backend Python (struttura a strati descritta in `doc/guidelines.md`)
- `src/frontend/`: frontend React
- `openspec/`: specifiche del progetto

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
docker compose run --rm backend pytest
```

## API: il contratto viene prima del codice

L'API HTTP è descritta dal contratto [`api/openapi.yaml`](api/openapi.yaml), la sua fonte di verità. **Una modifica all'API parte sempre dal contratto, mai dal codice**: si aggiorna `api/openapi.yaml`, si rigenera il codice e poi si adeguano router e test.

Dal contratto si generano i modelli Pydantic del backend, in `src/backend/app/api/generated/` (non si modificano a mano). Per rigenerarli:

```bash
docker compose run --rm openapi-generator
```

I router FastAPI in `src/backend/app/api/` sono scritti a mano; il test `tests/api/test_contract.py` verifica che percorsi, metodi e codici di stato siano quelli del contratto.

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

# Secret Santa

Progetto didattico del corso di ingegneria del software: un'applicazione web (Python/FastAPI + React) per il gioco del Secret Santa.

## Requisiti

Solo **Docker** (con Docker Compose). Non serve installare Python o Node.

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

Con la copertura del codice (righe non eseguite da nessun test):

```bash
docker compose run --rm backend pytest --cov=app --cov-report=term-missing
```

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

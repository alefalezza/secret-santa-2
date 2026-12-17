# Proposal

## Why

Il `GameService` (change `game-service`) esegue tutti i casi d'uso, ma l'applicazione espone solo `GET /health`: il frontend non ha nulla da chiamare. Questa change porta i casi d'uso su HTTP seguendo l'approccio **API-first** deciso in `doc/guidelines.md` §5 e §7: prima il contratto, approvato da un umano, poi il codice generato da esso. Il contratto è anche il prerequisito della change successiva sull'interfaccia, che ne genererà il client TypeScript.

## What Changes

- Nuovo contratto **`api/openapi.yaml`** (in inglese, `doc/guidelines.md` §1): gli endpoint del riassunto in `doc/dominio.md` §4 ("API HTTP"), compreso `GET /health` già esistente, con schemi di richiesta e risposta, cookie e codici di errore. È il primo passo della change: l'agente si ferma finché il contratto non è **approvato da un umano**.
- Stub del backend **generati** da `api/openapi.yaml` con openapi-generator (generatore `python-fastapi`, immagine Docker `openapitools/openapi-generator-cli`) in `src/backend/app/api/generated/` e committati: router e classi base astratte, da non modificare a mano.
- **Implementazioni scritte a mano** delle classi base in `src/backend/app/api/`: traducono HTTP in chiamate al `GameService`, senza regole di business (`doc/guidelines.md` §3).
- **Identificazione del partecipante con cookie**: il cookie contiene il codice personale, è `HttpOnly` e `SameSite=Lax`, e viene impostato all'iscrizione (UC1) e all'accesso con il codice (UC8) (requisiti §6, `doc/dominio.md` §4).
- **Accesso admin**: login con credenziali da variabili d'ambiente; il cookie admin contiene l'HMAC della password con il salt `ADMIN_SALT`, verificato a ogni richiesta admin con un confronto a tempo costante (`doc/dominio.md` §4). Nuova variabile `ADMIN_SALT` in `docker-compose.yml`, con un default per lo sviluppo.
- **Traduzione degli errori di dominio**: non trovato → `404`; operazione non consentita dallo stato del gioco → `409`; non autenticato → `401`. Ogni errore porta un codice d'errore (`error_code`) che ne identifica la causa, così l'interfaccia distingue cause diverse con lo stesso codice di stato (`doc/dominio.md` §4).
- Uno **spike** iniziale verifica che gli stub generati permettano di impostare `Set-Cookie` e di leggere i cookie; se non lo permettono, la soluzione va decisa in `design.md` prima di proseguire.
- **Fuori ambito:** logout (admin e partecipante), validazione del nome all'iscrizione oltre all'unicità, generazione del client TypeScript e frontend (change successiva), adapter SQLAlchemy.

## Capabilities

### New Capabilities
- `http-api`: esposizione dei casi d'uso (UC1–UC8, RF1) su HTTP conforme al contratto `api/openapi.yaml`, con la traduzione degli errori di dominio in codici di risposta.
- `participant-session`: riconoscimento del partecipante tramite il cookie impostato all'iscrizione e all'accesso con il codice personale (requisiti §6, UC8).
- `admin-access`: login dell'admin con credenziali predefinite e protezione degli endpoint admin tramite il cookie con l'HMAC di password e salt (RB7, `doc/dominio.md` §4).

### Modified Capabilities
- Nessuna: chi ha perso il destinatario per una rimozione risulta semplicemente senza destinatario (`GET /me` lo restituisce `null`) e deve estrarre di nuovo (RF1 punto 2, come rivisto in `doc/requisiti.md`).

## Impact

- Nuovo file `api/openapi.yaml`.
- Nuovo codice generato in `src/backend/app/api/generated/` e codice scritto a mano in `src/backend/app/api/`; `src/backend/app/main.py` registra i nuovi router e costruisce il `GameService` (composizione delle dipendenze).
- Nuovi test API con `TestClient` in `src/backend/tests/` (codici di risposta, cookie, autorizzazioni).
- Possibili nuove dipendenze Python richieste dal codice generato (da verificare nello spike).
- `docker-compose.yml`: nuova variabile `ADMIN_SALT`; un comando documentato per rigenerare gli stub con l'immagine Docker di openapi-generator.
- Nessuna modifica a `domain`, `services`, `repositories` e `adapters`.

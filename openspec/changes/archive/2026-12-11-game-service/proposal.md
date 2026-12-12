# Proposal

## Why

Il dominio (`domain-core`, `domain-draw`) implementa tutte le regole, ma nessuno lo usa ancora: manca lo strato che esegue i casi d'uso conservando il gioco tra una richiesta e l'altra, e che impedisce a due richieste simultanee di violare le invarianti (I2, I3; requisiti §7). È il prerequisito dell'API HTTP: senza service, l'API dovrebbe orchestrare il dominio da sola, contro il layering di `doc/guidelines.md` §3.

## What Changes

- Nuova interfaccia `GameRepository` (layer `repositories`) con `get()` e `save(game)`: gestisce l'unico gioco esistente (`doc/dominio.md` §4).
- Nuovo adapter `InMemoryGameRepository` (layer `adapters`), che conserva il gioco in memoria e con `get()` restituisce lo stesso oggetto.
- Nuovo `GameService` (layer `services`) con un metodo per caso d'uso: iscrizione (UC1), accesso col codice (UC8), consultazione del proprio destinatario (UC3), estrazione (UC2), apertura e chiusura di iscrizioni ed estrazioni (UC4, UC5), vista admin di partecipanti ed estrazioni (UC7), rischi della rimozione e rimozione (UC6, RF1). Ogni metodo carica il gioco, chiama il dominio e salva, senza regole di business proprie.
- Le operazioni del service sono serializzate da un unico lock globale, letture comprese (`doc/dominio.md` §4, "Concorrenza").
- Nuovo metodo di dominio `Game.participant_by_code(code)`: riconosce un partecipante dal codice personale; il codice di un partecipante rimosso non è più valido (RF1).
- **Fuori ambito:** API HTTP, cookie, autenticazione dell'admin, adapter SQLAlchemy (con il relativo punto aperto sulle transazioni), frontend.

## Capabilities

### New Capabilities
- `game-operations`: esecuzione dei casi d'uso sul gioco tramite il service, con salvataggio dopo ogni modifica e operazioni serializzate contro le richieste concorrenti (UC1–UC8, RF1, requisiti §7).
- `game-storage`: conservazione dell'unico gioco tra un'operazione e l'altra, dietro un'interfaccia sostituibile (`doc/dominio.md` §4, "Persistenza").

### Modified Capabilities
- `participant-registration`: si aggiunge il riconoscimento di un partecipante a partire dal codice personale ricevuto all'iscrizione (UC8, requisiti §6, RF1).

## Impact

- Nuovo codice in `src/backend/app/repositories/`, `src/backend/app/adapters/`, `src/backend/app/services/` e un metodo in più in `src/backend/app/domain/game.py`; nuovi test in `src/backend/tests/`.
- Nessuna nuova dipendenza: solo libreria standard (`threading`, `typing.Protocol`).
- Nessun impatto su API, frontend o Docker: l'API userà il service in una change successiva.

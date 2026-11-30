# Proposal

## Why

Il progetto parte senza codice di dominio. Prima di costruire estrazione, service e API serve il nucleo su cui poggiano: le fasi del gioco (iscrizioni ed estrazioni, due interruttori indipendenti) e l'iscrizione dei partecipanti. Sono le regole più semplici (UC1, UC4, UC5, RB6, I5 in `doc/requisiti.md` e `doc/dominio.md`) e permettono di verificare l'intero flusso di lavoro su un caso piccolo.

## What Changes

- Nuovo nucleo di dominio in Python puro (nessuna dipendenza da framework o database), con test `pytest`.
- Il gioco ha due fasi, iscrizioni ed estrazioni, aperte e chiuse in modo indipendente; all'inizio sono entrambe chiuse.
- Un partecipante può iscriversi solo a iscrizioni aperte, con un nome non ancora in uso; riceve un codice personale.
- **Fuori ambito:** estrazione (UC2), rimozione dei partecipanti (UC6, RF1), consultazione del destinatario (UC3), service, API, persistenza, autenticazione e cookie. Seguiranno in change successive (`domain-draw` e quelle per i layer superiori).

## Capabilities

### New Capabilities
- `game-phases`: stato del gioco con iscrizioni ed estrazioni apribili e chiudibili in modo indipendente (UC4, UC5, RB6).
- `participant-registration`: iscrizione di un partecipante con nome univoco e codice personale (UC1, I5).

### Modified Capabilities

Nessuna: il progetto non ha ancora specifiche.

## Impact

- Nuovo codice in `src/backend/app/domain/` e test in `src/backend/tests/`.
- Nessuna nuova dipendenza: il dominio usa solo la libreria standard.
- Nessun impatto su API, frontend o docker.

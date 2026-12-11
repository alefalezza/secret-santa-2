# Tasks

## 1. Dominio: riconoscimento dal codice

- [x] 1.1 Aggiungere `Game.participant_by_code(code)` che lancia `ParticipantNotFoundError` se il codice non esiste; verificare con test pytest i tre scenari (codice di un iscritto, codice sconosciuto, codice di un partecipante rimosso) (`participant-registration`: Riconoscimento dal codice personale)

## 2. Interfaccia del repository e service

- [x] 2.1 Creare in `src/backend/app/repositories/` il `Protocol` `GameRepository` con `get()` e `save(game)`, e nei test un repository di prova che conserva una copia del `Game` (come un database: una modifica non salvata va persa); verificare con un test pytest che il repository di prova soddisfi l'interfaccia (lettura dopo salvataggio)
- [x] 2.2 Creare in `src/backend/app/services/` `GameService(repository)` con il lock e le operazioni sulle fasi e sullo stato pubblico (apertura e chiusura di iscrizioni ed estrazioni); verificare con test pytest che lo stato pubblico rifletta le aperture (con le copie del repository di prova, questo verifica anche che ogni modifica chiami `save()`) (`game-operations`: Effetti persistenti tra le operazioni, scenario "Fasi aperte dall'admin")
- [x] 2.3 Aggiungere iscrizione e vista dell'admin (partecipanti ed estrazioni, come `dataclass` congelata); verificare con test pytest gli scenari "Iscrizione visibile all'admin", "Vista dell'admin" e "Iscrizione con nome già in uso" (`game-operations`: Effetti persistenti tra le operazioni, Operazioni dell'admin, Errori senza effetti)
- [x] 2.4 Aggiungere le operazioni del partecipante tramite codice (accesso, estrazione, consultazione del proprio destinatario); verificare con test pytest i quattro scenari del requisito e "Estrazione a estrazioni chiuse" (`game-operations`: Operazioni del partecipante tramite codice personale, Errori senza effetti)
- [x] 2.5 Aggiungere rischi della rimozione e rimozione per id; verificare con test pytest gli scenari "Rischi e rimozione" e "Codice del partecipante rimosso" (`game-operations`: Operazioni dell'admin)
- [x] 2.6 Verificare con un test pytest di concorrenza (molti thread che estraggono insieme, partenza con `threading.Barrier`, repository di prova lento in `get()`) che alla fine I2 e I3 valgano; verificare anche, togliendo temporaneamente il lock, che lo stesso test fallisca (`game-operations`: Correttezza con richieste concorrenti)

## 3. Adapter in memoria

- [x] 3.1 Creare in `src/backend/app/adapters/` `InMemoryGameRepository`; verificare con test pytest i due scenari di `game-storage` (primo avvio con gioco nuovo e chiuso, lettura dopo salvataggio) e che `get()` restituisca sempre lo stesso oggetto (`game-storage`: Un solo gioco conservato)
- [x] 3.2 Verificare con un test pytest che iscrizione ed estrazione tramite `GameService` funzionino anche con `InMemoryGameRepository`, oltre che con il repository di prova (`game-storage`: Memorizzazione sostituibile)

## 4. Verifica di integrazione

- [x] 4.1 Eseguire `docker compose run --rm backend pytest` e verificare che tutti i test passino, compresi quelli del dominio
- [x] 4.2 Verificare con `grep -rn "fastapi\|sqlalchemy" src/backend/app/domain/ src/backend/app/services/ src/backend/app/repositories/` che dominio, service e interfaccia non importino framework (nessun risultato atteso)

## Workflow follow-up

- Verificare la change (`/openspec-verify-change game-service`) e archiviarla dopo la revisione.
- Nella change dell'API: costruire un solo `GameService` (requisito per il lock globale, vedi `design.md`).

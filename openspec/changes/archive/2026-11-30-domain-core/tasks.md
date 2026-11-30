# Tasks

## 1. Fasi del gioco (esempio da implementare a mano, con test scritti insieme al codice)

- [x] 1.1 Creare `GameError` e la classe `Game` in `src/backend/app/domain/` con iscrizioni ed estrazioni chiuse all'inizio; verificare con un test pytest sullo stato iniziale (`game-phases`: Stato iniziale chiuso)
- [x] 1.2 Aggiungere `set_registration_open` e `set_draw_open`; verificare con test pytest di apertura e chiusura di ciascuna fase che non modifichi l'altra, e di ripetizione dell'operazione senza errori (`game-phases`: Apertura e chiusura, Operazioni idempotenti)
- [x] 1.3 Verificare con un test pytest parametrizzato le quattro combinazioni di stato, in particolare estrazioni aperte con iscrizioni aperte (`game-phases`: Indipendenza delle fasi)

## 2. Iscrizione dei partecipanti

- [x] 2.1 Creare `Participant` (immutabile, con `id`, `name`, `code`) e `RegistrationClosedError`; verificare con un test pytest che l'iscrizione a iscrizioni chiuse sia rifiutata e l'elenco resti vuoto (`participant-registration`: Iscrizione rifiutata a iscrizioni chiuse)
- [x] 2.2 Implementare `Game.register(name)` e l'elenco dei partecipanti in sola lettura; verificare con test pytest che uno o più partecipanti si iscrivano a iscrizioni aperte (`participant-registration`: Iscrizione a iscrizioni aperte)
- [x] 2.3 Aggiungere `DuplicateNameError` e il controllo di univocità; verificare con un test pytest che un nome già in uso sia rifiutato e l'elenco non cambi (`participant-registration`: Nome univoco, invariante I5)
- [x] 2.4 Generare `id` e codice personale con la libreria standard; verificare con test pytest che il codice sia non vuoto e diverso tra due partecipanti (`participant-registration`: Codice personale)

## 3. Verifica di integrazione

- [x] 3.1 Eseguire `docker compose run --rm backend pytest` e verificare che tutti i test passino
- [x] 3.2 Verificare con `grep -rn "fastapi\|sqlalchemy" src/backend/app/domain/` che il dominio non importi framework (nessun risultato atteso)

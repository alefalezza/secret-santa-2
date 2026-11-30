# Tasks

## 1. Strategia di scelta

- [x] 1.1 Creare in `src/backend/app/domain/` il `Protocol` `RecipientChooser` e `RandomRecipientChooser` (con `random.Random` opzionale); verificare con test pytest che la casuale con seme fisso restituisca sempre un elemento della lista e sia ripetibile (`recipient-draw`: Scelta del destinatario sostituibile)
- [x] 1.2 Aggiungere a `Game` il parametro opzionale per la strategia (predefinita: casuale); verificare con un test pytest che `Game()` senza argomenti continui a funzionare (compatibilità con `domain-core`)

## 2. Estrazione

- [x] 2.1 Creare `Assignment` (immutabile) e gli errori `DrawClosedError`, `ParticipantNotFoundError`, `AlreadyDrewError`, `NoRecipientAvailableError`; verificare con un test pytest che l'import avvenga senza dipendenze da framework
- [x] 2.2 Implementare `Game.draw(giver_id)` con le precondizioni (estrazioni aperte, partecipante presente, non già estratto); verificare con test pytest per estrazioni chiuse, partecipante sconosciuto e seconda estrazione (`recipient-draw`: Estrazione a estrazioni aperte, Una sola estrazione per partecipante)
- [x] 2.3 Calcolare i candidati escludendo sé stesso e chi è già stato estratto; verificare con test pytest di RB1 e RB2 con una strategia semplice definita nel test (sceglie il primo candidato) (`recipient-draw`: Nessun auto-regalo, Un solo estrattore per destinatario)
- [x] 2.4 Introdurre il metodo privato della regola dell'ultimo e usarlo per filtrare i candidati; verificare con un test pytest che nello scenario A→B il candidato "A" sia scartato per B, e con il caso di un solo partecipante (`recipient-draw`: Estrazione senza vicoli ciechi, Nessun destinatario disponibile)
- [x] 2.5 Introdurre il metodo privato dello scambio obbligato e la preferenza per i candidati senza scambio; verificare con test pytest i tre scenari di RB8 (scambio diretto, giro che lascia uno scambio obbligato, due soli partecipanti) (`recipient-draw`: Niente scambio reciproco, se evitabile)
- [x] 2.6 Verificare con test pytest parametrizzati (N = 2, 3, 5, ordini di estrazione diversi, strategia casuale con più semi) che ogni partita termini con assegnazione completa e invarianti I1–I3 rispettate, e senza scambi reciproci per N ≥ 3 (`recipient-draw`: Gioco completo con più partecipanti)
- [x] 2.7 Aggiungere la consultazione (`receiver_of`, elenco delle estrazioni in sola lettura); verificare con test pytest di UC3 e UC7 (`recipient-draw`: Consultazione delle estrazioni)

## 3. Rimozione

- [x] 3.1 Implementare `Game.remove(participant_id)` (riusando `ParticipantNotFoundError`) senza estrazioni coinvolte; verificare con test pytest di rimozione semplice, sconosciuto, rimosso non più estraibile e rimozione a estrazioni chiuse (`participant-removal`: Rimozione di un partecipante)
- [x] 3.2 Annullare le estrazioni di cui il rimosso è `giver` o `receiver`; verificare con test pytest dei tre scenari di RF1 (aveva estratto, era stato estratto, nuova estrazione dopo l'annullamento) (`participant-removal`: Annullamento delle estrazioni del partecipante rimosso)
- [x] 3.3 Verificare con test pytest che la rimozione avvenga anche quando rende il gioco non completabile, che il partecipante bloccato non possa estrarre e che una nuova iscrizione lo sblocchi (`participant-removal`: Rimozione sempre consentita)
- [x] 3.4 Creare l'`Enum` `RemovalRisk`, la costante `MIN_PARTICIPANTS = 3` e `Game.removal_risks(participant_id)`, riusando il calcolo dello stato risultante di `remove` e il metodo privato della regola dell'ultimo; verificare con test pytest i sei scenari dei rischi, compreso lo stato invariato dopo la richiesta (`participant-removal`: Avviso dei rischi della rimozione)

## 4. Verifica di integrazione

- [x] 4.1 Eseguire `docker compose run --rm backend pytest` e verificare che tutti i test, anche quelli di `domain-core`, passino
- [x] 4.2 Verificare con `grep -rn "fastapi\|sqlalchemy" src/backend/app/domain/` che il dominio non importi framework (nessun risultato atteso)

# http-api Specification

## Purpose

Descrive come i casi d'uso del gioco sono esposti su HTTP: quali risposte restituisce l'API, conforme al contratto `api/openapi.yaml`, e come traduce in codici di risposta gli errori del gioco.

## Requirements

### Requirement: Contratto come fonte di verità
L'API SHALL esporre esattamente gli endpoint, gli schemi di richiesta e di risposta e i codici di stato descritti in `api/openapi.yaml`.

#### Scenario: Endpoint del contratto disponibili
- **WHEN** si invia una richiesta valida a uno degli endpoint descritti nel contratto
- **THEN** l'API risponde con uno dei codici di stato previsti dal contratto per quell'endpoint, e il corpo rispetta lo schema corrispondente

#### Scenario: Controllo di funzionamento
- **WHEN** si chiama `GET /health`
- **THEN** l'API risponde `200` con lo stato `ok`

### Requirement: Errori distinguibili
Ogni risposta di errore SHALL contenere un messaggio e un codice d'errore che ne identifica la causa, scelto da un elenco chiuso definito nel contratto, così che cause diverse con lo stesso codice di stato si possano distinguere (`doc/dominio.md` §4).

#### Scenario: Due cause dello stesso 409
- **GIVEN** le iscrizioni sono aperte e "Anna" è iscritta
- **WHEN** si chiama `POST /participants` con il nome "Anna", poi l'admin chiude le iscrizioni e si chiama `POST /participants` con il nome "Luca"
- **THEN** entrambe le risposte sono `409`, la prima con codice d'errore `duplicate_name` e la seconda con `registration_closed`

#### Scenario: Nessun destinatario disponibile
- **GIVEN** le estrazioni sono aperte e "Anna" è l'unica iscritta
- **WHEN** "Anna" chiama `POST /me/draw`
- **THEN** la risposta è `409` con codice d'errore `no_recipient_available` (RB4)

#### Scenario: Non autenticato
- **WHEN** si chiama `GET /me` senza il cookie del partecipante
- **THEN** la risposta è `401` con codice d'errore `not_authenticated`

### Requirement: Stato pubblico del gioco
L'API SHALL restituire a chiunque, senza autenticazione, se le iscrizioni e le estrazioni sono aperte.

#### Scenario: Stato iniziale
- **WHEN** si chiama `GET /game` su un gioco appena avviato
- **THEN** l'API risponde `200` con iscrizioni chiuse ed estrazioni chiuse

#### Scenario: Stato dopo l'apertura delle iscrizioni
- **GIVEN** l'admin ha aperto le iscrizioni
- **WHEN** si chiama `GET /game`
- **THEN** l'API risponde `200` con iscrizioni aperte ed estrazioni chiuse (UC4, RB6)

### Requirement: Iscrizione su HTTP
L'API SHALL iscrivere un partecipante dato il nome e SHALL restituire `201` con il suo id, il nome e il codice personale; il codice personale compare solo in questa risposta (UC1, requisiti §6).

#### Scenario: Iscrizione riuscita
- **GIVEN** le iscrizioni sono aperte
- **WHEN** si chiama `POST /participants` con il nome "Anna"
- **THEN** l'API risponde `201` con l'id, il nome "Anna" e un codice personale non vuoto (UC1)

#### Scenario: Iscrizioni chiuse
- **GIVEN** le iscrizioni sono chiuse
- **WHEN** si chiama `POST /participants` con il nome "Anna"
- **THEN** l'API risponde `409` e "Anna" non risulta iscritta (UC1)

#### Scenario: Nome già in uso
- **GIVEN** le iscrizioni sono aperte e "Anna" è già iscritta
- **WHEN** si chiama `POST /participants` con il nome "Anna"
- **THEN** l'API risponde `409` (UC1, I5)

### Requirement: Accesso con il codice personale su HTTP
L'API SHALL riconoscere un partecipante dal codice personale e SHALL restituire `200` con il suo id e il suo nome; un codice che non appartiene a nessun partecipante SHALL essere rifiutato con `404` (UC8).

#### Scenario: Codice valido
- **GIVEN** "Anna" è iscritta
- **WHEN** si chiama `POST /session` con il codice di "Anna"
- **THEN** l'API risponde `200` con l'id e il nome di "Anna" (UC8)

#### Scenario: Codice sconosciuto
- **WHEN** si chiama `POST /session` con un codice che non appartiene a nessun partecipante
- **THEN** l'API risponde `404` (UC8)

#### Scenario: Codice di un partecipante rimosso
- **GIVEN** "Anna" è stata rimossa dall'admin
- **WHEN** si chiama `POST /session` con il codice che "Anna" aveva ricevuto
- **THEN** l'API risponde `404` (RF1)

### Requirement: Consultazione del proprio destinatario su HTTP
L'API SHALL restituire al partecipante riconosciuto il suo id, il suo nome e il destinatario estratto, oppure nessun destinatario se non ha estratto (UC3).

#### Scenario: Destinatario già estratto
- **GIVEN** "Anna" ha estratto "Luca"
- **WHEN** "Anna" chiama `GET /me`
- **THEN** l'API risponde `200` con il nome "Anna" e il destinatario "Luca" (UC3)

#### Scenario: Nessuna estrazione
- **GIVEN** "Anna" è iscritta e non ha estratto
- **WHEN** "Anna" chiama `GET /me`
- **THEN** l'API risponde `200` senza destinatario (UC3)

#### Scenario: Destinatario rimosso
- **GIVEN** "Anna" aveva estratto "Luca" e l'admin ha rimosso "Luca"
- **WHEN** "Anna" chiama `GET /me`
- **THEN** l'API risponde `200` senza destinatario, come chi non ha ancora estratto (RF1 punto 2)

### Requirement: Estrazione su HTTP
L'API SHALL eseguire l'estrazione per il partecipante riconosciuto e SHALL restituire `200` con il destinatario estratto; un'estrazione non consentita dallo stato del gioco SHALL essere rifiutata con `409` (UC2).

#### Scenario: Estrazione riuscita
- **GIVEN** le estrazioni sono aperte e "Anna", "Luca" e "Marta" sono iscritti
- **WHEN** "Anna" chiama `POST /me/draw`
- **THEN** l'API risponde `200` con un destinatario diverso da "Anna" (UC2, RB1)

#### Scenario: Estrazioni chiuse
- **GIVEN** le estrazioni sono chiuse
- **WHEN** "Anna" chiama `POST /me/draw`
- **THEN** l'API risponde `409` (UC2)

#### Scenario: Già estratto
- **GIVEN** le estrazioni sono aperte e "Anna" ha già estratto
- **WHEN** "Anna" chiama `POST /me/draw`
- **THEN** l'API risponde `409` e il destinatario di "Anna" non cambia (RB3)

#### Scenario: Nessun destinatario disponibile
- **GIVEN** le estrazioni sono aperte e "Anna" è l'unica iscritta
- **WHEN** "Anna" chiama `POST /me/draw`
- **THEN** l'API risponde `409` (RB4)

### Requirement: Apertura e chiusura delle fasi su HTTP
L'API SHALL permettere all'admin di aprire e chiudere iscrizioni ed estrazioni in modo indipendente, e SHALL restituire `200` con lo stato del gioco risultante (UC4, UC5).

#### Scenario: Apertura delle iscrizioni
- **WHEN** l'admin chiama `PUT /admin/registration` con `open` vero
- **THEN** l'API risponde `200` con iscrizioni aperte e le estrazioni invariate (UC4, RB6)

#### Scenario: Chiusura delle estrazioni
- **GIVEN** le estrazioni sono aperte
- **WHEN** l'admin chiama `PUT /admin/draw` con `open` falso
- **THEN** l'API risponde `200` con estrazioni chiuse e le iscrizioni invariate (UC5, RB6)

### Requirement: Vista dell'admin su HTTP
L'API SHALL restituire all'admin lo stato delle fasi, l'elenco dei partecipanti con id e nome, e tutte le estrazioni come coppie di id di chi estrae e di chi è estratto; i codici personali SHALL NOT comparire (UC7).

#### Scenario: Partecipanti ed estrazioni
- **GIVEN** "Anna", "Luca" e "Marta" sono iscritti e "Anna" ha estratto "Luca"
- **WHEN** l'admin chiama `GET /admin/game`
- **THEN** l'API risponde `200` con i tre partecipanti e l'estrazione da "Anna" a "Luca" (UC7)

#### Scenario: Codici personali non esposti
- **GIVEN** "Anna" è iscritta
- **WHEN** l'admin chiama `GET /admin/game`
- **THEN** la risposta non contiene il codice personale di "Anna"

### Requirement: Rischi e rimozione su HTTP
L'API SHALL restituire all'admin i rischi della rimozione di un partecipante senza modificare il gioco, e SHALL rimuovere il partecipante su richiesta, sempre, rispondendo `204`; un partecipante inesistente SHALL dare `404` (UC6, RF1).

#### Scenario: Rischi di una rimozione
- **GIVEN** "Anna", "Luca" e "Marta" sono iscritti e "Anna" ha estratto "Luca"
- **WHEN** l'admin chiama `GET /admin/participants/{id}/removal-risks` con l'id di "Luca"
- **THEN** l'API risponde `200` con i rischi `drawn_by_other` e `below_minimum`, e "Luca" risulta ancora iscritto (RF1 punto 4)

#### Scenario: Rimozione
- **GIVEN** "Anna" ha estratto "Luca"
- **WHEN** l'admin chiama `DELETE /admin/participants/{id}` con l'id di "Luca"
- **THEN** l'API risponde `204`, "Luca" non compare più tra i partecipanti e "Anna" non ha più un destinatario (UC6, RF1)

#### Scenario: Partecipante inesistente
- **WHEN** l'admin chiama `DELETE /admin/participants/{id}` o `GET /admin/participants/{id}/removal-risks` con un id che non esiste
- **THEN** l'API risponde `404`

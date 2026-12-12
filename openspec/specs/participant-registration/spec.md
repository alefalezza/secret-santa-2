# participant-registration Specification

## Purpose

Descrive come un partecipante si iscrive al gioco: solo a iscrizioni aperte, con un nome univoco, ricevendo un codice personale.

## Requirements

### Requirement: Iscrizione a iscrizioni aperte
Il gioco SHALL registrare un nuovo partecipante quando le iscrizioni sono aperte e il nome non è già in uso (UC1).

#### Scenario: Iscrizione riuscita
- **GIVEN** le iscrizioni sono aperte e nessun partecipante si chiama "Anna"
- **WHEN** "Anna" si iscrive
- **THEN** "Anna" risulta tra i partecipanti del gioco (UC1)

#### Scenario: Più partecipanti
- **GIVEN** le iscrizioni sono aperte
- **WHEN** "Anna" e "Luca" si iscrivono
- **THEN** entrambi risultano tra i partecipanti (UC1)

### Requirement: Iscrizione rifiutata a iscrizioni chiuse
Il gioco SHALL rifiutare l'iscrizione con un errore quando le iscrizioni sono chiuse, senza modificare l'elenco dei partecipanti (UC1).

#### Scenario: Iscrizioni chiuse
- **GIVEN** le iscrizioni sono chiuse
- **WHEN** "Anna" tenta di iscriversi
- **THEN** l'iscrizione è rifiutata con un errore e "Anna" non risulta tra i partecipanti (UC1)

### Requirement: Nome univoco
Il gioco SHALL rifiutare con un errore l'iscrizione di un partecipante il cui nome è già in uso, senza modificare l'elenco dei partecipanti (UC1, I5).

#### Scenario: Nome già in uso
- **GIVEN** le iscrizioni sono aperte e "Anna" è già iscritta
- **WHEN** un altro partecipante tenta di iscriversi come "Anna"
- **THEN** l'iscrizione è rifiutata con un errore e il gioco contiene un solo partecipante "Anna" (I5)

### Requirement: Codice personale
Ogni partecipante iscritto SHALL ricevere un codice personale, non vuoto e diverso da quello degli altri partecipanti, restituito al momento dell'iscrizione (UC1; l'uso del codice è nei requisiti §6).

#### Scenario: Codice assegnato all'iscrizione
- **WHEN** "Anna" si iscrive a iscrizioni aperte
- **THEN** il partecipante restituito ha un codice personale non vuoto (UC1)

#### Scenario: Codici diversi
- **WHEN** "Anna" e "Luca" si iscrivono
- **THEN** i loro codici personali sono diversi (UC1)

### Requirement: Riconoscimento dal codice personale
Il gioco SHALL riconoscere un partecipante iscritto a partire dal suo codice personale, e SHALL rifiutare con un errore un codice che non appartiene ad alcun partecipante del gioco, compreso il codice di un partecipante rimosso (UC8, requisiti §6, RF1).

#### Scenario: Codice di un partecipante iscritto
- **GIVEN** "Anna" e "Luca" sono iscritti
- **WHEN** si cerca il partecipante con il codice personale di "Luca"
- **THEN** il partecipante trovato è "Luca" (UC8)

#### Scenario: Codice sconosciuto
- **GIVEN** "Anna" è iscritta
- **WHEN** si cerca il partecipante con un codice mai assegnato
- **THEN** la ricerca è rifiutata con un errore (UC8)

#### Scenario: Codice di un partecipante rimosso
- **GIVEN** "Anna" e "Luca" sono iscritti e "Luca" è stato rimosso
- **WHEN** si cerca il partecipante con il codice personale di "Luca"
- **THEN** la ricerca è rifiutata con un errore (RF1)

# Spec Delta

## ADDED Requirements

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

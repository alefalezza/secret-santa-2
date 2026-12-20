# participant-session Specification

## Purpose

Descrive come il browser di un partecipante viene riconosciuto senza chiedere ogni volta il codice personale: un cookie impostato dal server all'iscrizione e all'accesso con il codice (requisiti §6).

## Requirements

### Requirement: Cookie impostato all'iscrizione
Un'iscrizione riuscita SHALL impostare nel browser un cookie di sessione del partecipante, non leggibile da JavaScript (`HttpOnly`) e con `SameSite=Lax` (UC1, requisiti §6).

#### Scenario: Iscrizione e cookie
- **GIVEN** le iscrizioni sono aperte
- **WHEN** "Anna" si iscrive con `POST /participants`
- **THEN** la risposta imposta il cookie del partecipante con gli attributi `HttpOnly` e `SameSite=Lax` (UC1)

#### Scenario: Iscrizione rifiutata senza cookie
- **GIVEN** le iscrizioni sono chiuse
- **WHEN** si chiama `POST /participants`
- **THEN** la risposta non imposta il cookie del partecipante

### Requirement: Cookie impostato all'accesso con il codice
Un accesso riuscito con il codice personale SHALL impostare nel browser lo stesso cookie che si riceve all'iscrizione, con gli stessi attributi (UC8, requisiti §6).

#### Scenario: Accesso da un altro browser
- **GIVEN** "Anna" si è iscritta da un altro browser
- **WHEN** si chiama `POST /session` con il codice di "Anna" da un browser senza cookie
- **THEN** la risposta imposta il cookie del partecipante, e le richieste successive da quel browser sono riconosciute come di "Anna" (UC8)

#### Scenario: Accesso rifiutato senza cookie
- **WHEN** si chiama `POST /session` con un codice sconosciuto
- **THEN** la risposta non imposta il cookie del partecipante

### Requirement: Operazioni del partecipante riconosciute dal cookie
Le operazioni del partecipante (consultazione del proprio destinatario ed estrazione) SHALL riconoscere il partecipante dal cookie, senza chiedere il codice personale (UC2, UC3, requisiti §6).

#### Scenario: Estrazione subito dopo l'iscrizione
- **GIVEN** le estrazioni sono aperte, "Luca" e "Marta" sono iscritti e "Anna" si è appena iscritta da questo browser
- **WHEN** dallo stesso browser si chiama `POST /me/draw` senza indicare alcun codice
- **THEN** l'estrazione è eseguita per "Anna" (UC2)

### Requirement: Operazioni del partecipante senza cookie
Una richiesta a un'operazione del partecipante senza il cookie del partecipante SHALL essere rifiutata con `401`.

#### Scenario: Consultazione senza cookie
- **WHEN** si chiama `GET /me` senza il cookie del partecipante
- **THEN** l'API risponde `401`

#### Scenario: Estrazione senza cookie
- **WHEN** si chiama `POST /me/draw` senza il cookie del partecipante
- **THEN** l'API risponde `401`

### Requirement: Cookie di un partecipante rimosso
Il cookie di un partecipante rimosso dall'admin SHALL cessare di essere valido: le sue operazioni del partecipante SHALL essere rifiutate con `404` (RF1, `doc/dominio.md` §4).

#### Scenario: Consultazione dopo la rimozione
- **GIVEN** "Anna" ha il cookie del partecipante e l'admin l'ha rimossa
- **WHEN** "Anna" chiama `GET /me` con quel cookie
- **THEN** l'API risponde `404` (RF1)

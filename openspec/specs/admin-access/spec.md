# admin-access Specification

## Purpose

Descrive come l'unico admin, con credenziali predefinite nel sistema, accede alle proprie funzioni e come queste sono protette da chi non è admin (RB7, `doc/dominio.md` §4).

## Requirements

### Requirement: Login dell'admin
Con le credenziali configurate nel sistema, il login dell'admin SHALL rispondere `204` e SHALL impostare nel browser il cookie admin, `HttpOnly` e `SameSite=Lax` (RB7).

#### Scenario: Credenziali corrette
- **GIVEN** le credenziali configurate sono username "admin" e password "admin"
- **WHEN** si chiama `POST /admin/login` con username "admin" e password "admin"
- **THEN** l'API risponde `204` e imposta il cookie admin con gli attributi `HttpOnly` e `SameSite=Lax`

### Requirement: Credenziali errate
Un login con username o password diversi da quelli configurati SHALL essere rifiutato con `401`, senza impostare il cookie admin.

#### Scenario: Password errata
- **WHEN** si chiama `POST /admin/login` con lo username corretto e una password errata
- **THEN** l'API risponde `401` e non imposta il cookie admin

#### Scenario: Username errato
- **WHEN** si chiama `POST /admin/login` con uno username errato e la password corretta
- **THEN** l'API risponde `401` e non imposta il cookie admin

### Requirement: Endpoint admin protetti
Ogni endpoint admin, tranne il login, SHALL essere rifiutato con `401` se la richiesta non ha il cookie admin o se il suo valore non è quello calcolato dal sistema a partire da password e salt configurati (UC4–UC7, `doc/dominio.md` §4).

#### Scenario: Senza cookie admin
- **WHEN** si chiama `GET /admin/game` senza il cookie admin
- **THEN** l'API risponde `401`

#### Scenario: Cookie admin contraffatto
- **WHEN** si chiama `PUT /admin/registration` con un cookie admin dal valore arbitrario
- **THEN** l'API risponde `401` e lo stato delle iscrizioni non cambia

#### Scenario: Con cookie admin valido
- **GIVEN** l'admin ha eseguito il login
- **WHEN** dallo stesso browser si chiama `GET /admin/game`
- **THEN** l'API risponde `200` (UC7)

### Requirement: Validità del cookie admin
Il cookie admin SHALL restare valido finché password e salt configurati non cambiano, anche dopo un riavvio dell'applicazione, e SHALL smettere di essere valido se cambia la password o il salt (`doc/dominio.md` §4, limiti del cookie admin).

#### Scenario: Riavvio con la stessa configurazione
- **GIVEN** l'admin ha ottenuto il cookie admin
- **WHEN** l'applicazione si riavvia con la stessa password e lo stesso salt e l'admin chiama `GET /admin/game` con quel cookie
- **THEN** l'API risponde `200`

#### Scenario: Salt cambiato
- **GIVEN** l'admin ha ottenuto il cookie admin
- **WHEN** l'applicazione si riavvia con un salt diverso e l'admin chiama `GET /admin/game` con quel cookie
- **THEN** l'API risponde `401`

### Requirement: Admin distinto dai partecipanti
Il cookie admin SHALL NOT valere come cookie del partecipante: l'admin non è un partecipante e non può estrarre né essere estratto (RB7).

#### Scenario: Admin che prova a estrarre
- **GIVEN** le estrazioni sono aperte e l'admin ha eseguito il login
- **WHEN** dallo stesso browser, senza un cookie del partecipante, si chiama `POST /me/draw`
- **THEN** l'API risponde `401`

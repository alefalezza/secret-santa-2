# game-phases Specification

## Purpose

Descrive le due fasi del gioco, iscrizioni ed estrazioni, che si aprono e si chiudono in modo indipendente l'una dall'altra.

## Requirements

### Requirement: Stato iniziale chiuso
Il gioco SHALL partire con le iscrizioni chiuse e le estrazioni chiuse.

#### Scenario: Gioco appena creato
- **WHEN** viene creato un nuovo gioco
- **THEN** le iscrizioni sono chiuse e le estrazioni sono chiuse (stato "Chiuso", requisiti §5)

### Requirement: Apertura e chiusura delle iscrizioni
Il gioco SHALL permettere di aprire e chiudere le iscrizioni (UC4) senza modificare lo stato delle estrazioni.

#### Scenario: Apertura delle iscrizioni
- **WHEN** si aprono le iscrizioni
- **THEN** le iscrizioni risultano aperte e lo stato delle estrazioni non cambia (UC4)

#### Scenario: Chiusura delle iscrizioni
- **GIVEN** le iscrizioni sono aperte
- **WHEN** si chiudono le iscrizioni
- **THEN** le iscrizioni risultano chiuse e lo stato delle estrazioni non cambia (UC4)

### Requirement: Apertura e chiusura delle estrazioni
Il gioco SHALL permettere di aprire e chiudere le estrazioni (UC5) senza modificare lo stato delle iscrizioni.

#### Scenario: Apertura delle estrazioni
- **WHEN** si aprono le estrazioni
- **THEN** le estrazioni risultano aperte e lo stato delle iscrizioni non cambia (UC5)

#### Scenario: Chiusura delle estrazioni
- **GIVEN** le estrazioni sono aperte
- **WHEN** si chiudono le estrazioni
- **THEN** le estrazioni risultano chiuse e lo stato delle iscrizioni non cambia (UC5)

### Requirement: Indipendenza delle fasi
Il gioco SHALL consentire tutte e quattro le combinazioni di iscrizioni aperte o chiuse ed estrazioni aperte o chiuse, in particolare le estrazioni aperte con le iscrizioni ancora aperte (RB6).

#### Scenario: Estrazioni aperte con iscrizioni aperte
- **GIVEN** le iscrizioni sono aperte
- **WHEN** si aprono le estrazioni
- **THEN** iscrizioni ed estrazioni risultano entrambe aperte (RB6)

#### Scenario: Estrazioni aperte con iscrizioni chiuse
- **GIVEN** le iscrizioni sono chiuse
- **WHEN** si aprono le estrazioni
- **THEN** le estrazioni risultano aperte e le iscrizioni restano chiuse (RB6)

### Requirement: Operazioni di fase idempotenti
Aprire una fase già aperta o chiudere una fase già chiusa SHALL lasciare lo stato invariato, senza errori.

#### Scenario: Apertura ripetuta
- **GIVEN** le iscrizioni sono già aperte
- **WHEN** si aprono di nuovo le iscrizioni
- **THEN** le iscrizioni restano aperte e non si verifica alcun errore (UC4)

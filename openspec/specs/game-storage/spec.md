# game-storage Specification

## Purpose

Descrive come si conserva l'unico gioco tra un'operazione e l'altra, dietro un'interfaccia che permette di cambiare il tipo di memorizzazione senza cambiare i casi d'uso.

## Requirements

### Requirement: Un solo gioco conservato
La memorizzazione SHALL conservare un solo gioco: alla prima lettura restituisce un gioco nuovo, con iscrizioni ed estrazioni chiuse e nessun partecipante, e alle letture successive il gioco salvato per ultimo.

#### Scenario: Primo avvio
- **WHEN** si legge il gioco per la prima volta
- **THEN** il gioco non ha partecipanti né estrazioni, e iscrizioni ed estrazioni sono chiuse (requisiti §5)

#### Scenario: Gioco salvato
- **GIVEN** il gioco letto è stato modificato (iscrizioni aperte, "Anna" iscritta) e poi salvato
- **WHEN** si legge di nuovo il gioco
- **THEN** il gioco letto ha le iscrizioni aperte e contiene "Anna" (UC1, UC4)

### Requirement: Memorizzazione sostituibile
I casi d'uso SHALL dipendere solo dall'interfaccia di lettura e salvataggio del gioco, così che la memorizzazione in memoria possa essere sostituita (ad esempio da un database) senza modificare i casi d'uso (`doc/guidelines.md` §3).

#### Scenario: Casi d'uso con un'altra memorizzazione
- **GIVEN** una memorizzazione diversa da quella in memoria, che rispetta la stessa interfaccia
- **WHEN** si eseguono i casi d'uso con quella memorizzazione
- **THEN** il comportamento dei casi d'uso è lo stesso (UC1, UC2)

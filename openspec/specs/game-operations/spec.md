# game-operations Specification

## Purpose

Descrive come si eseguono i casi d'uso sull'unico gioco esistente: ogni operazione agisce sul gioco conservato, ne rende persistenti gli effetti e resta corretta anche con richieste simultanee.

## Requirements

### Requirement: Effetti persistenti tra le operazioni
Ogni operazione SHALL agire sull'unico gioco esistente, e i suoi effetti SHALL essere visibili a tutte le operazioni successive.

#### Scenario: Iscrizione visibile all'admin
- **GIVEN** le iscrizioni sono aperte
- **WHEN** "Anna" si iscrive e poi l'admin consulta partecipanti ed estrazioni
- **THEN** "Anna" risulta tra i partecipanti (UC1, UC7)

#### Scenario: Fasi aperte dall'admin
- **WHEN** l'admin apre le iscrizioni e poi le estrazioni
- **THEN** lo stato pubblico del gioco riporta iscrizioni ed estrazioni aperte (UC4, UC5, RB6)

### Requirement: Operazioni del partecipante tramite codice personale
Un partecipante SHALL essere riconosciuto dal codice personale ricevuto all'iscrizione, e con quel codice SHALL poter accedere, estrarre e consultare il proprio destinatario. Un codice sconosciuto SHALL essere rifiutato con un errore.

#### Scenario: Accesso con il codice
- **GIVEN** "Anna" si è iscritta e ha ricevuto il suo codice personale
- **WHEN** si accede con quel codice
- **THEN** il partecipante riconosciuto è "Anna" (UC8)

#### Scenario: Estrazione e consultazione con il codice
- **GIVEN** le estrazioni sono aperte e "Anna", "Luca" e "Marta" sono iscritti
- **WHEN** "Anna" estrae con il suo codice e poi consulta il proprio destinatario
- **THEN** il destinatario consultato è quello appena estratto (UC2, UC3)

#### Scenario: Destinatario non ancora estratto
- **GIVEN** "Anna" è iscritta e non ha ancora estratto
- **WHEN** "Anna" consulta il proprio destinatario con il suo codice
- **THEN** non risulta alcun destinatario (UC3)

#### Scenario: Codice sconosciuto
- **WHEN** si accede, si estrae o si consulta il destinatario con un codice che non appartiene a nessun partecipante
- **THEN** l'operazione è rifiutata con un errore (UC8)

### Requirement: Operazioni dell'admin
L'admin SHALL poter aprire e chiudere iscrizioni ed estrazioni, consultare partecipanti ed estrazioni, conoscere i rischi della rimozione di un partecipante e rimuoverlo.

#### Scenario: Vista dell'admin
- **GIVEN** "Anna", "Luca" e "Marta" sono iscritti e "Anna" ha estratto
- **WHEN** l'admin consulta partecipanti ed estrazioni
- **THEN** risultano i tre partecipanti e l'unica estrazione fatta da "Anna" (UC7)

#### Scenario: Rischi e rimozione
- **GIVEN** "Anna", "Luca", "Marta" e "Paolo" sono iscritti e "Anna" ha estratto "Luca"
- **WHEN** l'admin chiede i rischi della rimozione di "Luca" e poi lo rimuove
- **THEN** risulta il rischio "già estratto", "Luca" non è più tra i partecipanti e "Anna" risulta senza destinatario (UC6, RF1)

#### Scenario: Codice del partecipante rimosso
- **GIVEN** "Luca" è stato rimosso dall'admin
- **WHEN** si accede con il codice personale di "Luca"
- **THEN** l'accesso è rifiutato con un errore (RF1)

### Requirement: Errori senza effetti
Un'operazione rifiutata dalle regole del gioco SHALL restituire l'errore del gioco e SHALL lasciare il gioco invariato per le operazioni successive.

#### Scenario: Estrazione a estrazioni chiuse
- **GIVEN** "Anna", "Luca" e "Marta" sono iscritti e le estrazioni sono chiuse
- **WHEN** "Anna" tenta di estrarre con il suo codice
- **THEN** l'operazione è rifiutata con un errore e l'admin non vede alcuna estrazione (UC2)

#### Scenario: Iscrizione con nome già in uso
- **GIVEN** le iscrizioni sono aperte e "Anna" è già iscritta
- **WHEN** un altro partecipante tenta di iscriversi come "Anna"
- **THEN** l'operazione è rifiutata con un errore e l'admin vede un solo partecipante "Anna" (I5)

### Requirement: Correttezza con richieste concorrenti
Le operazioni SHALL avvenire una alla volta, così che richieste simultanee non violino le regole del gioco (requisiti §7).

#### Scenario: Estrazioni simultanee
- **GIVEN** le estrazioni sono aperte e sono iscritti molti partecipanti
- **WHEN** tutti estraggono nello stesso momento, da richieste parallele
- **THEN** ogni partecipante ha esattamente un destinatario e nessuno è destinatario di due estrazioni (I2, I3, RB2, RB3)

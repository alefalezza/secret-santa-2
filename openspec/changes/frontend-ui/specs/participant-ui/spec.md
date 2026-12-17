# Spec Delta

## Purpose

Descrive l'interfaccia mobile del partecipante: cosa vede e cosa può fare in base allo stato del gioco e al fatto che il browser lo riconosca, dall'iscrizione fino alla consultazione del destinatario (UC1, UC2, UC3, UC8).

## ADDED Requirements

### Requirement: Layout comune
Ogni schermata SHALL avere un header con il logo centrato, il contenuto al centro e un footer con il copyright e il link all'area admin; il layout SHALL adattarsi alla larghezza dello schermo fino a 768 px e, oltre, restare centrato a larghezza fissa.

#### Scenario: Telefono
- **WHEN** si apre l'applicazione su uno schermo largo 375 px
- **THEN** il contenuto occupa tutta la larghezza disponibile, senza scorrimento orizzontale

#### Scenario: Schermo largo
- **WHEN** si apre l'applicazione su uno schermo più largo di 768 px
- **THEN** il contenuto resta largo 768 px e centrato

#### Scenario: Link all'area admin
- **WHEN** il partecipante tocca il link all'area admin nel footer
- **THEN** si apre l'area admin

### Requirement: Schermata iniziale
All'apertura l'interfaccia SHALL chiedere all'API chi è il partecipante: se il browser è riconosciuto SHALL mostrare l'area personale, altrimenti la schermata di iscrizione. Durante la richiesta SHALL mostrare un indicatore di caricamento.

#### Scenario: Browser riconosciuto
- **GIVEN** "Anna" si è iscritta da questo browser
- **WHEN** riapre l'applicazione
- **THEN** vede la propria area personale, senza dover inserire il codice (requisiti §6)

#### Scenario: Browser non riconosciuto
- **GIVEN** il browser non ha il cookie del partecipante
- **WHEN** si apre l'applicazione
- **THEN** si vede la schermata di iscrizione

#### Scenario: Partecipante rimosso
- **GIVEN** "Anna" si era iscritta da questo browser ed è stata rimossa dall'admin
- **WHEN** riapre l'applicazione
- **THEN** vede la schermata di iscrizione (RF1)

### Requirement: Iscrizione
Con le iscrizioni aperte la schermata di iscrizione SHALL mostrare un campo per il nome e il pulsante per iscriversi; con le iscrizioni chiuse SHALL mostrare un avviso al posto del modulo. In entrambi i casi SHALL offrire il passaggio all'accesso con il codice (UC1, UC8).

#### Scenario: Iscrizioni aperte
- **GIVEN** le iscrizioni sono aperte
- **WHEN** si apre la schermata di iscrizione
- **THEN** si vedono il campo per il nome, il pulsante per iscriversi e il collegamento "ho già un codice" (UC1)

#### Scenario: Iscrizioni chiuse
- **GIVEN** le iscrizioni sono chiuse
- **WHEN** si apre la schermata di iscrizione
- **THEN** si vede un avviso che le iscrizioni sono chiuse, nessun modulo, e il collegamento "ho già un codice" (UC1)

#### Scenario: Nome già in uso
- **GIVEN** le iscrizioni sono aperte e "Anna" è già iscritta
- **WHEN** ci si iscrive con il nome "Anna"
- **THEN** un messaggio di errore vicino al campo dice che il nome è già in uso, e il nome inserito resta nel campo (UC1, I5)

#### Scenario: Iscrizioni chiuse nel frattempo
- **GIVEN** la schermata mostrava le iscrizioni aperte e nel frattempo l'admin le ha chiuse
- **WHEN** ci si iscrive
- **THEN** si vede l'avviso che le iscrizioni sono chiuse, al posto del modulo (UC1)

### Requirement: Codice personale
Dopo un'iscrizione riuscita l'interfaccia SHALL mostrare il codice personale una sola volta, con un pulsante "Copia negli appunti", l'avviso di conservarlo e un pulsante per proseguire all'area personale (UC1, requisiti §6).

#### Scenario: Codice dopo l'iscrizione
- **WHEN** "Anna" si iscrive con successo
- **THEN** vede il proprio codice personale, il pulsante "Copia negli appunti" e l'avviso che il codice non verrà mostrato di nuovo

#### Scenario: Copia negli appunti
- **GIVEN** "Anna" vede il proprio codice personale
- **WHEN** tocca "Copia negli appunti"
- **THEN** il codice è negli appunti e un messaggio vicino al pulsante conferma la copia

#### Scenario: Copia negli appunti non disponibile
- **GIVEN** "Anna" vede il proprio codice personale in un browser che non permette la copia automatica (es. pagina aperta in HTTP con l'indirizzo IP del PC)
- **WHEN** tocca "Copia negli appunti"
- **THEN** il codice risulta selezionato, pronto per la copia manuale, e un messaggio vicino al pulsante le chiede di copiarlo a mano

#### Scenario: Codice non più visibile
- **GIVEN** "Anna" ha proseguito all'area personale
- **WHEN** riapre l'applicazione
- **THEN** vede l'area personale e non il codice personale

### Requirement: Accesso con il codice personale
La schermata di accesso SHALL chiedere il codice personale e, se valido, SHALL mostrare l'area personale; un codice non valido SHALL mostrare un messaggio di errore vicino al campo (UC8).

#### Scenario: Codice valido
- **GIVEN** "Anna" si è iscritta da un altro browser
- **WHEN** inserisce il suo codice nella schermata di accesso
- **THEN** vede la propria area personale, e riaprendo l'applicazione da questo browser è riconosciuta (UC8)

#### Scenario: Codice non valido
- **WHEN** si inserisce un codice che non appartiene a nessun partecipante
- **THEN** un messaggio di errore vicino al campo dice che il codice non è valido (UC8)

#### Scenario: Ritorno all'iscrizione
- **WHEN** nella schermata di accesso si tocca il collegamento all'iscrizione
- **THEN** si vede la schermata di iscrizione

### Requirement: Area personale prima dell'estrazione
L'area personale di chi non ha un destinatario SHALL salutare il partecipante per nome e SHALL mostrare il pulsante "Estrai" se le estrazioni sono aperte, oppure un avviso di attesa se sono chiuse (UC2).

#### Scenario: Estrazioni aperte
- **GIVEN** le estrazioni sono aperte e "Anna" non ha estratto
- **WHEN** "Anna" apre l'area personale
- **THEN** vede il saluto con il suo nome e il pulsante "Estrai" (UC2)

#### Scenario: Estrazioni chiuse
- **GIVEN** le estrazioni sono chiuse e "Anna" non ha estratto
- **WHEN** "Anna" apre l'area personale
- **THEN** vede il saluto con il suo nome, un avviso che le estrazioni non sono ancora aperte e nessun pulsante "Estrai" (UC2)

### Requirement: Estrazione
Toccando "Estrai" l'interfaccia SHALL eseguire l'estrazione e SHALL mostrare il destinatario estratto; se l'estrazione non è possibile SHALL mostrare un messaggio che ne spiega il motivo, vicino al pulsante (UC2, UC3).

#### Scenario: Estrazione riuscita
- **GIVEN** le estrazioni sono aperte e ci sono altri partecipanti disponibili
- **WHEN** "Anna" tocca "Estrai"
- **THEN** vede il nome del destinatario estratto, messo in evidenza (UC2, UC3)

#### Scenario: Nessun destinatario disponibile
- **GIVEN** le estrazioni sono aperte e per "Anna" non c'è alcun destinatario disponibile
- **WHEN** "Anna" tocca "Estrai"
- **THEN** un messaggio le dice di attendere che si iscrivano altri partecipanti (RB4)

#### Scenario: Estrazioni chiuse nel frattempo
- **GIVEN** l'area personale mostrava il pulsante "Estrai" e nel frattempo l'admin ha chiuso le estrazioni
- **WHEN** "Anna" tocca "Estrai"
- **THEN** vede l'avviso che le estrazioni non sono aperte, al posto del pulsante (UC2)

### Requirement: Destinatario estratto
L'area personale di chi ha un destinatario SHALL mostrare il nome del destinatario in evidenza, ogni volta che il partecipante la apre (UC3).

#### Scenario: Ritorno dopo l'estrazione
- **GIVEN** "Anna" ha estratto "Luca"
- **WHEN** "Anna" riapre l'applicazione
- **THEN** vede "Luca" come proprio destinatario, e nessun pulsante "Estrai" (UC3, RB3)

#### Scenario: Destinatario rimosso
- **GIVEN** "Anna" aveva estratto "Luca", l'admin ha rimosso "Luca" e le estrazioni sono aperte
- **WHEN** "Anna" riapre l'applicazione
- **THEN** vede l'area personale prima dell'estrazione, con il pulsante "Estrai" (RF1 punto 2)

### Requirement: Server non raggiungibile
Se l'API non risponde l'interfaccia SHALL mostrare un messaggio di errore di rete al posto del contenuto della schermata, o vicino all'azione che lo ha causato.

#### Scenario: Backend spento all'apertura
- **GIVEN** il backend non è raggiungibile
- **WHEN** si apre l'applicazione
- **THEN** si vede un messaggio che il server non è raggiungibile, al posto dell'indicatore di caricamento

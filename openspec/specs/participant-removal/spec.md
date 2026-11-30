# participant-removal Specification

## Purpose

Descrive la rimozione di un partecipante da parte dell'admin, l'annullamento delle estrazioni che lo coinvolgono e l'avviso dei rischi quando la rimozione compromette il gioco.

## Requirements

### Requirement: Rimozione di un partecipante
Il gioco SHALL permettere di rimuovere un partecipante iscritto, in qualsiasi stato delle fasi di iscrizione ed estrazione; il partecipante rimosso non risulta più tra i partecipanti e non può estrarre né essere estratto (UC6, RB5).

#### Scenario: Rimozione senza estrazioni coinvolte
- **GIVEN** "Anna", "Luca" e "Marta" sono iscritti, le estrazioni sono chiuse e nessuno ha estratto
- **WHEN** si rimuove "Marta"
- **THEN** "Marta" non risulta più tra i partecipanti e "Anna" e "Luca" restano iscritti (UC6, RB5)

#### Scenario: Partecipante sconosciuto
- **WHEN** si rimuove una persona non iscritta
- **THEN** la rimozione è rifiutata con un errore e il gioco non cambia (UC6)

#### Scenario: Rimosso non più estraibile
- **GIVEN** le estrazioni sono aperte, "Anna", "Luca", "Marta" e "Paolo" sono iscritti e "Paolo" è stato rimosso
- **WHEN** "Anna" estrae
- **THEN** il suo destinatario non è "Paolo" (RB5)

### Requirement: Annullamento delle estrazioni del partecipante rimosso
Rimuovendo un partecipante X, il gioco SHALL annullare l'estrazione fatta da X, che libera il suo destinatario, e l'estrazione in cui X era stato estratto da un altro partecipante, che torna senza destinatario (RF1).

#### Scenario: Rimosso aveva estratto
- **GIVEN** "Anna" ha estratto "Luca", "Luca" ha estratto "Marta" e "Marta" ha estratto "Anna"
- **WHEN** si rimuove "Anna"
- **THEN** l'estrazione Anna→Luca è annullata e "Luca" torna disponibile per essere estratto (RF1)

#### Scenario: Rimosso era stato estratto
- **GIVEN** "Anna" ha estratto "Luca", "Luca" ha estratto "Marta" e "Marta" ha estratto "Anna"
- **WHEN** si rimuove "Anna"
- **THEN** l'estrazione Marta→Anna è annullata e "Marta" risulta senza destinatario (RF1)

#### Scenario: Nuova estrazione dopo l'annullamento
- **GIVEN** le estrazioni sono aperte e, dopo la rimozione di "Anna" nel caso precedente, "Marta" è senza destinatario
- **WHEN** "Marta" estrae
- **THEN** il suo destinatario è "Luca", l'unico disponibile: lo scambio reciproco con "Luca" è inevitabile e quindi ammesso (RF1, RB4, RB8)

### Requirement: Rimozione sempre consentita
Il gioco SHALL eseguire la rimozione di un partecipante iscritto anche quando compromette il gioco, annullando insieme le estrazioni che lo coinvolgono (RF1, Q5).

#### Scenario: Rimozione che rende il gioco non completabile
- **GIVEN** le estrazioni sono aperte, solo "Anna" e "Luca" sono iscritti, "Anna" ha estratto "Luca" e "Luca" ha estratto "Anna"
- **WHEN** si rimuove "Anna"
- **THEN** "Anna" è rimossa, le due estrazioni sono annullate e "Luca" resta l'unico iscritto, senza destinatario (RF1)

#### Scenario: Partecipante bloccato dopo la rimozione
- **GIVEN** dopo la rimozione del caso precedente "Luca" è l'unico iscritto
- **WHEN** "Luca" tenta di estrarre
- **THEN** l'estrazione è rifiutata con un errore, perché non c'è alcun destinatario disponibile (RB1, RB4)

#### Scenario: Sblocco con una nuova iscrizione
- **GIVEN** "Luca" è bloccato come nel caso precedente e le iscrizioni sono aperte
- **WHEN** si iscrive "Paolo" e "Luca" estrae
- **THEN** il destinatario di "Luca" è "Paolo" (RB4, RB8)

### Requirement: Avviso dei rischi della rimozione
Il gioco SHALL permettere di conoscere i rischi della rimozione di un partecipante senza modificare nulla, così che l'admin possa decidere se confermarla. I rischi sono: il partecipante era già stato estratto da un altro, che dovrà estrarre di nuovo; dopo la rimozione restano meno di 3 partecipanti; dopo la rimozione resta un solo partecipante che deve ancora estrarre ed è anche l'unico estraibile (RF1).

#### Scenario: Nessun rischio
- **GIVEN** "Anna", "Luca", "Marta" e "Paolo" sono iscritti e nessuno ha estratto
- **WHEN** si chiedono i rischi della rimozione di "Paolo"
- **THEN** non risulta alcun rischio (RF1)

#### Scenario: Partecipante già estratto
- **GIVEN** "Anna", "Luca", "Marta" e "Paolo" sono iscritti e "Anna" ha estratto "Luca"
- **WHEN** si chiedono i rischi della rimozione di "Luca"
- **THEN** risulta solo il rischio "già estratto" (RF1)

#### Scenario: Sotto la soglia minima
- **GIVEN** "Anna", "Luca" e "Marta" sono iscritti e nessuno ha estratto
- **WHEN** si chiedono i rischi della rimozione di "Marta"
- **THEN** risulta solo il rischio "sotto la soglia minima" (RF1, RB8)

#### Scenario: Gioco non completabile
- **GIVEN** solo "Anna" e "Luca" sono iscritti, "Anna" ha estratto "Luca" e "Luca" ha estratto "Anna"
- **WHEN** si chiedono i rischi della rimozione di "Anna"
- **THEN** risultano i rischi "già estratto", "sotto la soglia minima" e "gioco non completabile" (RF1)

#### Scenario: La richiesta dei rischi non modifica il gioco
- **GIVEN** "Anna" ha estratto "Luca" e "Luca" ha estratto "Anna"
- **WHEN** si chiedono i rischi della rimozione di "Anna"
- **THEN** "Anna" e "Luca" restano iscritti e le due estrazioni restano valide (RF1)

#### Scenario: Rischi di un partecipante sconosciuto
- **WHEN** si chiedono i rischi della rimozione di una persona non iscritta
- **THEN** la richiesta è rifiutata con un errore (UC6)

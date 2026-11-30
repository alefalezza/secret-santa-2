# Proposal

## Why

Con `domain-core` il dominio sa gestire le fasi del gioco e le iscrizioni, ma non il suo scopo: far estrarre a ciascun partecipante un destinatario nel rispetto delle regole (RB1–RB4, RB8, invarianti I1–I4) e gestire l'uscita di un partecipante a gioco avviato (RF1). È la parte critica del progetto, descritta in `doc/dominio.md` §2–§3, ed è quella in cui l'approccio "ovvio" produce vicoli ciechi.

## What Changes

- Un partecipante può estrarre un destinatario a estrazioni aperte, una sola volta, mai sé stesso e mai qualcuno già estratto da altri; l'estrazione evita sempre i vicoli ciechi (regola dell'ultimo).
- L'estrazione evita lo scambio reciproco (A→B e B→A) quando è possibile, anche evitando di lasciare situazioni in cui diventa obbligato; lo ammette solo quando è l'unico modo di completare il gioco (RB8).
- La scelta tra i candidati validi è delegata a una strategia sostituibile (pattern Strategy), con una sola implementazione (casuale) per ora, ma pronta ad accoglierne altre.
- Il gioco permette di consultare chi ha estratto chi (UC3, UC7).
- Un partecipante può essere rimosso: le estrazioni che lo coinvolgono sono annullate, chi era stato estratto da lui torna estraibile e chi lo aveva estratto torna in grado di estrarre. La rimozione è sempre consentita; prima di eseguirla si possono conoscere i rischi (partecipante già estratto, meno di 3 partecipanti, gioco non completabile), così che l'admin decida (RF1).
- Modello di riferimento: `Assignment` come entità autonoma (versione A di `doc/dominio.md`).
- **Dipende da** `domain-core` (`Game`, `Participant`, fasi, iscrizione).
- **Fuori ambito:** service, API, persistenza, cookie e invalidazione del codice personale del partecipante rimosso (appartengono ai layer superiori), regole sulle iscrizioni durante le estrazioni (Q3 aperta).

## Capabilities

### New Capabilities
- `recipient-draw`: estrazione del destinatario con le regole RB1–RB4 e RB8 e consultazione delle estrazioni (UC2, UC3, UC7).
- `participant-removal`: rimozione di un partecipante, sempre consentita, con annullamento delle estrazioni coinvolte e avviso dei rischi (UC6, RF1, RB5).

### Modified Capabilities

Nessuna: le capability di `domain-core` non cambiano comportamento.

## Impact

- Nuovo codice in `src/backend/app/domain/` (estensione di `Game`, nuove entità e strategie) e relativi test.
- Nessuna nuova dipendenza.
- Nessun impatto su API, frontend o docker.

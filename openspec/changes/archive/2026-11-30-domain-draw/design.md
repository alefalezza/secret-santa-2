# Design

## Context

Questa change estende `Game` e `Participant` introdotti da `domain-core` (fasi, iscrizione, `GameError`) seguendo `doc/dominio.md` §1–§3 e `doc/guidelines.md`. Motivazioni e perimetro sono in `proposal.md`; i requisiti sono nelle specifiche. Il dominio resta Python puro.

## Goals / Non-Goals

**Goals:**
- Tutte le regole di estrazione e rimozione vivono in `Game`; nessun altro codice può violare le invarianti I1–I4.
- La scelta del destinatario è sostituibile senza toccare le regole.

**Non-Goals:**
- Concorrenza, persistenza, service e API: appartengono ai layer successivi.
- Regole sulle iscrizioni durante le estrazioni (Q3 di `doc/requisiti.md`, ancora aperta): `register` resta quello di `domain-core`.

## Decisions

- **Modello A: `Assignment` come entità autonoma** (`dataclass` immutabile con `giver_id` e `receiver_id`), conservata da `Game`. Si sceglie la versione A tra le alternative di `doc/dominio.md`: l'estrazione è un concetto con un nome e un posto proprio, e la rimozione di un'estrazione è la semplice eliminazione di un oggetto. Alternativa B (`receiver_id` in `Participant`): più concisa e garantisce I3 per costruzione, ma mescola identità e stato dell'estrazione.
- **Strategia di scelta (Strategy):** interfaccia `RecipientChooser` (un `Protocol` con un solo metodo che riceve i candidati già validi e ne restituisce uno). Un'unica implementazione, `RandomRecipientChooser` (accetta un `random.Random` opzionale, utile per i test con seme fisso); il pattern resta per poterne aggiungere altre in futuro, e i test possono passare a `Game` una strategia semplice definita nel test stesso. `Game` la riceve nel costruttore, con la casuale come predefinita, così il costruttore di `domain-core` resta valido. Alternativa scartata: far scegliere la strategia anche sulla validità dei candidati, perché una strategia sbagliata violerebbe le invarianti.
- **Calcolo dei candidati in `Game`**, in questo modo: i candidati di `giver` sono i partecipanti non ancora estratti da nessuno, diversi da `giver`, per cui la regola dell'ultimo non crea un vicolo cieco. Si definisce un unico metodo privato che dice se uno stato produce il vicolo cieco: "resta un solo partecipante che deve estrarre e l'insieme dei partecipanti ancora estraibili è esattamente lui". Lo stesso metodo serve per l'estrazione (stato dopo l'estrazione ipotetica) e per l'avviso dei rischi della rimozione (stato dopo la rimozione): una sola regola, due usi.
- **Scambio reciproco (RB8) come preferenza tra i candidati:** dopo il filtro della regola dell'ultimo, `Game` tiene solo i candidati "senza scambio" (il candidato non ha già estratto `giver` e lo stato dopo l'estrazione non contiene uno scambio obbligato), se ce n'è almeno uno; altrimenti tiene tutti i candidati. Un secondo metodo privato dice se uno stato contiene uno scambio obbligato: "restano due partecipanti che devono estrarre e sono esattamente gli unici estraibili" oppure "resta un solo partecipante che deve estrarre e l'unico estraibile lo ha già estratto". La caratterizzazione è stata verificata in modo esaustivo fino a 6 partecipanti (`doc/dominio.md` §2). La preferenza sta in `Game`, non nella strategia, per lo stesso motivo della regola dell'ultimo: è una regola di business. Alternativa scartata: vietare sempre lo scambio, che renderebbe impossibile il gioco con 2 partecipanti e alcune rimozioni. I due metodi privati sono la forma concreta della regola generale di `doc/dominio.md` §2 ("il gioco resta completabile, senza scambi se possibile").
- **Rimozione sempre consentita, rischi in una query separata:** `Game.removal_risks(participant_id)` restituisce l'elenco dei rischi senza modificare nulla; `Game.remove(participant_id)` esegue sempre la rimozione. I rischi sono un `Enum` `RemovalRisk` (`DRAWN_BY_OTHER`, `BELOW_MINIMUM`, `NOT_COMPLETABLE`) e la soglia è la costante `MIN_PARTICIPANTS = 3`. Entrambi i metodi usano un metodo privato che calcola lo stato risultante (partecipanti ed estrazioni rimanenti), così avviso e rimozione non possono divergere. La conferma dell'admin è un passo dell'interfaccia, non del dominio. Alternativa scartata: un parametro `confirm` in `remove` che lancia un errore se ci sono rischi e manca la conferma, perché porterebbe nel dominio un dettaglio di interazione con l'utente.
- **Errori nuovi** derivati da `GameError`: `DrawClosedError`, `ParticipantNotFoundError`, `AlreadyDrewError`, `NoRecipientAvailableError`.
- **Consultazione:** `Game` espone le estrazioni in sola lettura e il destinatario di un partecipante (assente se non ha estratto).
- **Rimozione consentita in ogni stato delle fasi**, anche a estrazioni chiuse, come deciso in Q5 di `doc/requisiti.md`.

## Risks / Trade-offs

- [Un `Game` costruito con una strategia che restituisce un partecipante non tra i candidati] → `Game` verifica che il risultato sia tra i candidati e lancia un errore interno altrimenti; un'asserzione basta, non è un edge case di business.
- [Iscrizione durante le estrazioni (Q3)] → può creare il vicolo cieco dell'ultimo (es. A→B, B→A, poi si iscrive C): C non può estrarre finché non arriva un altro iscritto, e l'estrazione è rifiutata con `NoRecipientAvailableError`. Comportamento voluto in attesa della decisione su Q3.
- [Scambio reciproco inevitabile dopo una rimozione o un'iscrizione tardiva] → ammesso, come prevede RB8 ("se evitabile").
- [Rimozione che rende il gioco non completabile] → il partecipante bloccato riceve `NoRecipientAvailableError` finché non si iscrive qualcun altro; l'admin ne era stato avvisato (`NOT_COMPLETABLE`). Una soluzione automatica è nella proposta `doc/proposta-lista-attesa.md`, fuori da questa change.
- [I rischi possono cambiare tra la richiesta e la rimozione, per operazioni concorrenti] → accettato: l'avviso è informativo e la rimozione resta valida.
- [Distribuzione non uniforme delle assegnazioni complessive] → accettata, non è un requisito.

## Open Questions

- Q2 e Q3 di `doc/requisiti.md` restano aperte; questa change implementa RF1 e Q5 e non decide altro. Eventuali blocchi aggiuntivi (es. vietare le iscrizioni a gioco iniziato) richiederebbero una nuova change.

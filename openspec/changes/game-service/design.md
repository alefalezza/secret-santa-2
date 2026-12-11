# Design

## Context

Il dominio è completo (`Game` con fasi, iscrizione, estrazione, rimozione e rischi), mentre `repositories/`, `adapters/` e `services/` contengono solo la docstring del package. Le scelte di fondo sono già in `doc/dominio.md` §4: un solo `Game`, `GameRepository` con `get()` e `save()`, un lock globale nel service, `get()` in memoria che restituisce lo stesso oggetto. Motivazioni e perimetro sono in `proposal.md`; i requisiti nelle specifiche.

## Goals / Non-Goals

**Goals:**
- Ogni metodo del service è leggibile come la sequenza *carica → dominio → salva*, senza regole di business.
- Il service dipende solo dall'interfaccia `GameRepository`; l'adapter in memoria si sostituisce cambiando solo chi costruisce il service.

**Non-Goals:**
- Traduzione degli errori in codici HTTP, cookie e autenticazione: appartengono all'API.
- Transazioni per l'adapter SQL: punto aperto di `doc/dominio.md` §4, da affrontare con quell'adapter.

## Decisions

- **`GameRepository` come `Protocol`** con `get() -> Game` e `save(game) -> None`, in `repositories/`, come prevedono `doc/guidelines.md` §3 e `doc/dominio.md` §4. Alternativa: classe astratta (ABC); scartata perché il `Protocol` non obbliga gli adapter a ereditare e basta per i type hints.
- **`InMemoryGameRepository`** in `adapters/`: crea un `Game()` nuovo alla costruzione, `get()` restituisce quell'oggetto, `save(game)` conserva il riferimento ricevuto. Lo stesso oggetto, non una copia, come deciso in `doc/dominio.md` §4.
- **`GameService(repository)`** riceve il repository nel costruttore (dependency injection; la composizione avverrà nell'API) e possiede un solo `threading.Lock`. Ogni metodo pubblico esegue tutto dentro `with self._lock:`; i metodi che modificano il gioco chiamano `save()`, quelli di sola lettura no. Il lock è un attributo dell'istanza: è "globale" perché l'applicazione costruirà un solo service.
- **Metodi espliciti, uno per caso d'uso**, ciascuno con il proprio blocco `with`, invece di un helper generico che riceve una funzione (`self._execute(lambda game: ...)`): qualche riga ripetuta, ma ogni metodo si legge da solo, senza lambda, come chiede `doc/guidelines.md` §2 ("preferire la soluzione più leggibile").
- **Identificazione:** le operazioni del partecipante (accesso, estrazione, consultazione del proprio destinatario) ricevono il **codice personale**, perché è ciò che l'API leggerà dal cookie; il service lo traduce nel partecipante con `Game.participant_by_code`. Le operazioni dell'admin (rischi, rimozione) ricevono l'**id** del partecipante, come i metodi di dominio.
- **Valori restituiti immutabili:** il service non restituisce mai l'oggetto `Game`, che fuori dal lock potrebbe essere modificato. Restituisce `Participant`, `Assignment`, liste di `RemovalRisk` (già immutabili) e due piccole `dataclass` congelate per le viste: lo stato pubblico delle fasi (UC4, UC5) e la vista dell'admin con partecipanti ed estrazioni (UC7).
- **Errori:** gli errori del dominio (`GameError` e derivati) attraversano il service senza essere tradotti né catturati; li tradurrà l'API.
- **`Game.participant_by_code(code)`** nel dominio, accanto a `_find`: scorre i partecipanti e lancia `ParticipantNotFoundError` se il codice non esiste, così il codice di un partecipante rimosso cessa di valere senza logica aggiuntiva (RF1).
- **Test dei service con un repository di prova** definito nei test, che conserva una **copia** del gioco: `get()` e `save()` copiano, come farebbe un database. Rispetta l'ordine dei layer dei task (domain, services, adapters) e verifica senza meccanismi aggiuntivi che le operazioni salvino: una modifica non salvata va persa e il test che la osserva fallisce. Alternativa: contare le chiamate a `save()`; scartata perché ridondante con le copie e legata ai dettagli dell'implementazione, non al comportamento. L'adapter in memoria ha poi i suoi test e un test che esegue i casi d'uso con esso: insieme al repository di prova, dimostra che la memorizzazione è sostituibile (`game-storage`).
- **Test di concorrenza con un repository lento:** molti thread estraggono insieme, partendo nello stesso istante (`threading.Barrier`); il repository di prova attende un istante in `get()` per allargare la finestra in cui due operazioni potrebbero intrecciarsi: senza lock, più thread estrarrebbero sulla stessa copia e i salvataggi si sovrascriverebbero. Senza il lock il test fallirebbe in modo affidabile, non solo per caso.

## Risks / Trade-offs

- [Più istanze del service, ciascuna con il proprio lock] → nessuna protezione tra istanze. Mitigazione: l'API costruirà un solo service (sarà un requisito della change dell'API); la docstring del service lo dice.
- [Più processi uvicorn] → il lock in memoria non basta. Accettato: si assume un solo processo (`doc/dominio.md` §4), come nell'ambiente Docker.
- [`get()` restituisce l'oggetto vivo] → una modifica fuori dal service lo cambierebbe. Mitigazione: il service non espone mai `Game` (vedi Decisions).
- [Un test di concorrenza può passare per caso] → mitigato dal repository lento; resta comunque un test probabilistico, da leggere insieme al lock nel codice.

# Domain design e analisi tecnica

> Bozza. Traduce i requisiti (`requisiti.md`) in un modello di dominio e in scelte tecniche, rispettando le `guidelines.md`. Questo documento, insieme agli altri in `doc/`, è il contesto da cui si scrivono le spec OpenSpec.

## 1. Modello di dominio

Il dominio è Python puro (nessun framework). Il concetto centrale è `Game`, l'**aggregate root**: l'unico oggetto attraverso cui si modificano partecipanti ed estrazioni. Tutte le regole di business (RB1–RB8, RF1) vivono qui, così nessun'altra parte del codice può violarle.

```mermaid
classDiagram
    class Game {
        +bool registration_open
        +bool draw_open
        +register(name) Participant
        +participant_by_code(code) Participant
        +draw(giver_id) Participant
        +removal_risks(participant_id) list
        +remove(participant_id)
        +set_registration_open(is_open)
        +set_draw_open(is_open)
    }
    class Participant {
        +str id
        +str name
        +str code
    }
    class Assignment {
        +str giver_id
        +str receiver_id
    }
    Game "1" *-- "0..*" Participant
    Game "1" *-- "0..*" Assignment
    Assignment --> Participant : giver
    Assignment --> Participant : receiver
```

- `Participant`: identità del partecipante. `code` è il codice personale (requisiti §6). `Game.participant_by_code(code)` trova il partecipante a partire dal codice (UC8 e riconoscimento tramite cookie) e lancia `ParticipantNotFoundError` se il codice non esiste: così il codice di un partecipante rimosso cessa di essere valido (RF1).
- `Assignment`: l'associazione prodotta da un'estrazione ("`giver` fa il regalo a `receiver`").
- L'admin **non** è nel dominio: è un concetto di accesso (layer `api`), non un partecipante (RB7).

### Alternative di modellazione: dove si registra l'estrazione

Il risultato di un'estrazione ("`giver` fa il regalo a `receiver`") si può rappresentare in due modi. Gli studenti sono invitati a confrontarli **prima** di vedere la scelta di riferimento. Il resto di questo documento (§2–§5) e il vocabolario sono scritti per la **versione A**; se in aula si sceglie la B, vanno riviste le sezioni 1–3 e i test.

**Versione A – `Assignment` come entità autonoma** (quella descritta sopra)

```mermaid
classDiagram
    class Game
    class Participant {
        +str id
        +str name
        +str code
    }
    class Assignment {
        +str giver_id
        +str receiver_id
    }
    Game "1" *-- "0..*" Participant
    Game "1" *-- "0..*" Assignment
```

**Versione B – l'estrazione registrata nel `Participant`**

```mermaid
classDiagram
    class Game
    class Participant {
        +str id
        +str name
        +str code
        +str receiver_id (nullable)
    }
    Game "1" *-- "0..*" Participant
```

Qui `receiver_id` è vuoto finché il partecipante non ha estratto.

| Criterio | A: `Assignment` autonomo | B: `receiver_id` in `Participant` |
|---|---|---|
| Quantità di codice | Una classe in più, con la sua gestione | Più conciso |
| Coesione di `Participant` | Solo identità (`id`, `name`, `code`) | Mescola identità e stato dell'estrazione |
| I3 (un solo destinatario per estrattore) | Va controllata dal codice (nessun `Assignment` con quel `giver`) | Garantita dalla struttura: un campo contiene un solo valore |
| I2 (un destinatario estratto una volta sola) | Va controllata dal codice | Va controllata dal codice (nessun altro `Participant` con quel `receiver_id`) |
| "Chi ha estratto `x`?" (serve in RF1) | Ricerca tra gli `Assignment` per `receiver_id` | Ricerca tra i partecipanti per `receiver_id`: stessa complessità, ma l'informazione è meno visibile nel modello |
| Annullare un'estrazione | Si elimina un `Assignment` | Si azzera un campo di un `Participant` |
| Leggibilità del dominio | L'estrazione è un concetto con un nome e un posto proprio | L'estrazione è un attributo: il concetto non compare nel vocabolario |
| Persistenza SQL | Tabella `assignments` con `UNIQUE` su `giver_id` e su `receiver_id` | Colonna `receiver_id` autoriferita con `UNIQUE` |
| Impatto di future evoluzioni sull'estrazione (es. aggiungere data o stato) | Si aggiunge un campo ad `Assignment` | Si aggiunge un campo a `Participant`, che cresce con concetti diversi |

**Domande per la discussione:** quali invarianti vogliamo che la struttura dati renda impossibili da violare, e quali preferiamo verificare nel codice? Quanto conta avere un nome per il concetto "estrazione"? Il risparmio di una classe giustifica la perdita di coesione?

### Vocabolario (nomi inglesi usati nel codice)

| Italiano | Codice |
|---|---|
| partecipante | `Participant` |
| estrazione / associazione | `Assignment` |
| chi estrae (fa il regalo) | `giver` |
| chi viene estratto (riceve il regalo) | `receiver` |
| iscrizioni aperte / estrazioni aperte | `registration_open` / `draw_open` |

### Invarianti

Devono essere vere **dopo ogni operazione** su `Game` e sono la base dei test.

| ID | Invariante | Regola |
|---|---|---|
| I1 | Nessun `Assignment` con `giver == receiver` | RB1 |
| I2 | Ogni partecipante compare come `receiver` in al più un `Assignment` | RB2 |
| I3 | Ogni partecipante compare come `giver` in al più un `Assignment` | RB3 |
| I4 | `giver` e `receiver` di ogni `Assignment` sono partecipanti presenti nel gioco | RB5 |
| I5 | I nomi dei partecipanti sono univoci | UC1 |

### Errori di dominio

Eccezioni specifiche, lanciate dal dominio e tradotte in codici HTTP dal layer `api`:
`RegistrationClosedError`, `DrawClosedError`, `DuplicateNameError`, `ParticipantNotFoundError`, `AlreadyDrewError`, `NoRecipientAvailableError`.

## 2. L'estrazione

È il cuore del progetto. L'approccio "ovvio" (estrarre a caso tra gli altri e riprovare) non basta.

**Il problema.** Con A, B, C: se A→B e B→A, resta C, che può estrarre solo sé stesso (RB1) perché nessun altro è libero. Il gioco è in un vicolo cieco (viola RB4). Non si risolve riprovando: bisogna **non arrivarci**.

**La regola generale.** Un'estrazione è ammessa solo se, dopo di essa, **il gioco si può ancora completare**; tra le estrazioni ammesse si preferiscono quelle dopo cui si può completare **senza nuovi scambi reciproci** (RB8). In pratica la regola conta solo verso la fine: finché restano più di 3 destinatari liberi, ogni candidato la rispetta. La regola dell'ultimo e i casi di scambio obbligato descritti sotto sono la stessa regola scritta caso per caso, ed è questa la forma da implementare: l'equivalenza è stata verificata in modo esaustivo su tutti gli stati possibili fino a 6 partecipanti (anche dopo rimozioni), e con tutti gli iscritti presenti dall'inizio non si arriva mai a un vicolo cieco né a uno scambio, per 3–7 partecipanti.

**Lettura come grafo** (proposta in aula da Giovanni). Le estrazioni formano cicli chiusi e catene aperte; a gioco finito restano solo cicli, ciascuno con almeno 3 persone (salvo scambi inevitabili). La regola generale diventa: un'estrazione non deve lasciare **1** persona fuori dai cicli chiusi (vicolo cieco) e, se possibile, non deve chiudere un ciclo da 2 né lasciarne fuori **2** (scambio obbligato). Dettagli in `algoritmo-estrazione.md` §4.7.

**La regola dell'ultimo.** Un'estrazione è ammessa solo se, dopo, **non resta un solo partecipante che deve ancora estrarre ed è anche l'unico che può ancora essere estratto**: dovrebbe estrarre sé stesso. Se non si verifica questa situazione, il gioco può sempre essere completato.

**Evitare lo scambio reciproco (RB8).** Se A ha estratto B, B non dovrebbe estrarre A. Escludere solo quel candidato non basta: bisogna anche non creare situazioni in cui lo scambio diventa **obbligato**. Sono due:
- restano **due** partecipanti che devono ancora estrarre e sono anche gli unici estraibili: possono solo estrarsi a vicenda;
- resta **un solo** partecipante X che deve estrarre, l'unico estraibile è Y, e Y ha già estratto X.

Se non si verifica nessuna delle due, il gioco può sempre essere completato senza scambi. Quindi, con tutti gli iscritti presenti dall'inizio e almeno 3 partecipanti, non si avranno mai scambi reciproci. Uno scambio può restare inevitabile solo con 2 partecipanti, oppure dopo una rimozione o un'iscrizione tardiva: in quei casi RB4 prevale e lo scambio è ammesso.

**Algoritmo** per un partecipante `giver` (diagramma, formulazione matematica ed esempi svolti in `algoritmo-estrazione.md`):
1. Verifica le precondizioni: estrazioni aperte, `giver` presente nel gioco, `giver` non ha già estratto.
2. Candidati: i partecipanti non ancora estratti da nessuno, diversi da `giver`, che rispettano la regola dell'ultimo.
3. Tra i candidati, se ce n'è almeno uno, tieni solo quelli **senza scambio**: che non hanno già estratto `giver` e che non lasciano uno scambio obbligato. Se non ce ne sono, restano tutti i candidati del passo 2.
4. Se non ci sono candidati: `NoRecipientAvailableError`. Altrimenti ne sceglie uno a caso.
5. Registra l'`Assignment`.

**Strategia di scelta (pattern Strategy).** Il passo 4, "scegli un candidato", è una politica sostituibile: nel dominio si definisce un'interfaccia `RecipientChooser` con un solo metodo, che riceve i candidati già validi e ne restituisce uno. Per ora esiste una sola implementazione, `RandomRecipientChooser` (accetta un generatore di numeri casuali con seme fisso, per rendere ripetibili i test); altre si potranno aggiungere in futuro senza modificare `Game`. `Game` riceve la strategia alla creazione.

Il confine è importante: **le regole restano in `Game`** (precondizioni, regola dell'ultimo, scambio reciproco, calcolo dei candidati). La strategia sceglie solo *tra candidati già validi*, quindi qualunque implementazione rispetta le invarianti. Il pattern serve perché l'algoritmo di scelta può cambiare in futuro; qui lo si introduce anche a scopo didattico, più che per una necessità immediata.

### Esempio con 3 partecipanti (A, B, C)

| Passo | Estrae | Candidati | Motivo |
|---|---|---|---|
| 1 | A | B, C | entrambi vanno bene |
| 2 | B (dopo A→B) | solo C | con B→A resterebbe C, che può estrarre solo sé stesso: A è scartato |
| 3 | C (dopo A→B, B→C) | A | è l'unico libero |

### Esempio con 5 partecipanti (A, B, C, D, E)

Dopo A→B e B→C tocca a C. I candidati del passo 2 sono A, D ed E. Ma se C estrae A il "giro" A→B→C→A si chiude e restano D ed E, che possono solo estrarsi a vicenda: A è scartato al passo 3, e C estrae D o E.

### Casi limite documentati

- Un solo partecipante con estrazioni aperte: `NoRecipientAvailableError`.
- Due soli partecipanti: lo scambio reciproco è inevitabile ed è ammesso (RB4 prevale su RB8).
- Se si iscrive un nuovo partecipante a estrazioni aperte può crearsi proprio la situazione dell'ultimo (es. A→B, B→A, poi si iscrive C): C non può estrarre finché non si iscrive qualcun altro. È il punto aperto Q3 dei requisiti: bloccare le iscrizioni a gioco iniziato, o accettare l'attesa?

## 3. Rimozione di un partecipante (RF1)

La rimozione è **sempre consentita**; se compromette il gioco, l'admin ne è avvisato prima (RF1 punto 4). Per questo le operazioni sono due, separate:

`Game.removal_risks(x)`: **non modifica nulla**. Calcola lo stato che risulterebbe dalla rimozione e restituisce l'elenco dei rischi (vuoto se non ce ne sono):
- `DRAWN_BY_OTHER`: `x` era già stato estratto, quindi chi l'aveva estratto dovrà estrarre di nuovo;
- `BELOW_MINIMUM`: restano meno di 3 partecipanti (`MIN_PARTICIPANTS`);
- `NOT_COMPLETABLE`: si crea la situazione dell'ultimo (§2).

`Game.remove(x)`: toglie `x` ed elimina gli `Assignment` con `x` come `giver` o come `receiver` (chi aveva estratto `x` deve estrarre di nuovo; chi era stato estratto da `x` torna disponibile). Fallisce solo se `x` non esiste.

Entrambe usano lo stesso metodo privato che calcola lo stato risultante, così avviso e rimozione non possono divergere. Il dominio non sa nulla di "conferme": è il frontend a mostrare i rischi e a chiedere conferma all'admin prima di chiamare la rimozione.

Se la rimozione crea la situazione dell'ultimo, il partecipante bloccato riceve `NoRecipientAvailableError` quando prova a estrarre; si sblocca quando si iscrive qualcun altro (con le iscrizioni aperte). La proposta di lista d'attesa (`proposta-lista-attesa.md`) risolverebbe il caso in modo automatico.

## 4. Architettura tecnica

Il layering è descritto in `guidelines.md` §3. Il disegno d'insieme è in `doc/diagrams/architettura.excalidraw` (modificabile su [excalidraw.com](https://excalidraw.com)), con l'export `architettura.svg` accanto.

![Architettura a strati](diagrams/architettura.svg)

### Componenti

| Layer | Contenuto | Note |
|---|---|---|
| `domain` | `Game`, `Participant`, `Assignment`, errori | Puro, nessun import da framework |
| `repositories` | interfaccia `GameRepository`: `get() -> Game`, `save(game)` | `Protocol` |
| `adapters` | `InMemoryGameRepository`; poi `SqlAlchemyGameRepository` | Modelli ORM e mapping stanno solo qui |
| `services` | `GameService`: un metodo per caso d'uso (iscrizione, estrazione, rimozione, aperture/chiusure, consultazione) | Carica `Game`, chiama il dominio, salva |
| `api` | Router FastAPI, schemi Pydantic, dipendenze (`Depends`) per autenticazione e service | Nessuna regola di business |

C'è **un solo `Game`** (una sola partita): il repository ne gestisce uno.

`InMemoryGameRepository.get()` restituisce **lo stesso oggetto** `Game` che conserva, non una copia: è la soluzione più semplice e basta, perché i metodi di `Game` controllano tutte le condizioni prima di modificare lo stato (un errore non lascia modifiche a metà) e il lock del service serializza le operazioni. Il service chiama comunque `save()` dopo ogni modifica, così il codice resta valido quando arriverà un adapter che salva davvero (SQL).

### Ambiente di sviluppo

L'ambiente è descritto in `guidelines.md` §5 e avviato con `docker compose up`. Sorgente: `doc/diagrams/ambiente-docker.excalidraw`.

![Ambiente di sviluppo Docker](diagrams/ambiente-docker.svg)

### Concorrenza

Due estrazioni simultanee non devono violare I2 e I3 (requisiti §7). Ogni operazione del service è una sequenza *carica → modifica → salva*: se due richieste si intrecciano, entrambe possono calcolare i candidati prima che l'altra registri la propria estrazione, e lo stesso destinatario viene estratto due volte (o un'estrazione va persa). In aula è uno scenario realistico: all'apertura delle estrazioni molti partecipanti premono "Estrai" insieme.

**Decisione: un unico lock globale nel service.** `GameService` possiede un solo `threading.Lock` e ogni suo metodo, letture comprese, esegue l'intera sequenza *carica → modifica → salva* dentro il lock. Così le operazioni sul gioco avvengono una alla volta, e una lettura non vede mai uno stato a metà modifica (es. durante una rimozione, RF1).

- **Perché un solo lock:** c'è un solo `Game`, quindi non c'è nulla da proteggere separatamente; un solo lock è la soluzione più semplice da leggere e da spiegare.
- **Ipotesi:** l'applicazione gira in **un solo processo** (un solo worker uvicorn), come nell'ambiente Docker di sviluppo. Con più processi un lock in memoria non protegge nulla.
- **Compromesso accettato:** serializzare tutte le operazioni rallenta solo in teoria; con i numeri di un gioco in aula non ha effetti visibili.
- **Punto aperto (adapter SQL):** con SQLAlchemy l'atomicità passerà a una transazione del database, e va deciso come farlo senza modificare il service (guidelines §3). Si affronta quando si scrive quell'adapter.

### Persistenza

Il service dipende dall'interfaccia, non dall'implementazione. Passare da memoria a SQLAlchemy/SQLite significa solo scrivere il nuovo adapter e cambiare dove si costruisce il service (composizione in `api`); dominio, service e api restano invariati. Il dominio non conosce l'ORM: l'adapter traduce tra modelli ORM e oggetti di dominio.

### API HTTP

La fonte di verità dell'API è il contratto **`api/openapi.yaml`** (approccio API-first, `guidelines.md` §5 e §7): si scrive e si approva prima del codice, e da esso si generano i modelli Pydantic del backend e il client del frontend. La tabella seguente è solo un riassunto per orientarsi; in caso di differenze vale il contratto.

| Metodo e percorso | Caso d'uso | Autenticazione |
|---|---|---|
| `GET /game` | stato pubblico (`registration_open`, `draw_open`) | nessuna |
| `POST /participants` | UC1 iscrizione: restituisce `code`, imposta il cookie | nessuna |
| `POST /session` | UC8 accesso col codice, imposta il cookie | nessuna |
| `GET /me` | UC3 partecipante e proprio destinatario (`null` se non ha estratto) | cookie partecipante |
| `POST /me/draw` | UC2 estrazione | cookie partecipante |
| `POST /admin/login` | accesso admin | credenziali predefinite |
| `GET /admin/game` | UC7 partecipanti ed estrazioni | admin |
| `PUT /admin/registration` | UC4 `{"open": bool}` | admin |
| `PUT /admin/draw` | UC5 `{"open": bool}` | admin |
| `GET /admin/participants/{id}/removal-risks` | UC6 rischi della rimozione, da mostrare prima della conferma | admin |
| `DELETE /admin/participants/{id}` | UC6 rimozione (sempre eseguita) | admin |

Traduzione degli errori di dominio: non trovato → `404`; operazione non consentita dallo stato del gioco (iscrizioni/estrazioni chiuse, già estratto, nessun destinatario, nome duplicato) → `409`; non autenticato → `401`.

Il corpo di ogni errore contiene, oltre al messaggio (`detail`), un **codice d'errore** (`error_code`, nome scelto per non confonderlo con il `code` personale del partecipante) che identifica la causa: lo stesso codice di stato può avere cause diverse (es. `409` per iscrizioni chiuse e per nome già in uso), e il frontend deve mostrare messaggi diversi senza dedurre la causa dallo stato del gioco. I codici sono un elenco chiuso nel contratto: uno per ogni errore di dominio (`registration_closed`, `duplicate_name`, `draw_closed`, `already_drew`, `no_recipient_available`, `participant_not_found`) più `not_authenticated` e `invalid_credentials` per l'accesso.

### Identificazione (cookie)

- Il cookie del partecipante contiene il suo `code`; è impostato con `HttpOnly` (non leggibile da JavaScript) e `SameSite=Lax`. Con questa scelta, "accedere col codice" (UC8) significa solo far impostare al server lo stesso cookie.
- Il cookie dell'admin si imposta dopo `POST /admin/login`, con credenziali lette da variabili d'ambiente (default per lo sviluppo, vedi `guidelines.md` §5). Contiene un **hash della password combinata con un salt** (HMAC, con il salt come chiave): il server calcola lo stesso valore all'avvio e, a ogni richiesta admin, lo confronta con quello del cookie. Il salt (`ADMIN_SALT`) è segreto come la password: senza di esso, con una password nota come quella di sviluppo, il cookie sarebbe facile da costruire. Un hash non si decifra: il cookie non contiene la password, ma un valore che solo chi conosce password e salt può calcolare.
- L'autenticazione è una dipendenza FastAPI (`Depends`) riusata dagli endpoint: nessun controllo duplicato nei singoli handler.

> Limiti del cookie admin: ha sempre lo stesso valore e non scade, quindi chi lo copia resta admin finché non cambiano password o salt; non c'è un logout lato server (si cancella solo il cookie nel browser). Accettabile per un gioco in aula, **non** per un sistema reale.

### Frontend

React + TypeScript minimale, **solo mobile**. Parla con l'API solo attraverso il client generato da `api/openapi.yaml`; nessuna logica di dominio. I testi mostrati all'utente sono in italiano e stanno tutti in `src/frontend/src/texts.ts` (`guidelines.md` §1).

L'interfaccia copre tutti i casi d'uso:

| Area | Schermata | Casi d'uso |
|---|---|---|
| Partecipante | Iscrizione | UC1 |
| Partecipante | Codice personale con pulsante "Copia negli appunti" (mostrato una sola volta) | UC1 |
| Partecipante | Accesso con il codice personale | UC8 |
| Partecipante | Area personale: estrai, oppure vedi il destinatario estratto (chi ha perso il destinatario per una rimozione torna a "estrai", RF1 punto 2) | UC2, UC3 |
| Admin | Login | — |
| Admin | Pannello: apertura/chiusura di iscrizioni ed estrazioni, elenco dei partecipanti e delle estrazioni | UC4, UC5, UC7 |
| Admin | Rimozione di un partecipante: rischi, poi conferma | UC6, RF1 punto 4 |

Il design si realizza prima del codice, in Penpot: l'agente ne genera una prima versione a partire dalle spec e da `doc/design/brief.md`, un designer la rivede, e il codice React si scrive a partire dal design approvato. Brief, sorgente ed export per schermata stanno in `doc/design/` (processo in `guidelines.md` §5 e §7).

## 5. Strategia di test

| Livello | Cosa si verifica | Strumenti |
|---|---|---|
| Dominio | Invarianti I1–I5 dopo ogni operazione; estrazione con n = 0, 1, 2, 3; nessuno scambio reciproco con n ≥ 3 (RB8); RF1 (rimozione di chi ha estratto, di chi è stato estratto, di entrambi; rischi segnalati per ciascun caso) | `pytest`, generatore casuale con seme fisso |
| Service | Casi d'uso con repository in memoria; atomicità sotto concorrenza: molti thread estraggono insieme e alla fine I2 e I3 valgono | `pytest`, thread |
| API | Codici di risposta, cookie, autorizzazioni | `pytest` + `TestClient` di FastAPI |

Test di proprietà utile in aula: con molti seed casuali, simulare partite complete e verificare che il gioco arrivi sempre in fondo con le invarianti rispettate e che il risultato sia fatto solo di cicli con almeno 3 persone (lettura come grafo, §2).

## 6. Decisioni e punti aperti

| Tema | Decisione |
|---|---|
| Stack | Python 3.12, FastAPI, pytest; React + Vite + TypeScript, React Router, Vitest |
| API | API-first: contratto `api/openapi.yaml` (in inglese); modelli Pydantic del backend (router scritti a mano, con un test di conformità al contratto) e client frontend generati con openapi-generator e committati |
| Cookie admin | HMAC della password con il salt `ADMIN_SALT` (§4, Identificazione) |
| Interfaccia | Solo mobile, tutti i casi d'uso; design in Penpot (con MCP), rivisto da un designer, salvato in `doc/design/`; testi in italiano in `texts.ts` |
| Node | Requisito dell'host (ultima LTS) per strumenti e frontend; Python solo in Docker |
| Persistenza | Repository in memoria; adapter SQLAlchemy/SQLite sostituibile |
| Partita | Una sola |
| Estrazione | Candidato scelto da una strategia sostituibile (`RecipientChooser`) tra quelli che lasciano il gioco completabile, preferibilmente senza scambi (regola generale, §2) |
| Concorrenza | Un unico lock globale nel `GameService` attorno a ogni operazione, letture comprese; un solo processo (§4). Con l'adapter SQL si deciderà come passare alle transazioni |
| Q2, Q3 (requisiti §8) | Ancora aperte: l'impatto sul dominio è descritto in §2 e §3 |
| Q5 (requisiti §8) | Rimozione sempre consentita, con avviso: `removal_risks` separato da `remove` (§3) |

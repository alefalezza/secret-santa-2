# Design

## Context

Il progetto contiene solo lo scaffolding (`src/backend/app/domain/` è vuoto, con la sola docstring del package). Questa change introduce le prime classi di dominio seguendo `doc/dominio.md` §1 (`Game` come aggregate root, `Participant`) e `doc/guidelines.md` (dominio in Python puro, codice in inglese, commenti concisi). Le motivazioni sono in `proposal.md`.

## Goals / Non-Goals

**Goals:**
- `Game` è l'unico punto d'accesso alle regole: nessun altro codice modifica direttamente fasi o partecipanti.
- Il dominio non importa nulla da FastAPI, SQLAlchemy o altri framework: solo libreria standard.

**Non-Goals:**
- `Assignment`, estrazione e rimozione, compresa l'interfaccia della strategia di scelta del destinatario (pattern Strategy, vedi `doc/dominio.md` §2): riguardano `domain-draw`. Le scelte di modellazione A/B di `doc/dominio.md` restano aperte, quindi qui non si introduce nessuno dei due modelli.
- Repository, service, concorrenza: arriveranno con i layer superiori.

## Decisions

- **`Game` con due flag booleani** (`registration_open`, `draw_open`) invece di una enumerazione degli stati: gli interruttori sono indipendenti (RB6) e le 4 combinazioni vengono gratis, senza transizioni da mantenere. Alternativa scartata: enum con 4 stati e tabella delle transizioni, più codice senza benefici.
- **`Participant` come oggetto immutabile** (`dataclass` con `frozen=True`) con `id`, `name`, `code`: è un dato, non ha comportamento. Alternativa: classe con setter; scartata perché nessuna regola richiede di modificarlo.
- **Metodi espliciti** `set_registration_open(is_open)` e `set_draw_open(is_open)` come in `doc/dominio.md` (il parametro non si chiama `open` per non nascondere la funzione built-in), invece di scrivere gli attributi dall'esterno: il punto d'accesso resta `Game`, e le regole future (es. RF1) hanno un posto dove agganciarsi.
- **`id` e codice personale generati dal gioco con la libreria standard** (`uuid.uuid4()` e `secrets.token_urlsafe()`), senza controllare le collisioni: la probabilità è trascurabile e un controllo sarebbe un edge case non documentato. I test verificano solo che i codici siano non vuoti e diversi tra loro.
- **Errori specifici** `RegistrationClosedError` e `DuplicateNameError` (da `doc/dominio.md`), derivati da una base comune `GameError`, così il layer API potrà tradurli in modo uniforme.
- **Nome confrontato così com'è:** il confronto per l'univocità è esatto, senza normalizzare maiuscole o spazi (vedi Open Questions).

## Risks / Trade-offs

- [`Game` espone la lista dei partecipanti] → ritorna una copia di sola lettura (tupla) per non permettere modifiche esterne.
- [Collisione dei codici personali] → accettata, probabilità trascurabile; da rivedere se il codice diventasse breve o ripetibile.
- [Nessuna validazione del nome (vuoto, solo spazi, maiuscole)] → non è richiesta da `doc/`; è una scelta consapevole, non una dimenticanza.

## Open Questions

- Il nome deve essere confrontato ignorando maiuscole/minuscole e spazi ("Anna" = "anna ")? E un nome vuoto è ammesso? `doc/requisiti.md` non lo dice. Si può decidere dopo senza cambiare la struttura: sarebbe un nuovo requisito con la sua spec.

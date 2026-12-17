# Secret Santa – contesto per l'agente

Progetto didattico (corso di ingegneria del software): applicazione web Secret Santa con backend Python/FastAPI e frontend React. Il codice è **materiale di studio** per studenti con conoscenze base di Python: deve essere semplice, leggibile e spiegabile.

## Prima di fare qualsiasi cosa, leggi

- `doc/requisiti.md`: attori, casi d'uso, regole di business (RB), requisito RF1, stati del gioco, identificazione con codice e cookie.
- `doc/dominio.md`: modello di dominio, invarianti, algoritmo di estrazione, architettura tecnica, API.
- `doc/guidelines.md`: lingua, principi per il codice, layering, struttura del repo, test, flusso di lavoro.

Quello che non è scritto in `doc/` non va inventato: se manca un'informazione o due documenti si contraddicono, **chiedi** invece di scegliere.

## Regole essenziali (dettagli in `doc/guidelines.md`)

- **Lingua:** documentazione (`doc/`, `openspec/`, commit) in italiano; tutto il contenuto di `src/` (nomi, commenti, docstring, errori, test) in inglese.
- **Architettura a strati:** `domain` → `services` → `repositories` (interfacce) ← `adapters`; `api` solo traduzione HTTP. Nessuna regola di business fuori da `domain`.
- **Codice:** design pattern appropriati, ma solo logica base; edge case solo se documentati in `doc/` o nelle spec; type hints; commenti concisi sul *perché*; niente funzionalità speculative.
- **Test:** `pytest`, un test per ogni invariante e per ogni bug corretto.
- **Ambiente:** Docker (`docker compose`) per eseguire applicazione e test; Node (ultima LTS, `.nvmrc`) è installato sull'host per gli strumenti e il frontend; Python solo in Docker, non assumerlo installato in locale.

## Flusso di lavoro

1. Documentazione in `doc/` (use case e scelte architetturali) prima di ogni spec.
2. Spec con OpenSpec (`openspec/`): proposal → spec → tasks → apply → verify → archive.
3. Il codice generato va letto e compreso prima del commit.

## Commit

Questo branch (`develop-demo`) è la guida del docente: la storia dei commit segue il flusso della lezione. **Non committare senza il via libera esplicito dell'utente**; un commit per passo logico, messaggio in italiano in stile conventional commits.

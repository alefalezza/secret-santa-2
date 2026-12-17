# Design

## Context

Il `GameService` espone un metodo per caso d'uso e restituisce solo valori immutabili (`Participant`, `Assignment`, `RemovalRisk`, `GameState`, `AdminView`); gli errori del dominio (`GameError` e derivati) lo attraversano senza essere tradotti. L'API oggi ha solo `GET /health`, scritto a mano. Il frontend raggiunge il backend tramite il proxy Vite (`/api` → backend, prefisso rimosso), quindi browser e API sono sulla stessa origine e i cookie funzionano senza CORS. Le scelte di fondo (API-first, openapi-generator, codice generato committato, cookie) sono in `doc/guidelines.md` §5 e §7 e in `doc/dominio.md` §4; perimetro e motivazioni in `proposal.md`.

## Goals / Non-Goals

**Goals:**
- Il contratto `api/openapi.yaml` è l'unica descrizione dell'API: endpoint, schemi, cookie e codici di risposta si leggono lì, e il codice HTTP del backend ne deriva.
- Il codice scritto a mano in `app/api/` è solo traduzione: legge l'input, chiama un metodo del service, costruisce la risposta. Si legge senza conoscere il codice generato.
- Rigenerare gli stub non tocca il codice scritto a mano.

**Non-Goals:**
- Verifiche automatiche di conformità tra contratto e implementazione oltre a quelle date dalla generazione stessa e dai test API.
- Personalizzare i template di openapi-generator (solo se lo spike lo rende indispensabile, vedi Risks).

## Decisions

### Contratto

- **OpenAPI 3.0.3**, non 3.1: è la versione supportata meglio da openapi-generator, sia per `python-fastapi` sia per `typescript-fetch`.
- **Un solo file**, `api/openapi.yaml`, senza `$ref` verso file esterni: si legge dall'inizio alla fine, e il contratto è abbastanza piccolo.
- **Endpoint** come nel riassunto di `doc/dominio.md` §4, più `GET /health`. I percorsi non hanno il prefisso `/api`: lo aggiunge e lo toglie il proxy Vite.
- **Schemi di risposta senza il codice personale**, tranne la risposta all'iscrizione (UC1, mostrato una sola volta). In particolare la vista dell'admin (UC7) espone `id` e `name` dei partecipanti, non `code`: chi conosce il codice può agire come quel partecipante. Alternativa: riusare lo stesso schema `Participant` ovunque; scartata per non esporre i codici.
- **Rischi della rimozione** come enum di stringhe (`drawn_by_other`, `below_minimum`, `not_completable`), gli stessi valori di `RemovalRisk`.
- **Cookie descritti come `securitySchemes`** di tipo `apiKey` `in: cookie` (`participant_code` e `admin_session`), applicati agli endpoint che li richiedono; gli endpoint che impostano un cookie documentano l'header `Set-Cookie` nella risposta. Così il contratto dice chiaramente quali endpoint sono protetti, e openapi-generator genera le dipendenze di sicurezza.
- **Codici di stato:** `201` per l'iscrizione, `204` per la rimozione e per il login admin, `200` altrove; errori `401`, `404`, `409` come da `doc/dominio.md` §4.
- **Corpo degli errori uniforme**, schema `Error`: `{"detail": "<messaggio in inglese>", "error_code": "<codice>"}`. `error_code` è un enum chiuso (`registration_closed`, `duplicate_name`, `draw_closed`, `already_drew`, `no_recipient_available`, `participant_not_found`, `not_authenticated`, `invalid_credentials`), così il client generato lo tipizza e il frontend sceglie il messaggio senza dedurre la causa (`doc/dominio.md` §4). `detail` resta per chi legge le risposte a mano (es. in `/docs`); il frontend non lo mostra. Il nome `error_code` evita la confusione con il `code` personale. Alternativa: solo `detail`; scartata perché `409` ha cinque cause diverse che l'interfaccia deve distinguere.

### Generazione e struttura del backend

- **Generazione con un servizio Compose dedicato**, `openapi-generator`, attivo solo con un profilo (`profiles: [tools]`) e con l'immagine `openapitools/openapi-generator-cli` a **versione fissata**. Si lancia con `docker compose run --rm openapi-generator` (uguale su Windows, macOS e Linux) e non parte con `docker compose up`. Alternativa: uno script shell con `docker run`; scartata perché su Windows richiederebbe una variante PowerShell.
- **Solo ciò che serve viene generato** in `src/backend/app/api/generated/`: router (`apis/`), classi base astratte e modelli Pydantic (`models/`), dipendenze di sicurezza. Il resto (`main.py`, `Dockerfile`, `pyproject.toml`, test d'esempio) è escluso con `.openapi-generator-ignore`, perché l'applicazione ha già i suoi.
- **Implementazioni in `app/api/`**, una sottoclasse per ogni classe base generata (per gruppo di endpoint: partecipante, admin, gioco). I router generati istanziano la sottoclasse registrata e ne chiamano il metodo.
- **Composizione in un modulo dedicato** (`app/api/composition.py`): costruisce *una sola volta* l'`InMemoryGameRepository`, il `GameService` (un solo service, come richiesto dal design di `game-service`) e l'hash atteso del cookie admin. I router generati istanziano le implementazioni senza argomenti, quindi l'iniezione nel costruttore non è possibile: le implementazioni prendono il service da questo modulo. È l'unico punto da cambiare per passare all'adapter SQL (`doc/guidelines.md` §3).
- **`main.py`** crea l'app FastAPI, include i router generati e registra i gestori di errore. Il vecchio `app/api/health.py` sparisce: `GET /health` passa dal contratto come gli altri endpoint.

### Cookie

- **Impostazione del cookie:** la sottoclasse restituisce una `JSONResponse` (o `Response`) costruita a mano, con il corpo previsto dal contratto, e chiama `set_cookie(..., httponly=True, samesite="lax")`. FastAPI restituisce così com'è una `Response` restituita da un handler. È l'**ipotesi da confermare nello spike**, perché i metodi generati hanno come tipo di ritorno il modello.
- **Lettura del cookie:** con le dipendenze di sicurezza generate dagli `securitySchemes`. Il loro corpo va completato: se il file generato va modificato a mano, la modifica sparirebbe alla rigenerazione. Lo spike decide tra (a) il file generato già delega a una funzione da implementare altrove, (b) escluderlo con `.openapi-generator-ignore` e scriverlo a mano una volta sola.
- **Cookie del partecipante** (`participant_code`): contiene il codice personale, `HttpOnly`, `SameSite=Lax`, `path=/`. La sottoclasse passa il codice al service, che lo traduce nel partecipante (`participant_by_code`).
- **Cookie admin** (`admin_session`): `hmac.new(ADMIN_SALT, ADMIN_PASSWORD, sha256).hexdigest()`, calcolato una volta all'avvio in `composition.py`; a ogni richiesta admin il valore del cookie si confronta con `hmac.compare_digest`. Il login confronta anche username e password con `compare_digest`. Alternativa: `sha256(salt + password)`; scartata perché HMAC è la costruzione standard per "hash con un segreto" e costa la stessa riga.
- **Variabili d'ambiente** lette in `composition.py` con default di sviluppo (`admin`/`admin` e un salt di sviluppo), ripetute in `docker-compose.yml` come oggi.

### Errori

- **Gestori di eccezione registrati sull'app** in `main.py`, non nei singoli handler, guidati da un'unica tabella `errore di dominio → (codice di stato, error_code)`: `ParticipantNotFoundError` → `404`, `participant_not_found`; `RegistrationClosedError` → `409`, `registration_closed`; `DuplicateNameError` → `409`, `duplicate_name`; `DrawClosedError` → `409`, `draw_closed`; `AlreadyDrewError` → `409`, `already_drew`; `NoRecipientAvailableError` → `409`, `no_recipient_available`. La tabella rende leggibile in un punto solo la traduzione di `doc/dominio.md` §4. Alternativa: `try/except` in ogni sottoclasse; scartata perché ripetitiva e facile da dimenticare.
- **`401`** con `error_code` `not_authenticated` quando manca il cookie richiesto o quando il cookie admin non corrisponde; `401` con `invalid_credentials` per un login admin con credenziali errate. Un cookie di partecipante con un codice che non esiste più (partecipante rimosso, RF1) porta a `ParticipantNotFoundError` e quindi a `404`, coerentemente con la tabella di `doc/dominio.md` §4.

### Test

- **Test API con `TestClient`** in `src/backend/tests/api/`: codici di risposta, presenza e attributi dei cookie (`HttpOnly`, `SameSite=Lax`), endpoint admin protetti. Ogni test costruisce l'app con un service nuovo, sostituendo quello di `composition.py` (fixture), così i test non condividono il gioco.
- **Nessun test del codice generato** in sé: si verifica attraverso gli endpoint.

## Risks / Trade-offs

- [Lo stub generato non lascia impostare `Set-Cookie`] → lo spike è il primo task dopo l'approvazione del contratto. Se `Response` restituita dalla sottoclasse non passa, le alternative in ordine di preferenza sono: dichiarare `response: Response` tramite un template personalizzato del solo file dei router; un middleware che imposta il cookie. La scelta va riportata qui prima di proseguire.
- [Le dipendenze di sicurezza generate vanno completate a mano] → vedi Decisions, "Lettura del cookie": lo spike sceglie tra delega ed esclusione dalla rigenerazione.
- [Il codice generato è verboso e poco "da studio"] → sta tutto in `generated/`, non si modifica e non va spiegato riga per riga; il codice da leggere è in `app/api/`. È il compromesso accettato scegliendo le classi base astratte.
- [Generatore `python-fastapi` in beta: una nuova versione cambia l'output] → versione dell'immagine fissata nel servizio Compose; si aggiorna solo con una change apposita.
- [Il codice generato richiede dipendenze Python non presenti] → lo spike le individua; si aggiungono con `uv add` (`pyproject.toml` + `uv.lock`).
- [Implementazioni istanziate dai router senza argomenti] → il service arriva da `composition.py`, che è di fatto un modulo globale. Accettato: è l'unico punto di composizione, ed è quello che i test sostituiscono.
- [Contratto e codice divergono se qualcuno modifica `generated/` a mano] → regola in `doc/guidelines.md` §7 ("una modifica all'API parte sempre dal contratto"); un commento in testa ai file generati lo ricorda già.

## Migration Plan

- `GET /health` resta disponibile con lo stesso percorso e la stessa risposta: il placeholder del frontend continua a funzionare fino alla change dell'interfaccia.
- `docker-compose.yml`: si aggiungono `ADMIN_SALT` al servizio `backend` e il servizio `openapi-generator` con profilo `tools`; `docker compose up` resta invariato per gli studenti.

# Design

## Context

Il `GameService` espone un metodo per caso d'uso e restituisce solo valori immutabili (`Participant`, `Assignment`, `RemovalRisk`, `GameState`, `AdminView`); gli errori del dominio (`GameError` e derivati) lo attraversano senza essere tradotti. L'API oggi ha solo `GET /health`, scritto a mano. Il frontend raggiunge il backend tramite il proxy Vite (`/api` → backend, prefisso rimosso), quindi browser e API sono sulla stessa origine e i cookie funzionano senza CORS. Le scelte di fondo (API-first, openapi-generator, codice generato committato, cookie) sono in `doc/guidelines.md` §5 e §7 e in `doc/dominio.md` §4; perimetro e motivazioni in `proposal.md`.

## Goals / Non-Goals

**Goals:**
- Il contratto `api/openapi.yaml` è l'unica descrizione dell'API: endpoint, schemi, cookie e codici di risposta si leggono lì, e il codice HTTP del backend ne deriva.
- Il codice scritto a mano in `app/api/` è solo traduzione: legge l'input, chiama un metodo del service, costruisce la risposta. Si legge senza conoscere il codice generato.
- Rigenerare i modelli non tocca il codice scritto a mano.

**Non-Goals:**
- Verifiche automatiche di conformità tra contratto e implementazione oltre al test di conformità (percorsi, metodi, codici di stato) e ai test API: gli schemi di richiesta e risposta sono garantiti dai modelli generati.
- Personalizzare i template di openapi-generator.

## Decisions

### Contratto

- **OpenAPI 3.0.3**, non 3.1: è la versione supportata meglio da openapi-generator, sia per `python-fastapi` sia per `typescript-fetch`.
- **Un solo file**, `api/openapi.yaml`, senza `$ref` verso file esterni: si legge dall'inizio alla fine, e il contratto è abbastanza piccolo.
- **Endpoint** come nel riassunto di `doc/dominio.md` §4, più `GET /health`. I percorsi non hanno il prefisso `/api`: lo aggiunge e lo toglie il proxy Vite.
- **Schemi di risposta senza il codice personale**, tranne la risposta all'iscrizione (UC1, mostrato una sola volta). In particolare la vista dell'admin (UC7) espone `id` e `name` dei partecipanti, non `code`: chi conosce il codice può agire come quel partecipante. Alternativa: riusare lo stesso schema `Participant` ovunque; scartata per non esporre i codici.
- **Rischi della rimozione** come enum di stringhe (`drawn_by_other`, `below_minimum`, `not_completable`), gli stessi valori di `RemovalRisk`.
- **Cookie descritti come `securitySchemes`** di tipo `apiKey` `in: cookie` (`participant_code` e `admin_session`), applicati agli endpoint che li richiedono; gli endpoint che impostano un cookie documentano l'header `Set-Cookie` nella risposta. Così il contratto dice chiaramente quali endpoint sono protetti.
- **Codici di stato:** `201` per l'iscrizione, `204` per la rimozione e per il login admin, `200` altrove; errori `401`, `404`, `409` come da `doc/dominio.md` §4.
- **Corpo degli errori uniforme**, schema `Error`: `{"detail": "<messaggio in inglese>", "error_code": "<codice>"}`. `error_code` è un enum chiuso (`registration_closed`, `duplicate_name`, `draw_closed`, `already_drew`, `no_recipient_available`, `participant_not_found`, `not_authenticated`, `invalid_credentials`), così il client generato lo tipizza e il frontend sceglie il messaggio senza dedurre la causa (`doc/dominio.md` §4). `detail` resta per chi legge le risposte a mano (es. in `/docs`); il frontend non lo mostra. Il nome `error_code` evita la confusione con il `code` personale. Alternativa: solo `detail`; scartata perché `409` ha cinque cause diverse che l'interfaccia deve distinguere.

### Generazione e struttura del backend

- **Solo i modelli vengono generati** (esito dello spike, decisione dell'utente; `doc/guidelines.md` §5). Lo spike ha provato il generatore `python-fastapi` completo (router e classi base astratte) e ha trovato che il router legge il cookie con la dipendenza di sicurezza ma **non ne passa il valore** al metodo della sottoclasse (`get_me()` non riceve argomenti), e che **non imposta i codici di stato** del contratto (l'iscrizione risponderebbe `200`). Per rimediare servivano due template personalizzati del generatore e la sostituzione delle dipendenze generate con `dependency_overrides`: tre meccanismi in più da spiegare agli studenti. Generando solo i modelli Pydantic (`--global-property models`) i router si scrivono in FastAPI normale, dove cookie, codici di stato e dipendenze sono espliciti. Alternativa: router e classi base generati con i template personalizzati (provata nello spike, funziona); scartata per la complessità.
- **Generazione con un servizio Compose dedicato**, `openapi-generator`, attivo solo con un profilo (`profiles: [tools]`) e con l'immagine `openapitools/openapi-generator-cli` a **versione fissata** (`v7.28.0`, usata nello spike). Si lancia con `docker compose run --rm openapi-generator` (uguale su Windows, macOS e Linux) e non parte con `docker compose up`. Il servizio prima cancella `src/backend/app/api/generated/`, poi genera: così un modello tolto dal contratto non resta come file orfano. Opzioni: `packageName=app.api.generated` e `sourceFolder=.`, con output in `src/backend`, così gli import sono `app.api.generated.models.…`; `modelDocs=false` e `modelTests=false`. Con `--global-property models` il generatore scrive **solo** i file dei modelli, uno per schema (verificato): nessun file di progetto da escludere, nessun `.openapi-generator-ignore`. Non scrive gli `__init__.py`: `generated/` e `generated/models/` sono pacchetti *namespace* di Python, importabili lo stesso. Alternativa: uno script shell con `docker run`; scartata perché su Windows richiederebbe una variante PowerShell.
- **Router scritti a mano in `app/api/`**, un modulo per gruppo di endpoint, come i `tags` del contratto: `game.py` (`/health`, `/game`), `participant.py` (`/participants`, `/session`, `/me`, `/me/draw`), `admin.py` (`/admin/...`). Ogni handler dichiara nel decoratore il percorso, il codice di stato di successo del contratto (`status_code=201`, `204`) e le risposte di errore (`responses={409: {"model": Error}}`), usa i modelli generati come tipo della richiesta e della risposta, chiama **un** metodo del service e converte il risultato nel modello di risposta. Gli handler sono funzioni normali (`def`, non `async def`): FastAPI le esegue in un thread separato, e il lock del `GameService` (pensato per i thread) protegge le operazioni concorrenti come previsto da `doc/dominio.md` §4.
- **Composizione in un modulo dedicato** (`app/api/composition.py`): costruisce *una sola volta* l'`InMemoryGameRepository`, il `GameService` (un solo service, come richiesto dal design di `game-service`) e la configurazione admin (credenziali e hash atteso del cookie). Li espone come **dipendenze FastAPI** (`get_game_service`, `get_admin_settings`) che i router ricevono con `Depends` (`doc/guidelines.md` §3); i test le sostituiscono con `app.dependency_overrides`. È l'unico punto da cambiare per passare all'adapter SQL.
- **`main.py`** crea l'app FastAPI, include i tre router e registra i gestori di errore. Il vecchio `app/api/health.py` sparisce: `GET /health` passa in `game.py` con il modello `Health` del contratto, stesso percorso e stessa risposta.
- **Nomi:** i parametri restano in stile Python nel codice (`participant_id`) e si legano al nome del contratto con `Path(alias="participantId")` solo dove serve; il percorso nel decoratore usa il nome del contratto (`/admin/participants/{participantId}`).

### Cookie

- **Impostazione del cookie:** l'handler riceve `response: Response` come parametro e chiama `response.set_cookie(..., httponly=True, samesite="lax")`, poi restituisce il modello; FastAPI unisce l'header alla risposta, anche con `204` senza corpo (verificato: `participant_code=…; HttpOnly; Path=/; SameSite=lax`).
- **Lettura del cookie:** dipendenze scritte a mano in `app/api/security.py`, basate su `APIKeyCookie(name=..., scheme_name=..., auto_error=False)` di FastAPI con gli stessi nomi del contratto (`participantCookie`, `adminCookie`): così `/docs` mostra gli stessi schemi di sicurezza del contratto (verificato). La dipendenza del partecipante restituisce il codice letto dal cookie, o solleva l'errore `401` se manca; quella dell'admin confronta il cookie con l'hash atteso e solleva `401` se manca o non corrisponde. Gli handler le ricevono con `Depends`.
- **Cookie del partecipante** (`participant_code`): contiene il codice personale, `HttpOnly`, `SameSite=Lax`, `path=/`. L'handler passa il codice al service, che lo traduce nel partecipante (`participant_by_code`).
- **Cookie admin** (`admin_session`): `hmac.new(ADMIN_SALT, ADMIN_PASSWORD, sha256).hexdigest()`, calcolato una volta all'avvio in `composition.py`; a ogni richiesta admin il valore del cookie si confronta con `hmac.compare_digest`. Il login confronta anche username e password con `compare_digest`. Alternativa: `sha256(salt + password)`; scartata perché HMAC è la costruzione standard per "hash con un segreto" e costa la stessa riga.
- **Variabili d'ambiente** lette in `composition.py` con default di sviluppo (`admin`/`admin` e un salt di sviluppo), ripetute in `docker-compose.yml` come oggi.
- **Password nel modello generato:** `format: password` nel contratto fa generare un campo `SecretStr`, che non compare nei log o nelle stampe per errore; l'handler del login ne legge il valore con `get_secret_value()` solo per il confronto.

### Errori

- **Gestori di eccezione registrati sull'app** in `main.py`, non nei singoli handler, guidati da un'unica tabella `errore di dominio → (codice di stato, error_code)`: `ParticipantNotFoundError` → `404`, `participant_not_found`; `RegistrationClosedError` → `409`, `registration_closed`; `DuplicateNameError` → `409`, `duplicate_name`; `DrawClosedError` → `409`, `draw_closed`; `AlreadyDrewError` → `409`, `already_drew`; `NoRecipientAvailableError` → `409`, `no_recipient_available`. La tabella rende leggibile in un punto solo la traduzione di `doc/dominio.md` §4. Alternativa: `try/except` in ogni handler; scartata perché ripetitiva e facile da dimenticare.
- **`401`** con `error_code` `not_authenticated` quando manca il cookie richiesto o quando il cookie admin non corrisponde; `401` con `invalid_credentials` per un login admin con credenziali errate. Un cookie di partecipante con un codice che non esiste più (partecipante rimosso, RF1) porta a `ParticipantNotFoundError` e quindi a `404`, coerentemente con la tabella di `doc/dominio.md` §4.
- **Errori di accesso nel layer `api`**: `NotAuthenticatedError` e `InvalidCredentialsError` sono definiti in `app/api/errors.py`, non nel dominio (l'admin e i cookie non sono concetti di dominio, `doc/dominio.md` §1), e stanno nella stessa tabella degli errori di dominio (`ERROR_RESPONSES`): un solo punto traduce ogni errore in codice di stato ed `error_code`.

### Test

- **Test API con `TestClient`** in `src/backend/tests/api/`: codici di risposta, presenza e attributi dei cookie (`HttpOnly`, `SameSite=Lax`), endpoint admin protetti. Ogni test usa un service nuovo, sostituendo la dipendenza `get_game_service` con `app.dependency_overrides` (fixture), così i test non condividono il gioco. Anche la configurazione admin è sostituita (`get_admin_settings`) con valori fissi dei test, indipendenti dalle variabili d'ambiente del container; il riavvio dell'applicazione si simula ricostruendola con `admin_settings_from_env`.
- **Test di conformità al contratto** (`tests/api/test_contract.py`): legge `api/openapi.yaml` e verifica che l'applicazione esponga esattamente gli stessi percorsi, con gli stessi metodi e gli stessi codici di stato, confrontandoli con lo schema prodotto da FastAPI (`app.openapi()`), escluso il `422` che FastAPI aggiunge da sé. Sostituisce la garanzia che davano i router generati. Per leggere il contratto la cartella `api/` è montata in sola lettura nel servizio `backend` (`/api`), e `pyyaml` è una dipendenza di sviluppo.
- **Nessun test dei modelli generati** in sé: si verificano attraverso gli endpoint.

## Risks / Trade-offs

- [Router scritti a mano diversi dal contratto] → percorsi, metodi e codici di stato sono controllati dal test di conformità; gli schemi di richiesta e risposta dai modelli generati, usati come tipi degli handler; il resto (cookie, errori) dai test API. Una modifica all'API parte comunque dal contratto (`doc/guidelines.md` §7): si aggiorna il contratto, si rigenerano i modelli, si adeguano router e test.
- [`/docs` non è il contratto] → lo schema mostrato da FastAPI in `/docs` è ricostruito dai router e può differire in dettagli dal contratto (es. il `422` che FastAPI aggiunge). La fonte di verità resta `api/openapi.yaml`; `/docs` serve solo a provare gli endpoint a mano.
- [Avviso di deprecazione nei test] → la versione di Starlette in uso segnala che `TestClient` con `httpx` è deprecato (suggerisce `httpx2`). Non blocca i test; si valuta in una change a parte.
- [Generatore `python-fastapi` in beta: una nuova versione cambia l'output] → versione dell'immagine fissata nel servizio Compose; si aggiorna solo con una change apposita.
- [Il codice generato richiede dipendenze Python non presenti] → lo spike ha verificato che i modelli importano solo `pydantic` e la libreria standard (`typing_extensions` solo come ripiego per Python < 3.11): **nessuna nuova dipendenza** per l'applicazione.
- [Service e configurazione admin creati una volta, a livello di modulo] → `composition.py` è di fatto un modulo globale. Accettato: è l'unico punto di composizione, e i router lo raggiungono solo attraverso le dipendenze, che i test sostituiscono.
- [Contratto e codice divergono se qualcuno modifica `generated/` a mano] → regola in `doc/guidelines.md` §7 ("una modifica all'API parte sempre dal contratto"); un commento in testa ai file generati lo ricorda già, e il servizio di generazione cancella la cartella prima di rigenerarla.

## Migration Plan

- `GET /health` resta disponibile con lo stesso percorso e la stessa risposta: il placeholder del frontend continua a funzionare fino alla change dell'interfaccia.
- `docker-compose.yml`: si aggiungono `ADMIN_SALT` e il volume `./api:/api:ro` al servizio `backend`, e il servizio `openapi-generator` con profilo `tools`; `docker compose up` resta invariato per gli studenti.

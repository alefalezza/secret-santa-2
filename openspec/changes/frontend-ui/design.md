# Design

## Context

`src/frontend` è uno scheletro Vite 7 + React 19 in JavaScript: una pagina che chiama `/api/health`. Il `Dockerfile` usa `node:22-slim` e `npm install` senza `package-lock.json`; il proxy Vite punta a `http://backend:8000`, che si risolve solo dentro Docker. Il contratto `api/openapi.yaml` e il servizio Compose `openapi-generator` (profilo `tools`) arrivano con `http-api`; gli errori dell'API portano un `error_code` che identifica la causa. Le scelte di processo (Node sull'host, Penpot con MCP, gate umani, testi in `texts.ts`, Vitest) sono in `doc/guidelines.md` §1, §5, §6 e §7; le indicazioni visive in `doc/design/brief.md`; perimetro in `proposal.md`, comportamento nelle spec `participant-ui` e `admin-ui`.

## Goals / Non-Goals

**Goals:**
- Il frontend si legge come materiale di studio: componenti piccoli, una pagina per schermata con React Router, stato locale con `useState`, nessuna libreria di gestione dello stato.
- Lo stesso frontend gira identico in Docker e sull'host.
- Penpot serve in una sola finestra di tempo (design e revisione): dopo l'approvazione, tutto ciò che serve per scrivere il codice è nel repository.
- Ogni scenario delle spec ha un test dei componenti.

**Non-Goals:**
- Test end-to-end nel browser e test visivi di confronto con i PNG.
- Componenti generati automaticamente dal design (Penpot → codice): il codice React si scrive a mano, guardando il design.

## Decisions

### Ambiente del frontend

- **Node 26** (ultima LTS al momento della change; la versione esatta si conferma su nodejs.org nella prima task) in tre punti: `.nvmrc` nella root, `FROM node:26-slim` nel `Dockerfile`, `engines.node` in `package.json`.
- **`npm ci`** nel `Dockerfile` e nelle istruzioni per l'host, con `package-lock.json` committato.
- **Proxy configurabile:** `vite.config.ts` legge `BACKEND_URL` da `process.env`, con default `http://localhost:8000` (sviluppo sull'host, backend in Docker con la porta esposta); `docker-compose.yml` imposta `BACKEND_URL=http://backend:8000` per il servizio `frontend`.
- **TypeScript in modalità `strict`**, con lo script `typecheck` (`tsc --noEmit`). Alternativa: TypeScript permissivo; scartata perché il valore didattico dei tipi generati dal contratto sta proprio nel controllo rigoroso.

### Client API

- **Generazione** con lo stesso servizio Compose `openapi-generator` di `http-api`, che dopo questa change genera sia i modelli del backend sia il client `typescript-fetch` in `src/frontend/src/api/generated/` (un solo comando, `docker compose run --rm openapi-generator`).
- **`src/api/client.ts`** è l'unico punto che istanzia le classi del client generato, con `basePath: "/api"`. Le richieste sono same-origin, quindi il browser invia i cookie senza configurazioni aggiuntive. È anche il modulo che i test sostituiscono.
- **`src/api/errors.ts`** estrae l'`error_code` dalle eccezioni del client generato (risposta non 2xx) e distingue l'errore di rete (nessuna risposta). È l'unico punto in cui il frontend legge il corpo degli errori.

### Struttura e navigazione

```
src/
  main.tsx                monta il router
  routes.tsx              tabella dei percorsi (sotto)
  texts.ts                tutti i testi in italiano, compresa la tabella error_code -> messaggio
  api/                    client.ts, errors.ts, generated/
  components/             Layout (header, footer, variante admin), MessageBox, Button, TextField,
                          PhaseSwitch, ConfirmDialog
  pages/participant/      StartPage, RegisterPage, PersonalCodePage, CodeLoginPage, PersonalPage
  pages/admin/            AdminLoginPage, AdminPanelPage, ParticipantCard
  styles/                 tokens.css (dal design) e stili globali
```

- **React Router** (modalità dichiarativa: `<BrowserRouter>`, `<Routes>`, `<Route>`, `<Link>`, `<Navigate>`, `useNavigate`), una pagina per schermata delle spec:

  | Percorso | Pagina | Spec |
  |---|---|---|
  | `/` | `StartPage`: chiama `GET /me` e reindirizza a `/me` o a `/register` | participant-ui: Schermata iniziale |
  | `/register` | `RegisterPage` | Iscrizione |
  | `/register/code` | `PersonalCodePage` | Codice personale |
  | `/login` | `CodeLoginPage` | Accesso con il codice personale |
  | `/me` | `PersonalPage`: prima o dopo l'estrazione | Area personale, Estrazione, Destinatario estratto |
  | `/admin` | `AdminPanelPage`; se `GET /admin/game` dà `401` reindirizza a `/admin/login` | admin-ui |
  | `/admin/login` | `AdminLoginPage` | Login dell'admin |
  | ogni altro percorso | reindirizza a `/` | |

  Due layout annidati (`<Route element={<Layout />}>` e `<Route element={<Layout variant="admin" />}>`) rendono header e footer comuni a tutte le pagine di un'area. Il dev server di Vite restituisce `index.html` per ogni percorso, quindi anche un URL aperto direttamente funziona. Si usa la modalità dichiarativa, non quella con `loader` e `action`: le pagine caricano i dati con `useEffect`, che è un concetto da conoscere comunque.
- **Il codice personale non passa nell'URL:** `RegisterPage` naviga verso `/register/code` passando il codice nello `state` della navigazione, che non finisce nella cronologia né nei log. Se la pagina si apre senza quello stato (ricarica, URL digitato), reindirizza a `/me`: è proprio lo scenario "Codice non più visibile" della spec.
- **Ogni pagina verifica da sola ciò che le serve:** `PersonalPage` chiama `GET /me` e, se riceve `401` o `404`, reindirizza a `/register`; `AdminPanelPage` chiama `GET /admin/game` e, con `401`, reindirizza a `/admin/login`. Alternativa: un componente "route protetta" generico; scartata perché per due casi aggiunge un'astrazione in più da spiegare.
- **Copia negli appunti:** `PersonalCodePage` mostra il codice in un campo di sola lettura. Il pulsante prova `navigator.clipboard.writeText`; se l'API non esiste (contesto non sicuro) o la promessa fallisce, seleziona il testo del campo (`select()`) e mostra il messaggio di copia manuale. Alternativa: `document.execCommand("copy")` come secondo tentativo; scartata perché deprecata, e la selezione basta per copiare a mano.
- **Stato locale** con `useState` in ogni pagina (dati caricati, messaggio da mostrare, attesa di una risposta); nessuno stato condiviso tra pagine oltre allo `state` di navigazione del codice personale.
- **Nessuna regola di business nel frontend:** cosa mostrare dipende solo dalle risposte dell'API (`GET /game`, `GET /me`, `GET /admin/game`, `error_code`). Dopo un errore che indica un cambio di stato (es. `registration_closed`, `draw_closed`) l'area rilegge lo stato dall'API invece di dedurlo.
- **Testi:** `texts.ts` esporta un oggetto costante raggruppato per schermata, più `errorMessages: Record<ErrorCode, string>` tipizzato con l'enum generato: se il contratto aggiunge un codice d'errore, `typecheck` fallisce finché non c'è il messaggio.

### Stile

- **Design token come variabili CSS** in `src/styles/tokens.css` (colori, font, dimensioni, raggi, spaziature), estratti dal file Penpot approvato. I componenti usano solo le variabili, mai valori letterali.
- **CSS Modules** (supportati da Vite senza dipendenze) per gli stili dei componenti. Alternativa: una libreria di componenti o Tailwind; scartate perché nasconderebbero il legame tra design e codice che la change vuole mostrare.
- **Layout:** contenuto a tutta larghezza fino a 768 px, poi `max-width: 768px` centrato (spec `participant-ui`, Layout comune).
- **Font** installati come pacchetti npm (`@fontsource/...`), non da un CDN: in aula la rete può essere lenta o filtrata. I font si scelgono nel design tra quelli disponibili sia in Penpot sia come `@fontsource`.

### Penpot e MCP

- **`docker-compose.penpot.yml`** nella root, con `name: secret-santa-design` (volumi separati da quelli dell'app): i servizi del compose ufficiale di Penpot (frontend su `http://localhost:9001`, backend, exporter, admin console, postgres, valkey, mailpit per le email) con `PENPOT_FLAGS` per l'uso locale (`disable-email-verification`, `disable-secure-session-cookies`), più il servizio **`penpot-mcp`** (`node:26-slim` che esegue `npx -y @penpot/mcp@<versione>`, porte 4400 manifest del plugin, 4401 endpoint MCP, 4402 WebSocket del plugin; `doc/design` montato in lettura e scrittura). Versioni di Penpot e MCP fissate con lo stesso `major.minor`.
- **`.mcp.json`** nella root registra per Claude Code il server `penpot` su `http://localhost:4401/mcp`, così chi apre il progetto lo trova già configurato; il server risponde solo quando il compose di Penpot è avviato.
- **Organizzazione del file Penpot:** una pagina `Componenti` (pulsanti, campi, box dei messaggi, card, dialog, header e footer nelle varianti partecipante e admin), una pagina `Schermate` con **una board per ogni stato** descritto nel brief, larga 375 px, chiamata con l'identificativo del brief (`P1 Iscrizione - aperte`, `P1 Iscrizione - chiuse`, `A4 Conferma rimozione - con rischi`, ...). Colori e tipografie come stili condivisi del file. Il logo resta un segnaposto: lo disegna il designer (brief, Identità).
- **Export:** un PNG per board in `doc/design/screens/`, con lo stesso nome della board; il file `doc/design/secret-santa.penpot` lo scarica il designer dall'interfaccia di Penpot (l'MCP non esporta il file intero).
- **Ripartenza:** se i volumi di Penpot sono stati cancellati, si importa `doc/design/secret-santa.penpot` (istruzioni nel `README.md`).

### Dal design al codice

- Subito dopo l'approvazione del designer, **con Penpot ancora avviato e il plugin connesso**, l'agente legge via MCP gli stili condivisi e scrive `src/styles/tokens.css`, ed esporta il logo in SVG in `src/frontend/src/assets/logo.svg`. Da quel momento Penpot non serve più: il codice si scrive da `tokens.css`, dal logo e dai PNG.
- Alternativa: leggere Penpot via MCP durante tutta l'implementazione; scartata perché richiederebbe Penpot avviato e un tab aperto per giorni, e lascerebbe il risultato non riproducibile da chi ha solo il repository.

### Test

- **Vitest** con ambiente `jsdom`, **Testing Library** (`@testing-library/react`, `@testing-library/user-event`, `@testing-library/jest-dom`). Script `test` in `package.json`; si eseguono con `npm test` sull'host o `docker compose run --rm frontend npm test`.
- **Un test per scenario** delle spec, sull'applicazione con le sue rotte montate in un `MemoryRouter` con il percorso iniziale dello scenario, non sui singoli componenti di presentazione: verificano ciò che l'utente vede, compresi i reindirizzamenti. `src/api/client.ts` è sostituito con `vi.mock` da un client finto che restituisce risposte o errori con `error_code`.
- Gli scenari di layout (larghezza 375 px e oltre 768 px) non si possono verificare con `jsdom`: si verificano a mano sul browser, con una task dedicata.

## Risks / Trade-offs

- [Il server MCP in container non raggiunge il plugin, o rifiuta l'host] → spike come primo task del design (rettangolo creato dall'agente in un file vuoto). Piano B documentato: server MCP con `npx` sull'host (Node è già un requisito). **Esito dello spike (2026-12-21):** riuscito con il server MCP in container (Penpot e `@penpot/mcp` 2.20.0); l'agente ha creato un rettangolo nel file "Secret Santa", ne ha riletto nome e dimensioni (200 × 120) e l'utente l'ha visto nel tab di Penpot. Il piano B non serve; compose, `.mcp.json` e `README.md` restano invariati.
- [Il tab di Penpot va tenuto aperto e attivo mentre l'agente lavora; Chromium può sospenderlo o chiedere il permesso per la rete locale] → istruzioni nel passo umano di preparazione (Firefox, oppure Chrome con il sito escluso dal risparmio memoria).
- [Penpot self-hosted è pesante: otto container, qualche GB di RAM] → compose separato, avviato solo per la fase di design; non tocca `docker compose up` degli studenti.
- [Copia negli appunti dal telefono] `navigator.clipboard` funziona solo in un contesto sicuro (HTTPS o `localhost`): se in aula i telefoni aprono il dev server con l'indirizzo IP del PC in HTTP, la copia automatica non è disponibile → ripiego con selezione manuale (vedi Decisions, "Copia negli appunti"; spec `participant-ui`, scenario "Copia negli appunti non disponibile"). Alternative scartate: HTTPS in sviluppo (certificati locali e avvisi sui telefoni), accettare il limite (in aula si userebbero solo PC).
- [Un design generato dall'agente può essere mediocre o incoerente] → è il motivo del passo umano del designer; il brief e le board per stato riducono l'ambiguità.
- [I font scelti nel design potrebbero non esistere come pacchetto npm] → vincolo esplicito nelle istruzioni all'agente: solo font disponibili su Google Fonts (presenti in Penpot) e come `@fontsource`.
- [Le versioni di Penpot e MCP evolvono in fretta] → entrambe fissate; si aggiornano con una change dedicata.

## Migration Plan

- La pagina placeholder di `/health` sparisce; `GET /health` resta nell'API per i controlli.
- I file `.jsx` diventano `.tsx`, `vite.config.js` diventa `vite.config.ts`.
- `docker compose up` resta l'unico comando per eseguire l'applicazione; il design si avvia a parte con `docker compose -f docker-compose.penpot.yml up -d`.

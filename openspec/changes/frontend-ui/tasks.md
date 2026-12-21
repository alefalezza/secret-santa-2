# Tasks

> **Task umane.** Le task marcate **[UMANO]** non si eseguono dall'agente: l'agente si ferma, avvisa l'utente e attende che sia l'utente a spuntare la casella. Nessuna task successiva parte finché la task umana non è spuntata (`doc/guidelines.md` §7).

> **Prerequisiti** (`proposal.md`): contratto `api/openapi.yaml` approvato (task 1.2 di `http-api`), backend di `http-api` implementato per le verifiche nel browser, `doc/design/brief.md` completato dall'utente.

## 1. Ambiente Node e TypeScript

- [x] 1.1 Confermare su nodejs.org l'ultima versione LTS di Node e fissarla in `.nvmrc` nella root, in `FROM node:<versione>-slim` nel `Dockerfile` del frontend (con `npm ci` al posto di `npm install`) e in `engines.node` di `package.json`; verificare che `node --version` sull'host corrisponda a `.nvmrc` e che `docker compose build frontend` termini senza errori
- [x] 1.2 Migrare `src/frontend` a TypeScript: `tsconfig.json` in modalità `strict`, `vite.config.ts` con il target del proxy letto da `BACKEND_URL` (default `http://localhost:8000`), file `.jsx` rinominati in `.tsx`, script `typecheck` (`tsc --noEmit`), `package-lock.json` generato; impostare `BACKEND_URL=http://backend:8000` per il servizio `frontend` in `docker-compose.yml`; verificare che `npm ci && npm run typecheck && npm run build` passi sull'host e che la pagina placeholder riporti "Backend status: ok" sia con `docker compose up` sia con `npm run dev` sull'host (backend in Docker)
- [x] 1.3 Documentare nel `README.md` come eseguire il frontend sull'host (`nvm use`, `npm ci`, `npm run dev`, `BACKEND_URL`); verificare che i comandi funzionino così come sono scritti

## 2. Client API generato e test

- [x] 2.1 Estendere il servizio Compose `openapi-generator` perché generi anche il client `typescript-fetch` in `src/frontend/src/api/generated/`; verificare che `docker compose run --rm openapi-generator` produca modelli del backend e client, che una seconda esecuzione non produca differenze (`git status` pulito) e che `npm run typecheck` passi
- [x] 2.2 Creare `src/api/client.ts` (unico punto che istanzia le classi generate, `basePath: "/api"`) e usarlo nella pagina placeholder per `GET /health`; verificare che la pagina riporti ancora "Backend status: ok"
- [x] 2.3 Installare Vitest (ambiente `jsdom`) e Testing Library (`@testing-library/react`, `@testing-library/user-event`, `@testing-library/jest-dom`) con lo script `test`; creare `src/api/errors.ts` che estrae l'`error_code` dalle eccezioni del client generato e distingue l'errore di rete; verificare con test Vitest che un `409` con `duplicate_name` restituisca quel codice e che una richiesta senza risposta sia riconosciuta come errore di rete (`npm test` e `docker compose run --rm frontend npm test`)
- [x] 2.4 Aggiornare nel `README.md` il comando di rigenerazione (`docker compose run --rm openapi-generator` genera modelli del backend e client) e come eseguire i test del frontend; verificare che i comandi funzionino così come sono scritti

## 3. Penpot con MCP: spike

- [ ] 3.1 Scrivere `docker-compose.penpot.yml` (`name: secret-santa-design`, servizi del compose ufficiale di Penpot con `PENPOT_FLAGS` per l'uso locale, servizio `penpot-mcp` su `node:<versione LTS>-slim` con `npx -y @penpot/mcp@<versione>`, porte 4400–4402, `doc/design` montato; versioni di Penpot e MCP fissate con lo stesso `major.minor`) e `.mcp.json` con il server `penpot` su `http://localhost:4401/mcp`; verificare che con `docker compose -f docker-compose.penpot.yml up -d` Penpot risponda su `http://localhost:9001` e il manifest del plugin su `http://localhost:4400`, e che `docker compose up` dell'applicazione non avvii nessuno di questi servizi
- [ ] 3.2 Documentare nel `README.md` come avviare e fermare Penpot, come preparare il file (account, file vuoto, caricamento e connessione del plugin MCP, tab da tenere aperto: Firefox, oppure Chrome con il sito escluso dal risparmio memoria) e come reimportare `doc/design/secret-santa.penpot` dopo la cancellazione dei volumi; verificare che le istruzioni di avvio funzionino così come sono scritte
- [ ] 3.3 **[UMANO]** Preparazione di Penpot seguendo il `README.md`: account, file vuoto "Secret Santa", plugin MCP caricato e connesso, tab lasciato aperto; l'utente spunta la casella quando il plugin risulta connesso
- [ ] 3.4 Spike: dall'agente, via MCP, creare un rettangolo nel file aperto e rileggerne nome e dimensioni; se il server in container non raggiunge il plugin, ripetere con il piano B (server MCP avviato con `npx` sull'host); verificare che l'utente veda il rettangolo nel tab di Penpot, poi cancellarlo
- [ ] 3.5 Riportare l'esito dello spike in `design.md` (Risks e, se si passa al piano B, Decisions "Penpot e MCP") e, se serve, in `docker-compose.penpot.yml`, `.mcp.json` e `README.md`; verificare che `openspec validate frontend-ui --strict` passi
- [ ] 3.6 **[UMANO]** Revisione dell'esito dello spike: se cambia l'approccio del `design.md`, l'utente decide se procedere o rivedere le task successive; spunta la casella per proseguire

## 4. Design generato dall'agente

- [ ] 4.1 Via MCP, creare gli stili condivisi del file (colori e tipografie da `doc/design/brief.md`, solo font disponibili sia in Penpot sia come pacchetto `@fontsource`) e la pagina `Componenti` (pulsanti, campi, box dei messaggi successo/errore/avviso, indicatore di caricamento, card del partecipante, interruttore di fase, dialog, header e footer nelle varianti partecipante e admin, logo segnaposto); verificare rileggendo via MCP l'elenco degli stili e dei componenti e confrontandolo con il brief
- [ ] 4.2 Via MCP, creare nella pagina `Schermate` le board dell'area partecipante, larghe 375 px, una per ogni stato di P1–P5 del brief, chiamate con l'identificativo del brief (es. `P1 Iscrizione - chiuse`), più gli stati delle spec che il brief non elenca: caricamento e server non raggiungibile della schermata iniziale, messaggio di copia manuale di P2; verificare rileggendo via MCP i nomi delle board e confrontandoli con brief e spec `participant-ui`
- [ ] 4.3 Via MCP, creare le board dell'area admin (A1–A4, con A2 e A3 nella stessa schermata come da brief, e le quattro combinazioni delle fasi); verificare rileggendo via MCP i nomi delle board e confrontandoli con brief e spec `admin-ui`
- [ ] 4.4 Esportare un PNG per board in `doc/design/screens/`, con lo stesso nome della board; verificare che ci sia un PNG per ogni board e nessun PNG in più

## 5. Revisione del designer e passaggio al codice

- [ ] 5.1 **[UMANO]** Revisione del designer: modifica il design in Penpot (compreso il logo), scarica il file in `doc/design/secret-santa.penpot` e ri-esporta i PNG in `doc/design/screens/` (o chiede all'agente di ripetere la 4.4); spunta la casella quando approva il design
- [ ] 5.2 Con Penpot ancora avviato e il plugin connesso, leggere via MCP gli stili condivisi e scrivere `src/frontend/src/styles/tokens.css` (colori, font, dimensioni, raggi, spaziature come variabili CSS) ed esportare il logo in `src/frontend/src/assets/logo.svg`; verificare che ogni stile condiviso del file abbia una variabile in `tokens.css` e che il logo si apra nel browser. Da qui in poi Penpot non serve più

## 6. Struttura, layout e componenti

- [ ] 6.1 Installare React Router e i font `@fontsource` del design; creare `main.tsx`, `routes.tsx` con la tabella dei percorsi di `design.md` (pagine ancora vuote), i due layout annidati (`Layout` e `Layout variant="admin"`) con header, logo e footer, `tokens.css` e gli stili globali (`max-width: 768px` centrato); creare `texts.ts` con i testi del layout e `errorMessages: Record<ErrorCode, string>`; rimuovere la pagina placeholder; creare l'helper di test che monta le rotte in un `MemoryRouter` con `src/api/client.ts` sostituito da `vi.mock`; verificare con test Vitest gli scenari "Link all'area admin" (`participant-ui`) e "Header e footer dell'area admin" (`admin-ui`) e che un percorso sconosciuto reindirizzi a `/`, e che `npm run typecheck` fallisca se manca un messaggio in `errorMessages`
- [ ] 6.2 Creare i componenti `MessageBox` (varianti successo, errore, avviso come da brief), `Button`, `TextField`, `PhaseSwitch` e `ConfirmDialog` con CSS Modules che usano solo le variabili di `tokens.css`; verificare che `npm run typecheck` passi e che nei file `.module.css` non compaiano colori letterali (ricerca di `#` e `rgb`)

## 7. Area partecipante

- [ ] 7.1 Implementare `StartPage` (`GET /me`, indicatore di caricamento, reindirizzamento a `/me` o a `/register`, messaggio di server non raggiungibile); verificare con test Vitest gli scenari di Schermata iniziale ("Browser riconosciuto", "Browser non riconosciuto", "Partecipante rimosso") e di Server non raggiungibile ("Backend spento all'apertura")
- [ ] 7.2 Implementare `RegisterPage` (stato da `GET /game`, `POST /participants`, navigazione verso `/register/code` con il codice nello `state`, rilettura dello stato dopo `registration_closed`); verificare con test Vitest gli scenari di Iscrizione ("Iscrizioni aperte", "Iscrizioni chiuse", "Nome già in uso", "Iscrizioni chiuse nel frattempo")
- [ ] 7.3 Implementare `PersonalCodePage` (codice in un campo di sola lettura, "Copia negli appunti" con `navigator.clipboard.writeText` e ripiego con `select()` e messaggio di copia manuale, reindirizzamento a `/me` senza `state`); verificare con test Vitest gli scenari di Codice personale ("Codice dopo l'iscrizione", "Copia negli appunti", "Copia negli appunti non disponibile", "Codice non più visibile")
- [ ] 7.4 Implementare `CodeLoginPage` (`POST /session`); verificare con test Vitest gli scenari di Accesso con il codice personale ("Codice valido", "Codice non valido", "Ritorno all'iscrizione")
- [ ] 7.5 Implementare `PersonalPage` (`GET /me` e `GET /game`, `POST /me/draw`, reindirizzamento a `/register` con `401` o `404`, rilettura dello stato dopo `draw_closed`); verificare con test Vitest gli scenari di Area personale prima dell'estrazione ("Estrazioni aperte", "Estrazioni chiuse"), Estrazione ("Estrazione riuscita", "Nessun destinatario disponibile", "Estrazioni chiuse nel frattempo") e Destinatario estratto ("Ritorno dopo l'estrazione", "Destinatario rimosso")

## 8. Area admin

- [ ] 8.1 Implementare `AdminLoginPage` (`POST /admin/login`, poi `/admin`) e il reindirizzamento di `AdminPanelPage` a `/admin/login` con `401`; verificare con test Vitest gli scenari di Accesso all'area admin ("Login non ancora eseguito", "Login già eseguito") e di Login dell'admin ("Credenziali corrette", "Credenziali errate")
- [ ] 8.2 Implementare in `AdminPanelPage` le fasi con `PhaseSwitch` (`PUT /admin/registration`, `PUT /admin/draw`) e l'elenco con `ParticipantCard` (dati di `GET /admin/game`); verificare con test Vitest gli scenari di Fasi del gioco nel pannello ("Stato iniziale", "Apertura delle estrazioni a iscrizioni aperte") e di Partecipanti ed estrazioni nel pannello ("Partecipanti con e senza estrazione", "Nessun partecipante")
- [ ] 8.3 Implementare la rimozione (`GET /admin/participants/{id}/removal-risks`, `ConfirmDialog` con i rischi in box di avviso, `DELETE /admin/participants/{id}`, rilettura dell'elenco); verificare con test Vitest gli scenari di Rimozione con i rischi ("Rimozione con rischi", "Rimozione senza rischi", "Conferma", "Annullamento")

## 9. Verifica di integrazione

- [ ] 9.1 Eseguire `npm run typecheck`, `npm test` e `npm run build` sull'host e `docker compose run --rm frontend npm test` in Docker; verificare che tutto passi
- [ ] 9.2 Con `docker compose up`, verificare a mano nel browser gli scenari di layout "Telefono" (375 px, nessuno scorrimento orizzontale) e "Schermo largo" (oltre 768 px, contenuto centrato), e confrontare ogni schermata con il PNG corrispondente in `doc/design/screens/`
- [ ] 9.3 Con `docker compose up`, percorrere a mano un gioco completo da più browser (iscrizioni, apertura delle estrazioni, estrazioni, rimozione di un partecipante già estratto e nuova estrazione di chi lo aveva estratto) e, da un telefono che apre il dev server con l'indirizzo IP del PC, verificare il ripiego di "Copia negli appunti"

## Workflow follow-up

- Verificare la change (`/openspec-verify-change frontend-ui`) e archiviarla dopo la revisione.
- Fermare Penpot (`docker compose -f docker-compose.penpot.yml down`) quando non serve più; i volumi si possono cancellare, perché il file di riferimento è `doc/design/secret-santa.penpot`.

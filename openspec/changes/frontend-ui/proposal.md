# Proposal

## Why

Con la change `http-api` tutti i casi d'uso sono disponibili su HTTP, ma l'unica pagina del frontend è un placeholder che controlla `/health`: partecipanti e admin non hanno ancora un'interfaccia. Questa change la realizza, solo mobile, per tutti i casi d'uso (UC1–UC8), seguendo il flusso deciso in `doc/guidelines.md` §5 e §7: client generato dal contratto, design in Penpot generato dall'agente e rivisto da un designer, e solo dopo il codice React.

## Prerequisiti

- Change `http-api`: almeno il contratto `api/openapi.yaml` approvato (task 1.2) per generare il client; il backend implementato per provare l'interfaccia.
- `doc/design/brief.md`, scritto dall'utente prima dell'avvio del design: indicazioni visive per l'agente (stile, palette, tono, riferimenti).

## What Changes

- **Frontend in TypeScript**: migrazione di `src/frontend` da JavaScript a TypeScript (React + Vite).
- **Client API generato** con openapi-generator (generatore `typescript-fetch`) in `src/frontend/src/api/generated/`, committato e rigenerabile con il servizio Compose `tools` introdotto da `http-api`.
- **Node sull'host** (`doc/guidelines.md` §5): una sola versione LTS in `.nvmrc`, nel `Dockerfile` del frontend e in `engines`; `package-lock.json` committato e `npm ci`; il target del proxy Vite letto da una variabile d'ambiente, così il frontend funziona sia in Docker sia sull'host.
- **Penpot con MCP** in un compose separato, `docker-compose.penpot.yml`: Penpot self-hosted e il suo server MCP in un container, con versioni fissate e allineate e `doc/design/` montato. Uno **spike** iniziale verifica che l'agente riesca a disegnare in un file aperto nel browser; il piano B è il server MCP avviato con `npx` sull'host.
- **Design delle schermate** generato dall'agente via MCP, a partire dalle spec di questa change e da `doc/design/brief.md`, con un export PNG per schermata in `doc/design/`.
- **Due passi umani**, durante i quali l'agente si ferma:
  - preparazione di Penpot: account, file, plugin MCP caricato e connesso;
  - revisione del designer: modifica il design, salva il file `.penpot` e ri-esporta i PNG in `doc/design/`.
- **Interfaccia React** a partire dal design approvato, con i testi in italiano raccolti in `src/frontend/src/texts.ts` (`doc/guidelines.md` §1):
  - area partecipante: iscrizione con codice e "Copia negli appunti", accesso con il codice, estrazione e consultazione del destinatario;
  - area admin: login, apertura e chiusura delle fasi, partecipanti ed estrazioni, rimozione con i rischi e la conferma.
- La pagina placeholder di `/health` viene sostituita.
- **Fuori ambito:**
  - layout desktop;
  - traduzioni e librerie di internazionalizzazione;
  - test end-to-end nel browser;
  - logout (non previsto dall'API);
  - modifiche al contratto o al backend (ogni modifica all'API parte da `api/openapi.yaml`, `doc/guidelines.md` §7).

## Capabilities

### New Capabilities
- `participant-ui`: cosa vede e cosa può fare il partecipante nell'interfaccia, in base allo stato del gioco e al riconoscimento tramite cookie: iscrizione e codice personale (UC1), accesso con il codice (UC8), estrazione (UC2), consultazione del destinatario (UC3), ritorno a "estrai" dopo la rimozione del destinatario (RF1 punto 2).
- `admin-ui`: cosa vede e cosa può fare l'admin nell'interfaccia: login, apertura e chiusura di iscrizioni ed estrazioni (UC4, UC5), partecipanti ed estrazioni (UC7), rimozione con i rischi mostrati prima della conferma (UC6, RF1 punto 4).

### Modified Capabilities
- Nessuna: l'interfaccia usa l'API così come specificata da `http-api`.

## Impact

- `src/frontend/`: migrazione a TypeScript, client generato, componenti e `texts.ts`, `Dockerfile` (versione di Node, `npm ci`), `vite.config` (proxy configurabile), `package.json` e `package-lock.json`, test dei componenti.
- Nuovi file nella root: `docker-compose.penpot.yml`, `.nvmrc`; `docker-compose.yml`: variabile del target del proxy per il frontend e generazione del client nel servizio `tools`.
- `doc/design/`: `brief.md` (dell'utente), file `.penpot` ed export PNG per schermata.
- Nuove dipendenze del frontend: React Router; di sviluppo: TypeScript, Vitest e Testing Library, font come pacchetti `@fontsource`.
- `README.md`: come avviare Penpot con MCP, come rigenerare il client, come eseguire il frontend sull'host.
- Nessun impatto su backend, contratto e spec esistenti.

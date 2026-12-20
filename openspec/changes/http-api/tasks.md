# Tasks

> **Task umane.** Le task marcate **[UMANO]** non si eseguono dall'agente: l'agente si ferma, avvisa l'utente e attende che sia l'utente a spuntare la casella. Nessuna task successiva parte finché la task umana non è spuntata (`doc/guidelines.md` §7).

## 1. Contratto

- [x] 1.1 Scrivere `api/openapi.yaml` (OpenAPI 3.0.3, in inglese, un solo file) con tutti gli endpoint delle spec `http-api`, `participant-session` e `admin-access`: schemi di richiesta e risposta (senza codice personale fuori dalla risposta all'iscrizione), `securitySchemes` `apiKey` in cookie `participant_code` e `admin_session`, header `Set-Cookie` sulle risposte che lo impostano, codici `401`/`404`/`409` con lo schema `Error` (`detail` ed `error_code`, enum chiuso dei codici d'errore come da `design.md`), enum dei rischi della rimozione; verificare con `docker run --rm -v "<repo>/api:/api" openapitools/openapi-generator-cli:<versione> validate -i /api/openapi.yaml` (nessun errore)
- [x] 1.2 **[UMANO]** Revisione e approvazione del contratto `api/openapi.yaml`: l'utente lo legge, chiede le modifiche necessarie (che l'agente applica ripetendo la verifica della 1.1) e spunta la casella quando lo approva

## 2. Spike: stub generati e cookie

- [x] 2.1 Generare gli stub `python-fastapi` da `api/openapi.yaml` in una cartella temporanea fuori dal repo e verificare con un'app di prova minima, eseguita nel container backend: (a) che una sottoclasse che restituisce una `JSONResponse` con `set_cookie` produca l'header `Set-Cookie` con `HttpOnly` e `SameSite=Lax`; (b) come vanno completate le dipendenze di sicurezza generate per leggere i cookie senza modificare file rigenerati; (c) quali dipendenze Python richiede il codice generato; (d) quali file escludere con `.openapi-generator-ignore`
- [x] 2.2 Riportare l'esito dello spike in `design.md` (sezioni Decisions e Risks: soluzione scelta per `Set-Cookie`, per le dipendenze di sicurezza e per la composizione del service) e verificare che `openspec validate http-api --strict` passi
- [x] 2.3 **[UMANO]** Revisione dell'esito dello spike: se cambia l'approccio del `design.md`, l'utente decide se procedere o rivedere le task successive; spunta la casella per proseguire

## 3. Generazione dei modelli

- [x] 3.1 Aggiungere a `docker-compose.yml` il servizio `openapi-generator` (immagine `openapitools/openapi-generator-cli:v7.28.0`, profilo `tools`) che cancella `src/backend/app/api/generated/` e vi rigenera solo i modelli Pydantic (`--global-property models,modelDocs=false,modelTests=false`, `packageName=app.api.generated`, `sourceFolder=.`) come da `design.md`; verificare che `docker compose run --rm openapi-generator` produca solo i file in `app/api/generated/models/` e che `docker compose up` non avvii il servizio
- [x] 3.2 Generare e committare i modelli; verificare che `docker compose run --rm backend python -c "import app.api.generated.models.me"` termini senza errori e che una seconda esecuzione del generatore non produca differenze (`git status` pulito)

## 4. Composizione, errori e stato del gioco

- [x] 4.1 Creare `app/api/composition.py` con un solo `InMemoryGameRepository`, un solo `GameService` e la configurazione admin con l'hash atteso del cookie (`hmac` SHA-256 di `ADMIN_PASSWORD` con chiave `ADMIN_SALT`, default di sviluppo), esposti come dipendenze `get_game_service` e `get_admin_settings`; aggiungere `ADMIN_SALT` al servizio `backend` in `docker-compose.yml`; aggiungere in `tests/api/` una fixture che sostituisce `get_game_service` con un service nuovo per ogni test (`app.dependency_overrides`); verificare con un test pytest che due test consecutivi non condividano il gioco
- [x] 4.2 Riscrivere `main.py` per includere i router scritti a mano (`app/api/game.py`, `participant.py`, `admin.py`, con i modelli generati) e registrare i gestori di errore guidati dalla tabella `errore di dominio → (codice di stato, error_code)` di `design.md`, con corpo `{"detail": ..., "error_code": ...}`; implementare in `game.py` `GET /health` e `GET /game` e rimuovere `app/api/health.py` e `tests/test_health.py`; verificare con test pytest gli scenari "Controllo di funzionamento", "Stato iniziale" e, per ogni errore di dominio, che il codice di stato e l'`error_code` siano quelli della tabella (`http-api`: Contratto come fonte di verità, Stato pubblico del gioco, Errori distinguibili)

## 5. Accesso admin

- [x] 5.1 Implementare `POST /admin/login` (confronto di username e password con `hmac.compare_digest`, cookie `admin_session` `HttpOnly` e `SameSite=Lax`) e la dipendenza di verifica del cookie admin in `app/api/security.py`; verificare con test pytest gli scenari di `admin-access`: Login dell'admin, Credenziali errate, Endpoint admin protetti (con `GET /admin/game` minimo), Validità del cookie admin (riavvio simulato ricostruendo la composizione con la stessa configurazione e con un salt diverso)
- [ ] 5.2 Implementare `PUT /admin/registration`, `PUT /admin/draw` e `GET /admin/game` completo (senza codici personali); verificare con test pytest gli scenari di `http-api`: "Stato dopo l'apertura delle iscrizioni", Apertura e chiusura delle fasi su HTTP, Vista dell'admin su HTTP

## 6. Partecipante

- [ ] 6.1 Implementare `POST /participants` con il cookie `participant_code` e la dipendenza di lettura del cookie del partecipante in `app/api/security.py`; verificare con test pytest gli scenari di `http-api` (Iscrizione su HTTP) e di `participant-session` (Cookie impostato all'iscrizione)
- [ ] 6.2 Implementare `POST /session` con lo stesso cookie; verificare con test pytest gli scenari di `http-api` (Accesso con il codice personale su HTTP) e di `participant-session` (Cookie impostato all'accesso con il codice)
- [ ] 6.3 Implementare `GET /me` e `POST /me/draw` con il partecipante letto dal cookie; verificare con test pytest gli scenari di `http-api` (Consultazione del proprio destinatario, Estrazione su HTTP, e gli scenari "Due cause dello stesso 409", "Nessun destinatario disponibile" e "Non autenticato" di Errori distinguibili) e di `participant-session` (Operazioni riconosciute dal cookie, Operazioni senza cookie, Cookie di un partecipante rimosso) e di `admin-access` (Admin distinto dai partecipanti)

## 7. Rimozione

- [ ] 7.1 Implementare `GET /admin/participants/{id}/removal-risks` e `DELETE /admin/participants/{id}`; verificare con test pytest gli scenari di `http-api`: Rischi e rimozione su HTTP, e "Destinatario rimosso" di Consultazione del proprio destinatario

## 8. Verifica di integrazione

- [ ] 8.1 Montare `./api:/api:ro` nel servizio `backend`, aggiungere `pyyaml` al gruppo di sviluppo con `uv add --dev` e scrivere `tests/api/test_contract.py`, che confronta percorsi, metodi e codici di stato di `api/openapi.yaml` con quelli di `app.openapi()` (escluso `422`); verificare che il test passi e che fallisca se si cambia a mano il codice di stato di un endpoint
- [ ] 8.2 Eseguire `docker compose run --rm backend pytest` e verificare che tutti i test passino, compresi quelli di dominio e service e il controllo sugli import dei layer
- [ ] 8.3 Con `docker compose up`, verificare che `http://localhost:8000/docs` mostri gli endpoint del contratto e che la pagina placeholder del frontend (`http://localhost:5173`) riporti ancora "Backend status: ok"
- [ ] 8.4 Documentare nel `README.md` il comando per rigenerare i modelli (`docker compose run --rm openapi-generator`) e la regola "una modifica all'API parte dal contratto"; verificare che il comando documentato funzioni così come è scritto

## Workflow follow-up

- Verificare la change (`/openspec-verify-change http-api`) e archiviarla dopo la revisione.
- Change successiva `frontend-ui`: generazione del client `typescript-fetch`, design in Penpot con revisione del designer, interfaccia React mobile per UC1–UC8.

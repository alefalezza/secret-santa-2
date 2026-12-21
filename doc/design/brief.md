# Secret Santa UI - visual design decisions

> Brief per l'agente che genera il design in Penpot (`doc/guidelines.md` §5 e §7). Descrive **come appaiono** le cose: i testi esatti finiscono in `src/frontend/src/texts.ts`, la logica di navigazione e gli stati nelle spec di `participant-ui` e `admin-ui`. I commenti `<!-- ... -->` sono promemoria: si possono cancellare una volta compilato il campo.

## Target

L'applicazione sarà mobile-only, per semplicità progettuale, e non prevede una versione ottimizzata per l'esperienza desktop.

- Larghezza di riferimento del design: 375 px (iPhone SE/mini), ma mantieni un layout fluido che si adatti allo schermo fino a 768px. Da quella dimensione in poi, l'interfaccia risulterà centrata e a dimensione fissa.

## Layout

Il layout sarà semplicissimo, con header contenente solamente il logo centrato.

Il main dell'applicazione contiene le schermate con le specifiche funzioni.

Il footer contiene un copyright e il link per l'area di amministrazione.

- Testo del copyright: © 2026 Secret Santa
- Il link all'area admin non è visibile quando ci troviamo dentro l'area admin 
- L'area admin ha un header diverso (es. testo "Area amministrazione" posizionato centrato sotto al logo)



## Identità

- Logo: icona con testo incluso, verrà progettata a mano, nel file penpot
- Tono: natalizio

## Palette

| Ruolo | Colore |
|---|---|
| Primario | Bianco|
| Secondario | Arancione|
| Sfondo | Blu scuro, poco saturo, sfumato verso azzurro saturo |
| Testo | Bianco|
| Successo | Verde (bordo del box), testo bianco |
| Errore | Rosso (bordo del box e testo) |
| Avviso (anche i rischi della rimozione, RF1) | Giallo (bordo del box), testo bianco |

Valori scelti dall'agente per la prima versione del design (li rivede il designer): bianco `#FFFFFF`, arancione `#F28C28`, sfondo da `#1D2B45` a `#1E9BFF`, verde `#3DBE6B`, rosso `#FF5A5F`, giallo `#F5C542`; grigio `#8A94A6` per l'interruttore di una fase chiusa.

## Tipografia

- Font dei titoli: un font decorato, adatto al tema natalizio → **Mountains of Christmas**
- Font del testo: un font sans serif molto semplice e leggibile, tondo → **Nunito**
- Dimensione minima del testo: 16px


## Componenti

> I campi di questa sezione erano vuoti: per decisione dell'utente (2026-12-21) le scelte le ha fatte l'agente, e le rivede il designer (task 5.1 di `frontend-ui`).

- **Pulsante primario** (Iscriviti, Estrai, Accedi, Conferma): sfondo bianco (primario), testo blu scuro in grassetto, a tutta larghezza
- **Pulsante secondario** (Annulla, Ho già un codice): senza sfondo, bordo arancione (secondario), testo bianco
- **Pulsante distruttivo** (Rimuovi): sfondo rosso, testo bianco
- **Pulsante disabilitato**: come il primario, con opacità 40%
- **Campo di input** (nome, codice, username, password), anche nello stato di errore: etichetta sopra il campo; sfondo bianco semitrasparente, bordo bianco sottile, testo bianco; in errore il bordo diventa rosso e il messaggio compare sotto il campo
- **Interruttore delle fasi** (iscrizioni, estrazioni): toggle con il nome della fase e lo stato scritto accanto ("Aperte"/"Chiuse"); arancione se la fase è aperta, grigio se è chiusa
- **Messaggio di errore in linea** (nome già in uso, codice non valido): box di errore (vedi Note libere) sotto il campo
- **Avviso informativo** (iscrizioni chiuse, estrazioni non ancora aperte): box di avviso (vedi Note libere)
- **Conferma breve** (es. "Codice copiato"): box di successo sotto il pulsante
- **Caricamento** (all'avvio l'app chiede all'API chi sei): anello arancione al centro, con il testo "Caricamento..." sotto
- **Errore di rete** (server non raggiungibile): box di errore
- **Dialog di conferma** (rimozione di un partecipante): velo scuro sulla schermata, riquadro blu scuro con bordo bianco sottile, pulsanti Conferma (distruttivo) e Annulla (secondario)
- Forma generale (angoli, ombre, bordi): angoli arrotondati 12 px, nessuna ombra, bordi di 2 px

## Area partecipante

### P1 - Iscrizione (UC1)

Stati: iscrizioni aperte (campo nome, Iscriviti, link "Ho già un codice"); iscrizioni chiuse (messaggio, niente form); errore "nome già in uso".


### P2 - Codice personale (UC1, requisiti §6)

Stati: codice ben visibile, "Copia negli appunti" con conferma, avviso "conservalo: non lo vedrai più", pulsante per proseguire.


### P3 - Accesso con il codice (UC8)

Stati: campo codice e Accedi; errore "codice non valido"; link per tornare all'iscrizione.


### P4 - Area personale, da estrarre (UC2)

Stati: saluto con il nome; estrazioni aperte con pulsante "Estrai"; estrazioni chiuse con messaggio di attesa; nessun destinatario disponibile con messaggio "attendi altri iscritti" (RB4).


### P5 - Area personale, destinatario estratto (UC3)

Stati: nome del destinatario in evidenza: è il momento della "rivelazione".


## Area admin

### A1 - Login admin (RB7)

Stati: username, password, Accedi; errore "credenziali non valide".


### A2 - Pannello: fasi (UC4, UC5)

Stati: due interruttori indipendenti, iscrizioni ed estrazioni, con lo stato ben leggibile in tutte e quattro le combinazioni (requisiti §5).


### A3 - Pannello: partecipanti ed estrazioni (UC7)

Stati: elenco dei partecipanti, ognuno con il destinatario estratto (o "non ha ancora estratto") e l'azione "Rimuovi"; elenco vuoto.

- A2 e A3 nella stessa pagina o in schede separate? stessa schermata
- Come mostrare "chi ha estratto chi" su mobile: una card per ogni partecipante, contenente le sue informazioni e il destinatario

### A4 - Conferma rimozione (UC6, RF1 punto 4)

Stati: dialog con il nome del partecipante e gli eventuali rischi, evidenziati con il colore di avviso ("era già stato estratto", "restano meno di 3 partecipanti", "il gioco non è più completabile"); senza rischi, solo la conferma.


## Note libere

Tutti i messaggi informativi verranno visualizzati in dei box inline, vicino al punto in cui l'utente ha interagito. Il tipo di messaggio si riconosce dal **bordo colorato** del box:

| Tipo | Bordo | Testo |
|---|---|---|
| Successo (es. "Codice copiato") | Verde | Bianco |
| Avviso (es. iscrizioni chiuse, rischi della rimozione) | Giallo | Bianco |
| Errore (es. nome già in uso, codice non valido) | Rosso | Rosso |

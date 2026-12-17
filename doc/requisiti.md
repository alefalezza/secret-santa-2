# Requisiti e analisi funzionale

> Bozza per la discussione in aula. Le ambiguità non risolte sono raccolte in fondo (§8): vanno chiuse **prima** di scrivere le spec.

## 1. Descrizione

Applicazione web per il gioco del "Secret Santa". I partecipanti si iscrivono; quando le estrazioni sono aperte, ciascun partecipante estrae a sorte il nome di un altro partecipante, a cui farà un regalo di Natale. Un amministratore governa le fasi del gioco.

## 2. Attori

| Attore | Descrizione |
|---|---|
| **Partecipante** (`Participant`) | Persona iscritta al gioco. Estrae un destinatario e può consultare il proprio. |
| **Amministratore** (`Admin`) | Utente unico, predefinito nel sistema (non si registra). Apre/chiude iscrizioni ed estrazioni, rimuove partecipanti. |

## 3. Casi d'uso

```mermaid
flowchart LR
    P([Partecipante])
    A([Admin])
    P --- UC1[UC1 Iscriversi]
    P --- UC2[UC2 Estrarre il destinatario]
    P --- UC3[UC3 Consultare il proprio destinatario]
    P --- UC8[UC8 Accedere con il codice personale]
    A --- UC4[UC4 Aprire/chiudere le iscrizioni]
    A --- UC5[UC5 Aprire/chiudere le estrazioni]
    A --- UC6[UC6 Rimuovere un partecipante]
    A --- UC7[UC7 Vedere partecipanti ed estrazioni]
```

| ID | Caso d'uso | Precondizioni | Esito |
|---|---|---|---|
| UC1 | Iscriversi | Iscrizioni aperte; nome non già in uso | Il partecipante è registrato, riceve un codice personale e un cookie di sessione (vedi §6) |
| UC2 | Estrarre il destinatario | Estrazioni aperte; il partecipante non ha già estratto | Al partecipante è assegnato un destinatario |
| UC3 | Consultare il proprio destinatario | Il partecipante ha già estratto | Mostra il destinatario assegnato |
| UC4 | Aprire/chiudere le iscrizioni | Admin autenticato | Cambia `registration_open` |
| UC5 | Aprire/chiudere le estrazioni | Admin autenticato | Cambia `draw_open` |
| UC6 | Rimuovere un partecipante | Admin autenticato | Il partecipante esce dal gioco; le estrazioni che lo coinvolgono sono annullate. Se la rimozione compromette il gioco, l'admin vede prima i rischi e decide se confermare (vedi RF1, §4) |
| UC7 | Vedere partecipanti ed estrazioni | Admin autenticato | Elenco dei partecipanti e di tutte le estrazioni (chi ha estratto chi) |
| UC8 | Accedere con il codice personale | Il partecipante è registrato e non ha il cookie di sessione (altro browser, cookie cancellato) | Il partecipante è riconosciuto e riceve un nuovo cookie |

## 4. Regole di business

- **RB1 – Nessun auto-regalo:** un partecipante non può estrarre se stesso.
- **RB2 – Un solo regalo per destinatario:** ogni partecipante può essere estratto da al più un altro partecipante.
- **RB3 – Una sola estrazione per partecipante:** chi ha già estratto non può estrarre di nuovo.
- **RB4 – Completezza:** al termine del gioco ogni partecipante attivo ha un destinatario e ogni partecipante attivo è destinatario di qualcuno. L'estrazione non deve mai condurre a una situazione senza via d'uscita (es. l'ultimo partecipante che può estrarre solo se stesso). Una rimozione dell'admin invece può crearla: è consentita, ma con un avviso (RF1).
- **RB5 – Esclusi:** un partecipante rimosso dall'admin non può estrarre e non può essere estratto.
- **RB6 – Stati indipendenti:** iscrizioni ed estrazioni sono due interruttori indipendenti. In particolare, le estrazioni possono essere aperte mentre le iscrizioni sono ancora aperte.
- **RB7 – Admin predefinito:** esiste un solo admin, con credenziali configurate nel sistema; non è un partecipante e non può essere iscritto o estratto.
- **RB8 – Niente scambio reciproco, se evitabile:** se A ha estratto B, B non deve estrarre A, perché così entrambi scoprirebbero il proprio Secret Santa. Lo scambio è ammesso solo quando è l'unico modo di completare il gioco (es. due soli partecipanti). RB4 prevale su RB8.

### Requisito funzionale RF1 – Esclusione di un partecipante già coinvolto in estrazioni

Quando l'admin rimuove un partecipante X (UC6), il sistema deve:

1. **Annullare le associazioni** in cui X è coinvolto:
   - l'estrazione fatta da X (X → a): `a` torna disponibile per essere estratto;
   - l'estrazione in cui X è stato estratto da un altro partecipante `b` (b → X): `b` risulta di nuovo **senza destinatario**.
2. **Consentire a `b` di estrarre di nuovo**, rispettando RB1–RB4 e RB8 (con le estrazioni aperte). Il vecchio destinatario di `b` non è più valido: `b` si ritrova nella stessa situazione di chi non ha ancora estratto e deve semplicemente estrarre di nuovo. Non è previsto un avviso dedicato (il sistema non conserva traccia delle estrazioni annullate).
3. **Operare in modo atomico:** o si applicano tutti i passi, o non cambia nulla.
4. **Avvisare l'admin dei rischi, senza impedire la rimozione.** Prima di confermare, l'admin vede quali conseguenze avrebbe la rimozione; la rimozione è **sempre consentita**. I rischi sono:
   - **destinatario già estratto:** X era già stato estratto da `b`, che dovrà estrarre di nuovo (e forse ha già comprato il regalo);
   - **sotto la soglia minima:** dopo la rimozione restano meno di **3** partecipanti, il minimo per giocare evitando lo scambio reciproco (RB8);
   - **gioco non completabile:** dopo la rimozione resta un solo partecipante che deve ancora estrarre e l'unico destinatario libero è lui stesso. Quel partecipante non può estrarre finché non si iscrive qualcun altro.

Il codice personale e il cookie del partecipante rimosso cessano di essere validi.

## 5. Stato del gioco

Due variabili booleane indipendenti, quindi quattro stati possibili:

| `registration_open` | `draw_open` | Significato |
|---|---|---|
| no | no | Gioco chiuso (stato iniziale) |
| sì | no | Raccolta iscrizioni |
| sì | sì | Iscrizioni ed estrazioni aperte insieme |
| no | sì | Solo estrazioni |

```mermaid
stateDiagram-v2
    [*] --> Chiuso
    Chiuso --> Iscrizioni: apri iscrizioni
    Iscrizioni --> Chiuso: chiudi iscrizioni
    Chiuso --> Estrazioni: apri estrazioni
    Estrazioni --> Chiuso: chiudi estrazioni
    Iscrizioni --> IscrizioniEEstrazioni: apri estrazioni
    IscrizioniEEstrazioni --> Iscrizioni: chiudi estrazioni
    Estrazioni --> IscrizioniEEstrazioni: apri iscrizioni
    IscrizioniEEstrazioni --> Estrazioni: chiudi iscrizioni
```

## 6. Identificazione dei partecipanti (codice e cookie)

I partecipanti non hanno una password. Per essere riconosciuti si usano due meccanismi complementari.

**Codice personale.** All'iscrizione il sistema genera un codice univoco e lo mostra una sola volta, con un pulsante **"Copia negli appunti"**. Il partecipante deve conservarlo: è la "chiave" per rientrare nel gioco da un altro browser o dispositivo (UC8).

**Cookie di sessione.** Contestualmente il sistema invia un cookie nel browser del partecipante. Che cos'è, in breve:

- Un *cookie* è un piccolo dato che il **server** chiede al **browser** di memorizzare (header `Set-Cookie` nella risposta).
- Da quel momento il browser lo **rimanda automaticamente** al server a ogni richiesta successiva allo stesso sito, senza che l'utente faccia nulla.
- Il server legge il cookie e capisce "questa richiesta viene dal partecipante X", **senza chiedere di nuovo il codice**.

Lo scopo, in aula, è **saltare l'autenticazione** durante lo svolgimento del gioco: chi si è appena iscritto da quel browser è già riconosciuto per estrarre e consultare il proprio destinatario.

```mermaid
sequenceDiagram
    participant B as Browser
    participant S as Server
    B->>S: Iscrizione (nome)
    S-->>B: Codice personale + Set-Cookie (sessione)
    Note over B: Il browser memorizza il cookie
    B->>S: Estrai (il browser invia il cookie da solo)
    S-->>B: Destinatario assegnato
    Note over B,S: Da un altro browser il cookie manca: serve il codice (UC8)
```

> Limiti: chi usa lo stesso browser (o ne copia il cookie) viene riconosciuto come quel partecipante, e il cookie non protegge da chi ha accesso fisico al dispositivo. È accettabile per un gioco in aula, **non** per un sistema reale. Il cookie non deve essere leggibile da JavaScript (attributo `HttpOnly`): il dettaglio tecnico è rimandato all'analisi tecnica.

## 7. Requisiti non funzionali

- Applicazione web: backend Python (FastAPI), frontend React.
- Nessuna persistenza durevole richiesta all'inizio (dati in memoria), ma sostituibile (vedi `guidelines.md`).
- L'estrazione deve restare corretta anche con richieste concorrenti (RB2, RB3).
- Autenticazione admin minimale (credenziali predefinite); identificazione dei partecipanti come descritto in §6.

## 8. Questioni aperte e decisioni

### Decisioni prese

| ID | Domanda | Decisione |
|---|---|---|
| Q1 | Come si identifica un partecipante? | Codice personale + cookie di sessione (§6) |
| Q4 | L'admin può vedere chi ha estratto chi? | **Sì**, utile per la valutazione in aula (UC7) |
| Q5 | Si può rimuovere un partecipante a iscrizioni/estrazioni chiuse, o quando compromette il gioco? | **Sempre**, in qualsiasi stato; se la rimozione compromette il gioco l'admin è avvisato prima di confermare (RF1 punto 4) |
| Q6 | Due partecipanti possono estrarsi a vicenda (A→B e B→A)? | **No, per quanto possibile**: lo scambio rivela il Secret Santa a entrambi (RB8) |

### Questioni aperte

| ID | Domanda | Note |
|---|---|---|
| Q2 | RF1 definisce cosa fare quando si esclude un partecipante già coinvolto. Il grafo delle estrazioni resta sempre valido? | La rimozione non è mai bloccata (Q5): resta da decidere come uscire da un gioco non più completabile (vedi `proposta-lista-attesa.md`) |
| Q3 | Un nuovo iscritto durante le estrazioni aperte: come garantire RB4? | Da discutere insieme a Q2 |

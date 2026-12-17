# Spec Delta

## Purpose

Descrive l'interfaccia mobile dell'admin: l'accesso con le credenziali predefinite e un'unica schermata da cui governare le fasi del gioco, vedere partecipanti ed estrazioni e rimuovere un partecipante dopo averne visto i rischi (RB7, UC4–UC7, RF1).

## ADDED Requirements

### Requirement: Layout dell'area admin
L'area admin SHALL usare lo stesso layout dell'area partecipante, con la scritta "Area amministrazione" centrata sotto il logo e senza il link all'area admin nel footer.

#### Scenario: Header e footer dell'area admin
- **WHEN** si apre una schermata dell'area admin
- **THEN** sotto il logo compare "Area amministrazione" e il footer non contiene il link all'area admin

### Requirement: Accesso all'area admin
All'apertura dell'area admin l'interfaccia SHALL mostrare il pannello se il browser ha già eseguito il login admin, altrimenti la schermata di login (RB7).

#### Scenario: Login non ancora eseguito
- **GIVEN** il browser non ha eseguito il login admin
- **WHEN** si apre l'area admin
- **THEN** si vede la schermata di login con username, password e il pulsante per accedere

#### Scenario: Login già eseguito
- **GIVEN** l'admin ha eseguito il login da questo browser
- **WHEN** riapre l'area admin
- **THEN** vede direttamente il pannello, senza inserire di nuovo le credenziali

### Requirement: Login dell'admin
Con le credenziali corrette l'interfaccia SHALL mostrare il pannello; con credenziali errate SHALL mostrare un messaggio di errore vicino ai campi (RB7).

#### Scenario: Credenziali corrette
- **WHEN** si accede con le credenziali configurate
- **THEN** si vede il pannello dell'admin

#### Scenario: Credenziali errate
- **WHEN** si accede con una password errata
- **THEN** un messaggio di errore dice che le credenziali non sono valide, e si resta sulla schermata di login

### Requirement: Fasi del gioco nel pannello
Il pannello SHALL mostrare lo stato di iscrizioni ed estrazioni con due comandi indipendenti per aprirle e chiuderle, e SHALL mostrare lo stato aggiornato dopo ogni cambio (UC4, UC5, RB6).

#### Scenario: Stato iniziale
- **GIVEN** il gioco è appena avviato
- **WHEN** l'admin apre il pannello
- **THEN** vede iscrizioni chiuse ed estrazioni chiuse

#### Scenario: Apertura delle estrazioni a iscrizioni aperte
- **GIVEN** le iscrizioni sono aperte e le estrazioni chiuse
- **WHEN** l'admin apre le estrazioni
- **THEN** il pannello mostra iscrizioni aperte ed estrazioni aperte (UC5, RB6)

### Requirement: Partecipanti ed estrazioni nel pannello
Nella stessa schermata delle fasi, il pannello SHALL mostrare una card per ogni partecipante con il nome, il destinatario estratto oppure l'indicazione che non ha ancora estratto, e il comando per rimuoverlo; senza partecipanti SHALL mostrare un avviso di elenco vuoto (UC7).

#### Scenario: Partecipanti con e senza estrazione
- **GIVEN** "Anna", "Luca" e "Marta" sono iscritti e "Anna" ha estratto "Luca"
- **WHEN** l'admin apre il pannello
- **THEN** vede tre card: "Anna" con destinatario "Luca", "Luca" e "Marta" con l'indicazione che non hanno ancora estratto (UC7)

#### Scenario: Nessun partecipante
- **GIVEN** nessuno si è iscritto
- **WHEN** l'admin apre il pannello
- **THEN** vede l'avviso che non ci sono partecipanti

### Requirement: Rimozione con i rischi
Il comando di rimozione SHALL mostrare, prima di rimuovere, una richiesta di conferma con il nome del partecipante e gli eventuali rischi evidenziati come avviso; solo la conferma SHALL rimuovere il partecipante, dopo di che il pannello SHALL mostrare partecipanti ed estrazioni aggiornati (UC6, RF1 punto 4).

#### Scenario: Rimozione con rischi
- **GIVEN** "Anna", "Luca" e "Marta" sono iscritti e "Anna" ha estratto "Luca"
- **WHEN** l'admin tocca "Rimuovi" sulla card di "Luca"
- **THEN** la richiesta di conferma mostra il nome "Luca" e gli avvisi che era già stato estratto e che resterebbero meno di 3 partecipanti (RF1 punto 4)

#### Scenario: Rimozione senza rischi
- **GIVEN** "Anna", "Luca", "Marta" e "Paolo" sono iscritti e nessuno ha estratto
- **WHEN** l'admin tocca "Rimuovi" sulla card di "Paolo"
- **THEN** la richiesta di conferma mostra il nome "Paolo" e nessun avviso

#### Scenario: Conferma
- **GIVEN** la richiesta di conferma per "Luca" è aperta e "Anna" aveva estratto "Luca"
- **WHEN** l'admin conferma
- **THEN** la card di "Luca" sparisce e la card di "Anna" indica che non ha ancora estratto (UC6, RF1)

#### Scenario: Annullamento
- **GIVEN** la richiesta di conferma per "Luca" è aperta
- **WHEN** l'admin annulla
- **THEN** "Luca" resta tra i partecipanti e nulla cambia

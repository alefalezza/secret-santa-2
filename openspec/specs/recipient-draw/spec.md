# recipient-draw Specification

## Purpose

Descrive l'estrazione del destinatario da parte di un partecipante, le regole che deve rispettare e come si consultano le estrazioni avvenute.

## Requirements

### Requirement: Estrazione a estrazioni aperte
Un partecipante iscritto SHALL poter estrarre un destinatario solo quando le estrazioni sono aperte; in caso contrario l'estrazione è rifiutata con un errore e nulla cambia (UC2).

#### Scenario: Estrazione riuscita
- **GIVEN** le estrazioni sono aperte e "Anna", "Luca" e "Marta" sono iscritti
- **WHEN** "Anna" estrae
- **THEN** "Anna" ottiene un destinatario tra gli altri partecipanti (UC2)

#### Scenario: Estrazioni chiuse
- **GIVEN** le estrazioni sono chiuse
- **WHEN** "Anna" tenta di estrarre
- **THEN** l'estrazione è rifiutata con un errore e non viene registrata alcuna estrazione (UC2)

#### Scenario: Partecipante sconosciuto
- **GIVEN** le estrazioni sono aperte
- **WHEN** estrae una persona non iscritta
- **THEN** l'estrazione è rifiutata con un errore (UC2, I4)

### Requirement: Una sola estrazione per partecipante
Un partecipante che ha già estratto SHALL NOT poter estrarre di nuovo (RB3, I3).

#### Scenario: Seconda estrazione
- **GIVEN** le estrazioni sono aperte e "Anna" ha già estratto
- **WHEN** "Anna" tenta di estrarre ancora
- **THEN** l'estrazione è rifiutata con un errore e il suo destinatario non cambia (RB3)

### Requirement: Nessun auto-regalo
Un partecipante SHALL NOT poter estrarre sé stesso (RB1, I1).

#### Scenario: Destinatario sempre diverso dall'estrattore
- **GIVEN** le estrazioni sono aperte e "Anna" e "Luca" sono iscritti
- **WHEN** "Anna" estrae
- **THEN** il suo destinatario è "Luca" (RB1)

### Requirement: Un solo estrattore per destinatario
Un partecipante già estratto da un altro SHALL NOT poter essere estratto una seconda volta (RB2, I2).

#### Scenario: Destinatario già estratto
- **GIVEN** le estrazioni sono aperte, "Anna", "Luca" e "Marta" sono iscritti e "Anna" ha estratto "Luca"
- **WHEN** "Marta" estrae
- **THEN** il suo destinatario non è "Luca" e non è "Marta" (RB1, RB2)

### Requirement: Estrazione senza vicoli ciechi
L'estrazione SHALL essere ammessa solo se, dopo di essa, non resta un solo partecipante che deve ancora estrarre ed è anche l'unico che può ancora essere estratto, perché dovrebbe estrarre sé stesso (RB4).

#### Scenario: Scarto del candidato che crea un vicolo cieco
- **GIVEN** le estrazioni sono aperte, "Anna", "Luca" e "Marta" sono iscritti e "Anna" ha estratto "Luca"
- **WHEN** "Luca" estrae
- **THEN** il suo destinatario è "Marta", perché estrarre "Anna" lascerebbe "Marta" a dover estrarre sé stessa (RB4)

#### Scenario: Gioco completo con più partecipanti
- **GIVEN** le estrazioni sono aperte e sono iscritti N partecipanti, con N pari a 2, 3 o 5
- **WHEN** ciascun partecipante estrae una volta, in qualsiasi ordine e con qualsiasi scelta tra i candidati ammessi
- **THEN** ogni partecipante ha un destinatario, nessuno ha sé stesso e nessun partecipante è destinatario di due estrazioni (RB1–RB4, I1–I3)
- **AND** con N pari a 3 o 5 nessuna coppia di partecipanti si è estratta a vicenda (RB8)

### Requirement: Niente scambio reciproco, se evitabile
L'estrazione SHALL preferire i candidati che non hanno già estratto chi estrae e che non lasciano uno scambio reciproco obbligato, cioè: due soli partecipanti che devono ancora estrarre e sono anche gli unici estraibili, oppure un solo partecipante che deve ancora estrarre il cui unico destinatario possibile lo ha già estratto. Solo se nessun candidato rispetta questa condizione SHALL essere ammesso lo scambio reciproco, perché RB4 prevale (RB8).

#### Scenario: Scarto dello scambio diretto
- **GIVEN** le estrazioni sono aperte, "Anna", "Luca", "Marta" e "Paolo" sono iscritti e "Anna" ha estratto "Luca"
- **WHEN** "Luca" estrae
- **THEN** il suo destinatario non è "Anna" (RB8)

#### Scenario: Scarto del giro che lascia uno scambio obbligato
- **GIVEN** le estrazioni sono aperte, "Anna", "Luca", "Marta", "Paolo" e "Sara" sono iscritti, "Anna" ha estratto "Luca" e "Luca" ha estratto "Marta"
- **WHEN** "Marta" estrae
- **THEN** il suo destinatario non è "Anna", perché "Paolo" e "Sara" potrebbero solo estrarsi a vicenda (RB8)

#### Scenario: Scambio inevitabile con due partecipanti
- **GIVEN** le estrazioni sono aperte, solo "Anna" e "Luca" sono iscritti e "Anna" ha estratto "Luca"
- **WHEN** "Luca" estrae
- **THEN** il suo destinatario è "Anna" (RB4 prevale su RB8)

### Requirement: Nessun destinatario disponibile
Se non esiste alcun destinatario ammesso per il partecipante che estrae, l'estrazione SHALL essere rifiutata con un errore e nulla cambia.

#### Scenario: Un solo partecipante
- **GIVEN** le estrazioni sono aperte e solo "Anna" è iscritta
- **WHEN** "Anna" tenta di estrarre
- **THEN** l'estrazione è rifiutata con un errore (RB1, RB4)

### Requirement: Scelta del destinatario sostituibile
La scelta del destinatario SHALL essere effettuata da una strategia sostituibile, che sceglie soltanto tra i candidati già ammessi dalle regole RB1–RB4 e RB8.

#### Scenario: Strategia personalizzata
- **GIVEN** una strategia diversa da quella casuale, che sceglie sempre l'ultimo candidato ammesso
- **WHEN** i partecipanti estraggono
- **THEN** il gioco usa la scelta di quella strategia, sempre tra i candidati ammessi da RB1–RB4 e RB8

#### Scenario: Strategia casuale
- **GIVEN** la strategia casuale
- **WHEN** ogni partecipante estrae in molte partite diverse
- **THEN** ogni partita termina con un'assegnazione completa e valida (RB1–RB4, RB8)

### Requirement: Consultazione delle estrazioni
Il gioco SHALL permettere di conoscere il destinatario di un partecipante, oppure l'assenza di destinatario se non ha estratto (UC3), e l'elenco completo delle estrazioni avvenute (UC7).

#### Scenario: Partecipante che ha estratto
- **GIVEN** "Anna" ha estratto "Luca"
- **WHEN** si consulta il destinatario di "Anna"
- **THEN** il risultato è "Luca" (UC3)

#### Scenario: Partecipante che non ha estratto
- **GIVEN** "Anna" non ha ancora estratto
- **WHEN** si consulta il destinatario di "Anna"
- **THEN** non risulta alcun destinatario (UC3)

#### Scenario: Elenco delle estrazioni
- **GIVEN** "Anna" ha estratto "Luca" e "Luca" ha estratto "Marta"
- **WHEN** si consulta l'elenco delle estrazioni
- **THEN** l'elenco contiene esattamente le due associazioni Anna→Luca e Luca→Marta (UC7)

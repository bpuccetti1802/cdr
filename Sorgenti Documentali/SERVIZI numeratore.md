# Numerazione comunale – Servizi esposti

Modulo: `be-ansc-numerazione-comunale` (Spring Boot 4.1.0, Java 25, Oracle, schema `MATR_USR`)

- **Base URL**: `http://<host>:8086/numerazione-comunale` (porta `SERVER_PORT`, context-path `/numerazione-comunale`)
- **Autenticazione**: JWT tramite `RestSecurity` (header `Authorization: Bearer ...` oppure cookie `Bearer` con origin-check). Senza token le chiamate rispondono `401`. Il profilo `local` apre tutto (`SecurityConfig`).
- **CORS**: metodi `GET, POST, PUT, OPTIONS`, origini da `CORS_ALLOWED_ORIGINS` (default `http://localhost:4200`).
- **Documentazione API**: OpenAPI su `/openapi`, Swagger UI su `/swagger-ui`. Actuator: `health`, `info`, `metrics`.

## Concetti

Il modulo gestisce il contatore dei numeri comunali (una riga per anno in `NUMERATORE_COMUNALE`) e due modalità d'uso:

1. **Stacco diretto** (`/api/v1/numeratore`): il numero viene staccato e basta, senza prenotazione. Lo usa la validazione di un evento.
2. **Prenotazione** (`/api/v1/numerazione`): i numeri vengono staccati e registrati (`PRENOTAZIONE_ATTI` + `DATI_ATTO_ESTERNO`); poi si decide se usarli o scartarli.

### Stati di un numero prenotato (`StatoNumeroPrenotato`, dominio SIDe_17)

| Codice | Descrizione      | Note                                              |
|--------|------------------|---------------------------------------------------|
| `1`    | Disponibile      | Stato iniziale dopo la richiesta                  |
| `2`    | Utilizzato       | Impostato da `/utilizza`                          |
| `3`    | Scartato         | Impostato da `/scarta`; reversibile               |
| `4`    | Evento acquisito | Previsto dal dominio, non impostato da questi servizi |

Transizioni gestite: `1 → 2` (utilizza), `1 → 3` (scarta), `3 → 1` (ritorna-disponibile). `utilizza` e `scarta` non controllano lo stato di partenza.

---

## 1. Stacco diretto – `/api/v1/numeratore`

### `POST /api/v1/numeratore`

Stacca N numeri consecutivi dal contatore dell'anno e li restituisce in ordine crescente. Non registra nulla in `PRENOTAZIONE_ATTI`.

| Parametro (query) | Tipo | Obbligatorio | Default            |
|-------------------|------|--------------|--------------------|
| `anno`            | int  | no           | anno corrente      |
| `quantita`        | int  | no           | `1`                |

**Esempio**: `POST /api/v1/numeratore?anno=2026&quantita=3` → `[101, 102, 103]`

**Logica** (`NumeratoreComunaleService.stacca`):
- la riga del contatore è letta con lock fino al commit, così la serie è contigua e non si sovrappone a quella di altre richieste;
- partecipa alla transazione del chiamante;
- aggiorna `progressivoAtto` e `dtAggiornamento`.

**Errori**:

| Status | Causa |
|--------|-------|
| 400    | anno mancante o `quantita < 1` |
| 404    | nessun numeratore per l'anno (la creazione automatica della riga è disattivata: va creata a mano) |
| 409    | numeri esauriti: oltre 999.999 (`PG_ATTO` è `NUMBER(6,0)`) |

**Chiamanti**: `ansc-costruzione-modello` e `ansc-soggetto` (`NumeratoreComunaleClient`, gruppo `numeratore-comunale`, URL `NUMERATORE_COMUNALE_URL`).

---

## 2. Numerazione con prenotazione – `/api/v1/numerazione`

### `POST /api/v1/numerazione/richiesta`

Stacca numeri consecutivi e registra la richiesta e una riga per ogni numero (stato `1`). Tutto in un'unica transazione: se qualcosa fallisce il contatore non avanza.

**Body** (`RichiestaNumerazioneComunaleRequestDTO`):

```json
{ "anno": 2026, "numeroElementi": 5 }
```

| Campo            | Vincoli                         |
|------------------|---------------------------------|
| `anno`           | obbligatorio, tra 2023 e 9999   |
| `numeroElementi` | obbligatorio, tra 1 e 999       |

**Risposta**: `List<NumerazioneComunaleResponseDTO>` (un elemento per numero staccato).

```json
[
  {
    "idRichiesta": 42,
    "operatore": "admin",
    "dataRichiesta": "24/11/2026",
    "anno": 2026,
    "numero": 101,
    "idAnsc": null,
    "stato": "1",
    "descrizioneStato": "Disponibile",
    "idAttoSipo": null
  }
]
```

**Errori**: 400 (validazione), 404 (numeratore assente per l'anno), 409 (numeri esauriti).

> L'operatore è oggi fisso a `admin` (TODO nel codice: dovrà essere l'utente autenticato).

---

### `GET /api/v1/numerazione/ricerca`

Ricerca paginata dei numeri staccati. Ogni filtro nullo o vuoto viene ignorato.

| Parametro (query) | Tipo        | Descrizione |
|-------------------|-------------|-------------|
| `stato`           | string      | `1`, `2`, `3`, `4` |
| `idAttoSipo`      | long        | atto SIPO che ha usato il numero |
| `numero`          | int         | numero comunale |
| `richiestaDa`     | `yyyy-MM-dd`| data richiesta ≥ (inclusa) |
| `richiestaA`      | `yyyy-MM-dd`| data richiesta ≤ (intera giornata inclusa) |
| `operatore`       | string      | operatore della richiesta |
| `page`            | int         | pagina, da 0 (default `0`) |
| `size`            | int         | elementi per pagina (default `10`, minimo 1) |
| `sortBy`          | string      | `idRichiesta`, `operatore`, `dataRichiesta`, `anno`, `numero`, `idAnsc`, `stato`, `idAttoSipo`, oppure `descrizioneStato` |
| `sortDirection`   | `ASC`/`DESC`| default `ASC` |

**Ordinamento di default** (senza `sortBy`): richiesta più recente per prima, poi `idRichiesta` decrescente e numero crescente. Con `sortBy` esplicito vengono aggiunti `idRichiesta` e `numero` come criteri di spareggio. `descrizioneStato` è ordinato direttamente nella query (CASE sulla descrizione).

**Risposta**: `PagedModel<NumerazioneComunaleResponseDTO>` (contenuto in `content`, dati di paginazione in `page`).

**Errori**: 400 se `page < 0`, `size < 1`, `richiestaDa` successiva a `richiestaA`, `sortBy` non ammesso o `sortDirection` diversa da ASC/DESC.

---

### `GET /api/v1/numerazione/riepilogo`

Situazione dell'anno precedente e di quello corrente (in questo ordine). Nessun parametro.

```json
[
  { "anno": 2025, "prossimoNumero": 480, "disponibili": 3, "utilizzati": 470, "scartati": 6, "buchi": 0 },
  { "anno": 2026, "prossimoNumero": 0,   "disponibili": 0, "utilizzati": 0,   "scartati": 0, "buchi": 0 }
]
```

| Campo            | Significato |
|------------------|-------------|
| `prossimoNumero` | ultimo progressivo staccato + 1; `0` se l'anno non ha il numeratore |
| `disponibili`, `utilizzati`, `scartati` | conteggi per stato (lo stato `4` non è conteggiato) |
| `buchi`          | numeri mancanti in `DATI_ATTO_ESTERNO` tra il minimo e il massimo registrati |

Ogni contatore vale `0` dove mancano i dati. La lettura del contatore avviene senza lock.

---

### `PUT /api/v1/numerazione/utilizza`

Segna un numero come utilizzato (stato `2`).

**Body** (`NumerazioneStatoRequestDTO`):

```json
{ "idRichiesta": 42, "numeroAttoComunale": 101, "idAnsc": "ANSC123", "idAttoSipo": 9001 }
```

| Campo                | Obbligatorio |
|----------------------|--------------|
| `idRichiesta`        | sì |
| `numeroAttoComunale` | sì |
| `idAnsc`             | sì (salvato in `idAnscCollegato`, viene fatto trim) |
| `idAttoSipo`         | no |

**Errori**: 400 (campi obbligatori mancanti), 404 (numero non trovato per quella richiesta). Risposta `200` senza body.

---

### `PUT /api/v1/numerazione/scarta`

Segna un numero come scartato (stato `3`).

**Body**: `NumerazioneStatoRequestDTO` con `idRichiesta` e `numeroAttoComunale` obbligatori; `idAttoSipo` facoltativo (l'atto per cui era stato richiesto). `idAnsc` ignorato.

**Errori**: 400, 404. Risposta `200` senza body.

---

### `PUT /api/v1/numerazione/ritorna-disponibile`

Un numero scartato torna disponibile (`3 → 1`) e perde il legame con `idAttoSipo`.

**Body**: `NumerazioneStatoRequestDTO` con `idRichiesta` e `numeroAttoComunale` obbligatori.

**Errori**: 400 (campi mancanti), 404 (numero non trovato), **409** (il numero non è nello stato scartato). Risposta `200` senza body.

---

## Riepilogo endpoint

| Metodo | Path                                      | Scopo                                   |
|--------|-------------------------------------------|-----------------------------------------|
| POST   | `/api/v1/numeratore`                      | Stacco diretto senza prenotazione       |
| POST   | `/api/v1/numerazione/richiesta`           | Richiesta e registrazione di N numeri   |
| GET    | `/api/v1/numerazione/ricerca`             | Ricerca paginata e ordinabile           |
| GET    | `/api/v1/numerazione/riepilogo`           | Riepilogo anno precedente e corrente    |
| PUT    | `/api/v1/numerazione/utilizza`            | Numero → utilizzato                     |
| PUT    | `/api/v1/numerazione/scarta`              | Numero → scartato                       |
| PUT    | `/api/v1/numerazione/ritorna-disponibile` | Numero scartato → disponibile           |

## Configurazione utile

| Variabile                                  | Default                     |
|--------------------------------------------|-----------------------------|
| `SERVER_PORT`                              | `8086`                      |
| `DB_URL`, `DB_USERNAME`, `DB_PASSWORD`     | (obbligatorie)              |
| `DB_SCHEMA`                                | `MATR_USR`                  |
| `CORS_ALLOWED_ORIGINS`                     | `http://localhost:4200`     |
| `SECURITY_SIGNING_KEY`, `SECURITY_JWT_*`   | vuote                       |

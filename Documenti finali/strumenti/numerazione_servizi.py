# -*- coding: utf-8 -*-
"""Il capitolo delle API del servizio della numerazione comunale, comune a due documenti.

Fonte: «Sorgenti Documentali/SERVIZI numeratore.md» (27/11/2026), la descrizione dei servizi
esposti dal modulo be-ansc-numerazione-comunale scritta dagli sviluppatori. Lo stesso testo
entra nel documento di processo (PROCESSO_Numerazione-Comunale, capitolo di primo livello) e
nell'analisi dell'integrazione (paragrafo di secondo livello del capitolo «La numerazione
comunale»): per questo i blocchi si generano con il livello di partenza come parametro, e i
due capitoli non possono divergere.

Tipi di blocco: ('h', scarto, testo) · ('p', testo) · ('v', testa, corpo) ·
('tab', righe, larghezze) · ('mono', righe).
"""
import docx_comune as D
from docx.text.paragraph import Paragraph

SERVIZIO = 'be-ansc-numerazione-comunale'


def blocchi(rif):
    """`rif` = come il documento cita la fonte (es. «[R6]»)."""
    B = []
    h = lambda s, t: B.append(('h', s, t))          # noqa: E731
    p = lambda t: B.append(('p', t))                 # noqa: E731
    v = lambda a, b: B.append(('v', a, b))           # noqa: E731
    tab = lambda r, w: B.append(('tab', r, w))       # noqa: E731
    mono = lambda r: B.append(('mono', r))           # noqa: E731

    p(f'Il servizio {SERVIZIO} (Spring Boot, base dati Oracle, schema MATR_USR) gestisce il '
      'numeratore dell’anno e due modi di usarlo, che corrispondono a due gruppi di operazioni '
      f'[{rif}]. Lo stacco diretto preleva i numeri dal numeratore e li restituisce, senza '
      'registrarli: è quello che usa la validazione di un evento. La numerazione con '
      'prenotazione stacca i numeri e li registra in PRENOTAZIONE_ATTI e DATI_ATTO_ESTERNO; '
      'poi si decide se usarli o scartarli. Le operazioni sono sette.')
    p('Ciò che non coprono — la registrazione a posteriori di un numero già usato, lo stato 4 '
      'Evento acquisito, la creazione della riga di un anno nuovo, il controllo dello stato di '
      'partenza nei cambi di stato, l’operatore reale della richiesta (oggi sempre «admin») — '
      'manca ed è registrato come OP-79 dell’analisi; che lo stacco diretto non registri i '
      'numeri degli atti formati in SIPO è OP-106.')
    tab([['Elemento', 'Valore'],
         ['Percorso di contesto', '/numerazione-comunale, sulla porta indicata da SERVER_PORT '
          '(predefinita 8086).'],
         ['Gruppi di operazioni', '/api/v1/numeratore per lo stacco diretto; /api/v1/numerazione '
          'per la numerazione con prenotazione. Nel testo le operazioni si citano con l’ultimo '
          'segmento del percorso: POST /numeratore, POST /richiesta, GET /ricerca, GET '
          '/riepilogo, PUT /utilizza, PUT /scarta, PUT /ritorna-disponibile.'],
         ['Content-Type', 'application/json'],
         ['Autenticazione', 'Token JWT verificato da RestSecurity, nell’intestazione '
          'Authorization: Bearer oppure nel cookie Bearer con il controllo dell’origine. Senza '
          'token le chiamate rispondono 401. Il profilo local apre tutte le operazioni: non va '
          'attivato fuori dagli ambienti di sviluppo.'],
         ['Ruoli', 'Non dichiarati: ogni utente autenticato può chiamare ogni operazione.'],
         ['CORS', 'Metodi GET, POST, PUT e OPTIONS; origini da CORS_ALLOWED_ORIGINS '
          '(predefinita http://localhost:4200).'],
         ['Documentazione e salute', 'Contratto OpenAPI su /openapi, Swagger UI su /swagger-ui; '
          'Actuator con health, info e metrics.'],
         ['Chiave di un numero', 'La coppia (idRichiesta, numeroAttoComunale), dove idRichiesta '
          'è PRENOTAZIONE_ATTI.ID_PRENOTAZIONE_ATTI. Vale per le sole operazioni della '
          'prenotazione: un numero dello stacco diretto non ha richiesta né riga.'],
         ['Configurazione', 'DB_URL, DB_USERNAME e DB_PASSWORD obbligatorie; DB_SCHEMA '
          '(predefinito MATR_USR); SECURITY_SIGNING_KEY e SECURITY_JWT_*, vuote per difetto.']],
        [1.7, 4.6])

    h(1, 'Le operazioni in sintesi')
    tab([['#', 'Operazione', 'Che cosa fa', 'Esito positivo', 'Errori'],
         ['1', 'POST /api/v1/numeratore', 'Stacca N numeri consecutivi e li restituisce, senza '
          'registrarli.', '200 OK, lista di numeri', '400, 404, 409'],
         ['2', 'POST /api/v1/numerazione/richiesta', 'Stacca N numeri consecutivi e li registra '
          'nello stato 1 Disponibile, con la richiesta.', '200 OK, lista di '
          'NumerazioneComunaleResponseDTO', '400, 404, 409'],
         ['3', 'GET /api/v1/numerazione/ricerca', 'Ricerca paginata e ordinabile dei numeri '
          'registrati.', '200 OK, PagedModel<NumerazioneComunaleResponseDTO>', '400'],
         ['4', 'GET /api/v1/numerazione/riepilogo', 'Situazione della serie dell’anno '
          'precedente e del corrente.', '200 OK, lista di due voci', '—'],
         ['5', 'PUT /api/v1/numerazione/utilizza', 'Porta un numero allo stato 2 Utilizzato, '
          'con l’identificativo nazionale e, se indicato, l’atto di SIPO.', '200 OK, senza '
          'corpo', '400, 404'],
         ['6', 'PUT /api/v1/numerazione/scarta', 'Porta un numero allo stato 3 Scartato.',
          '200 OK, senza corpo', '400, 404'],
         ['7', 'PUT /api/v1/numerazione/ritorna-disponibile', 'Riporta un numero Scartato allo '
          'stato 1 Disponibile e toglie il legame con l’atto di SIPO.', '200 OK, senza corpo',
          '400, 404, 409']],
        [0.3, 1.9, 2.2, 1.2, 0.7])

    h(1, 'Gli stati del numero')
    p('Gli stati sono quelli del dominio di Side SIDe_17 (StatoNumeroPrenotato) e valgono per i '
      'soli numeri della prenotazione.')
    tab([['Codice', 'Stato', 'Come ci si arriva'],
         ['1', 'Disponibile', 'Alla creazione, con POST /richiesta; da Scartato, con PUT '
          '/ritorna-disponibile.'],
         ['2', 'Utilizzato', 'PUT /utilizza.'],
         ['3', 'Scartato', 'PUT /scarta. Non è finale: PUT /ritorna-disponibile lo annulla.'],
         ['4', 'Evento acquisito', 'Previsto dal dominio, non impostato da alcuna operazione '
          '(OP-79).']],
        [0.7, 1.4, 4.2])
    p('Il servizio gestisce tre passaggi: da 1 a 2 (utilizza), da 1 a 3 (scarta) e da 3 a 1 '
      '(ritorna-disponibile). Soltanto l’ultimo controlla lo stato di partenza: PUT /utilizza e '
      'PUT /scarta non lo controllano, quindi un numero Utilizzato può essere scartato e uno '
      'Scartato utilizzato. Che a cambiare stato siano i soli numeri Disponibili lo garantiscono, '
      'oggi, le pagine e i chiamanti (OP-79).')

    h(1, 'L’oggetto di risposta: NumerazioneComunaleResponseDTO')
    p('Lo restituiscono POST /richiesta, uno per numero staccato, e GET /ricerca, dentro la '
      'pagina dei risultati.')
    tab([['Campo', 'Tipo', 'Descrizione'],
         ['idRichiesta', 'Long', 'PRENOTAZIONE_ATTI.ID_PRENOTAZIONE_ATTI.'],
         ['operatore', 'String', 'L’operatore della richiesta. Oggi è sempre «admin»: dovrà '
          'essere l’utente autenticato.'],
         ['dataRichiesta', 'String', 'Formato gg/MM/aaaa.'],
         ['anno', 'Integer', 'L’anno della serie.'],
         ['numero', 'Integer', 'Il numero comunale.'],
         ['idAnsc', 'String', 'L’identificativo nazionale registrato con PUT /utilizza; null '
          'in risposta a POST /richiesta.'],
         ['stato', 'String', 'Il codice dello stato (si veda «Gli stati del numero»).'],
         ['descrizioneStato', 'String', 'La descrizione dello stato: Disponibile, Utilizzato, '
          'Scartato, Evento acquisito.'],
         ['idAttoSipo', 'Long', 'DATI_ATTO_ESTERNO.ID_ATTO_SIPO; null se il numero non è legato '
          'a un atto.']],
        [1.4, 0.8, 4.1])

    # 1 ─ stacco diretto
    h(1, 'POST /numeratore – stacco diretto')
    p('Stacca N numeri consecutivi dal numeratore dell’anno e li restituisce in ordine '
      'crescente. Non registra nulla: né la richiesta né i numeri compaiono in '
      'PRENOTAZIONE_ATTI o in DATI_ATTO_ESTERNO, quindi i numeri staccati così non hanno uno '
      'stato e non si vedono nella ricerca. È l’operazione che usa la validazione di un evento: '
      'la chiamano i moduli ansc-costruzione-modello e ansc-soggetto, con il client '
      'NumeratoreComunaleClient, all’indirizzo della variabile NUMERATORE_COMUNALE_URL.')
    h(2, 'Parametri di query')
    tab([['Parametro', 'Tipo', 'Obbligatorio', 'Predefinito'],
         ['anno', 'int', 'No', 'L’anno corrente'],
         ['quantita', 'int', 'No', '1']],
        [1.6, 1.0, 1.4, 2.3])
    h(2, 'Esempio')
    mono(['POST /numerazione-comunale/api/v1/numeratore?anno=2026&quantita=3',
          'Risposta 200 OK: [101, 102, 103]'])
    h(2, 'Logica')
    v('Serializzazione. ', 'La riga dell’anno in NUMERATORE_COMUNALE si legge con il blocco fino '
      'alla conferma: la serie è contigua e non si sovrappone a quella di richieste '
      'contemporanee.')
    v('Transazione. ', 'L’operazione partecipa alla transazione del chiamante. Chiamata '
      'attraverso il client HTTP, la transazione è quella della chiamata: il numero è consumato '
      'quando la risposta torna, e se il deposito poi fallisce non rientra nel numeratore. Il '
      'riuso spetta al chiamante, che conserva il numero sull’atto.')
    v('Avanzamento. ', 'Aggiorna PG_ATTO, l’ultimo numero staccato, e DT_AGGIORNAMENTO.')
    h(2, 'Errori')
    tab([['HTTP', 'Condizione'],
         ['400', 'Anno mancante oppure quantita minore di 1.'],
         ['404', 'Nessun numeratore per l’anno: la creazione automatica della riga è '
          'disattivata, la riga va creata a mano (OP-79).'],
         ['409', 'Numeri esauriti: oltre 999.999, perché PG_ATTO è NUMBER(6,0).']],
        [0.8, 5.5])

    # 2 ─ richiesta
    h(1, 'POST /richiesta – stacco con prenotazione')
    p('Stacca numeri consecutivi e registra la richiesta in PRENOTAZIONE_ATTI e una riga per '
      'ogni numero in DATI_ATTO_ESTERNO, nello stato 1 Disponibile. Tutto avviene in un’unica '
      'transazione: se qualcosa fallisce, il numeratore non avanza.')
    h(2, 'Corpo della richiesta')
    p('Il corpo è RichiestaNumerazioneComunaleRequestDTO, con entrambi i campi obbligatori.')
    tab([['Campo', 'Tipo', 'Obbligatorio', 'Vincolo'],
         ['anno', 'Integer', 'Sì', 'Da 2023 a 9999'],
         ['numeroElementi', 'Integer', 'Sì', 'Da 1 a 999']],
        [1.6, 1.0, 1.2, 2.5])
    h(2, 'Esempio')
    mono(['POST /numerazione-comunale/api/v1/numerazione/richiesta',
          '{ "anno": 2026, "numeroElementi": 5 }',
          'Risposta 200 OK, una voce per ogni numero staccato:',
          '[',
          '  { "idRichiesta": 42, "operatore": "admin", "dataRichiesta": "24/11/2026",',
          '    "anno": 2026, "numero": 101, "idAnsc": null, "stato": "1",',
          '    "descrizioneStato": "Disponibile", "idAttoSipo": null },',
          '  …',
          ']'])
    h(2, 'Errori')
    tab([['HTTP', 'Condizione'],
         ['400', 'Corpo mancante, campi mancanti o fuori intervallo.'],
         ['404', 'Nessun numeratore per l’anno.'],
         ['409', 'Numeri esauriti.']],
        [0.8, 5.5])

    # 3 ─ ricerca
    h(1, 'GET /ricerca – ricerca dei numeri')
    p('Ricerca paginata dei numeri registrati. Ogni filtro nullo o vuoto viene ignorato.')
    h(2, 'Parametri di query')
    tab([['Parametro', 'Tipo', 'Predefinito', 'Significato'],
         ['stato', 'String', '—', '1, 2, 3 o 4.'],
         ['idAttoSipo', 'Long', '—', 'L’atto di SIPO che ha usato il numero.'],
         ['numero', 'Integer', '—', 'Il numero comunale.'],
         ['richiestaDa', 'Data aaaa-MM-gg', '—', 'Data della richiesta maggiore o uguale '
          '(inclusa).'],
         ['richiestaA', 'Data aaaa-MM-gg', '—', 'Data della richiesta minore o uguale '
          '(inclusa l’intera giornata).'],
         ['operatore', 'String', '—', 'L’operatore della richiesta.'],
         ['page', 'int', '0', 'La pagina, da 0.'],
         ['size', 'int', '10', 'Elementi per pagina, almeno 1.'],
         ['sortBy', 'String', '—', 'idRichiesta, operatore, dataRichiesta, anno, numero, '
          'idAnsc, stato, idAttoSipo oppure descrizioneStato.'],
         ['sortDirection', 'String', 'ASC', 'ASC o DESC.']],
        [1.2, 1.3, 0.9, 2.9])
    p('Senza sortBy i risultati escono con la richiesta più recente per prima, poi per '
      'idRichiesta decrescente e per numero crescente. Con sortBy esplicito, idRichiesta e '
      'numero si aggiungono come criteri di spareggio; descrizioneStato si ordina nella query, '
      'sulla descrizione dello stato. La ricerca non ha un filtro per anno né per richiesta.')
    h(2, 'Esempio')
    mono(['GET /numerazione-comunale/api/v1/numerazione/ricerca?stato=1&page=0&size=20',
          'Risposta 200 OK, PagedModel<NumerazioneComunaleResponseDTO>:',
          '{ "content": [ { "idRichiesta": 42, "numero": 101, "stato": "1", … } ],',
          '  "page": { "size": 20, "number": 0, "totalElements": 1, "totalPages": 1 } }'])
    h(2, 'Errori')
    tab([['HTTP', 'Condizione'],
         ['400', 'page negativo, size minore di 1, richiestaDa successiva a richiestaA, sortBy '
          'non ammesso, sortDirection diversa da ASC e DESC.']],
        [0.8, 5.5])

    # 4 ─ riepilogo
    h(1, 'GET /riepilogo – la situazione delle serie')
    p('Restituisce la situazione dell’anno precedente e di quello corrente, in quest’ordine. Non '
      'ha parametri.')
    mono(['GET /numerazione-comunale/api/v1/numerazione/riepilogo',
          '[ { "anno": 2025, "prossimoNumero": 480, "disponibili": 3, "utilizzati": 470,',
          '    "scartati": 6, "buchi": 0 },',
          '  { "anno": 2026, "prossimoNumero": 0, "disponibili": 0, "utilizzati": 0,',
          '    "scartati": 0, "buchi": 0 } ]'])
    tab([['Campo', 'Significato'],
         ['prossimoNumero', 'L’ultimo numero staccato più uno; 0 se l’anno non ha la riga del '
          'numeratore.'],
         ['disponibili, utilizzati, scartati', 'I numeri registrati per stato; lo stato 4 non '
          'si conta.'],
         ['buchi', 'I numeri che mancano in DATI_ATTO_ESTERNO fra il minimo e il massimo '
          'registrati.']],
        [1.9, 4.4])
    p('Ogni contatore vale 0 dove mancano i dati, e il numeratore si legge senza blocco: il '
      'prossimo numero è quindi una fotografia. Poiché i numeri dello stacco diretto non si '
      'registrano, i buchi comprendono anche i numeri degli atti formati in SIPO compresi fra il '
      'primo e l’ultimo numero prenotato (OP-106).')

    # 5 ─ utilizza
    h(1, 'PUT /utilizza – numero utilizzato')
    p('Porta il numero allo stato 2 Utilizzato e registra l’identificativo nazionale dell’atto '
      'che lo porta.')
    h(2, 'Corpo della richiesta')
    tab([['Campo', 'Obbligatorio', 'Significato'],
         ['idRichiesta', 'Sì', 'La richiesta da cui il numero proviene.'],
         ['numeroAttoComunale', 'Sì', 'Il numero.'],
         ['idAnsc', 'Sì', 'L’identificativo nazionale; si salva in ID_ANSC_COLLEGATO, senza '
          'spazi iniziali e finali.'],
         ['idAttoSipo', 'No', 'L’atto di SIPO che ha usato il numero.']],
        [1.7, 1.1, 3.5])
    p('Il corpo è NumerazioneStatoRequestDTO, lo stesso delle altre due operazioni di cambio di '
      'stato.')
    h(2, 'Esempio')
    mono(['PUT /numerazione-comunale/api/v1/numerazione/utilizza',
          '{ "idRichiesta": 42, "numeroAttoComunale": 101, "idAnsc": "ANSC123", '
          '"idAttoSipo": 9001 }',
          'Risposta 200 OK, senza corpo.'])
    h(2, 'Errori')
    tab([['HTTP', 'Condizione'],
         ['400', 'Campi obbligatori mancanti.'],
         ['404', 'Numero non trovato per quella richiesta.']],
        [0.8, 5.5])

    # 6 ─ scarta
    h(1, 'PUT /scarta – numero scartato')
    p('Porta il numero allo stato 3 Scartato. Il corpo è NumerazioneStatoRequestDTO: idRichiesta '
      'e numeroAttoComunale obbligatori; idAttoSipo facoltativo, l’atto per cui il numero era '
      'stato chiesto; idAnsc ignorato. Risposta 200 OK, senza corpo.')
    mono(['PUT /numerazione-comunale/api/v1/numerazione/scarta',
          '{ "idRichiesta": 42, "numeroAttoComunale": 102 }'])
    tab([['HTTP', 'Condizione'],
         ['400', 'Campi obbligatori mancanti.'],
         ['404', 'Numero non trovato per quella richiesta.']],
        [0.8, 5.5])

    # 7 ─ ritorna disponibile
    h(1, 'PUT /ritorna-disponibile – scarto annullato')
    p('Un numero Scartato torna Disponibile e perde il legame con l’atto di SIPO. Il corpo è '
      'NumerazioneStatoRequestDTO, con idRichiesta e numeroAttoComunale obbligatori. Risposta '
      '200 OK, senza corpo.')
    mono(['PUT /numerazione-comunale/api/v1/numerazione/ritorna-disponibile',
          '{ "idRichiesta": 42, "numeroAttoComunale": 102 }'])
    tab([['HTTP', 'Condizione'],
         ['400', 'Campi obbligatori mancanti.'],
         ['404', 'Numero non trovato per quella richiesta.'],
         ['409', 'Il numero non è nello stato Scartato.']],
        [0.8, 5.5])
    return B


def svuota_e_scrivi(doc, titolo_heading, livello, nuovo_titolo, lista, modello):
    """Svuota la sezione (fino al prossimo heading di livello <= livello) e la riscrive.

    Si ferma se uno degli elementi da togliere porta l'ancora di un commento di Word.
    """
    elementi = D.sezione(doc, titolo_heading, livello)
    assert elementi, f'sezione non trovata: {titolo_heading}'
    for ch in elementi[1:]:
        if D.ha_commenti(ch):
            raise SystemExit(f'commento nella sezione «{titolo_heading}»: non si cancella')
    testa = elementi[0]
    D.testo_di(Paragraph(testa, doc), nuovo_titolo)
    for ch in elementi[1:]:
        ch.getparent().remove(ch)
    dopo = testa.getnext()
    for b in lista:
        if b[0] == 'h':
            D.para(doc, dopo, b[2], stile=f'Heading {livello + b[1]}')
        elif b[0] == 'p':
            D.para(doc, dopo, b[1])
        elif b[0] == 'v':
            D.voce(doc, dopo, b[1], b[2])
        elif b[0] == 'tab':
            D.tabella(doc, dopo, b[1], modello, larghezze=b[2])
        elif b[0] == 'mono':
            D.ddl(doc, dopo, b[1])
    return len(lista)

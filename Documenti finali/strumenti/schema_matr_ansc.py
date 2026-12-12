# -*- coding: utf-8 -*-
"""Lettura degli script della base dati dell'integrazione SIPO-ANSC (schema MATR_USR).

Legge DIRETTAMENTE gli zip consegnati dagli sviluppatori in «Sorgenti Documentali/Database/»
(TABELLE - CREAZIONE, VISTE - CREAZIONE, VISTE - AGGIORNAMENTI, TRIGGER, DML - INSERT,
DML - UPDATE), escluse le cartelle Old/, BACKUP/ e «Backup dati/», più gli ALTER delle tabelle
esistenti, che stanno solo in «Sorgenti Documentali/DDL Roma/COLLAUDO - DDL e DML/TABELLE - ALTER».

    from schema_matr_ansc import leggi
    m = leggi()      # {'tabelle': {...}, 'viste': {...}, 'trigger': [...], 'dml': {...}, ...}

La lettura è tollerante: gli script hanno parentesi mancanti e «;» assenti, e ogni anomalia
incontrata è annotata in m['anomalie'] invece di fermare la lettura.
"""
import io
import os
import re
import zipfile

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, '..', '..'))
DB = os.path.join(RADICE, 'Sorgenti Documentali', 'Database')
ALTER = os.path.join(RADICE, 'Sorgenti Documentali', 'DDL Roma', 'COLLAUDO - DDL e DML',
                     'TABELLE - ALTER')

TIPI = (r'NUMBER|VARCHAR2|NVARCHAR2|VARCHAR|CHAR|NCHAR|DATE|TIMESTAMP|CLOB|NCLOB|BLOB|'
        r'INTEGER|FLOAT|RAW|LONG|XMLTYPE|BOOLEAN')
ESCLUSI = ('/Old/', '/BACKUP/', '/Backup dati/')


def _testo(b):
    s = b.decode('utf-8', errors='replace').replace('\r', '')
    return s


def file_zip(nome_zip):
    """[(percorso interno, testo)] dei .sql di uno zip, escluse le cartelle di archivio."""
    out = []
    with zipfile.ZipFile(os.path.join(DB, nome_zip)) as z:
        for n in sorted(z.namelist()):
            if n.endswith('/') or not n.lower().endswith('.sql'):
                continue
            if any(e in '/' + n for e in ESCLUSI):
                continue
            out.append((n, _testo(z.read(n))))
    return out


def senza_commenti(s):
    s = re.sub(r'/\*.*?\*/', ' ', s, flags=re.S)
    righe = []
    for l in s.splitlines():
        # «--» fuori dalle stringhe
        dentro, j = False, 0
        while j < len(l):
            if l[j] == "'":
                dentro = not dentro
            elif not dentro and l[j:j + 2] == '--':
                l = l[:j]
                break
            j += 1
        righe.append(l)
    return '\n'.join(righe)


def istruzioni(s):
    """Divide sul «;» fuori dalle stringhe."""
    out, cur, dentro = [], [], False
    for ch in s:
        if ch == "'":
            dentro = not dentro
        if ch == ';' and not dentro:
            out.append(''.join(cur))
            cur = []
        else:
            cur.append(ch)
    if ''.join(cur).strip():
        out.append(''.join(cur))
    return [x.strip() for x in out if x.strip()]


def nome(x):
    x = x.replace('"', '').strip()
    return x.split('.')[-1].upper()


def blocco(s, i):
    liv = 0
    for j in range(i, len(s)):
        if s[j] == '(':
            liv += 1
        elif s[j] == ')':
            liv -= 1
            if liv == 0:
                return s[i + 1:j], True
    return s[i + 1:], False


def spezza(s):
    out, liv, cur = [], 0, ''
    for ch in s:
        if ch == '(':
            liv += 1
        elif ch == ')':
            liv -= 1
        if ch == ',' and liv <= 0:
            out.append(cur)
            cur = ''
        else:
            cur += ch
    out.append(cur)
    return [re.sub(r'\s+', ' ', x).strip() for x in out if x.strip()]


def tipo_di(resto):
    r = re.sub(r'\s+', ' ', resto).upper()
    r = re.sub(r'\s*\(\s*', '(', r)
    r = re.sub(r'\s*\)', ')', r)
    r = re.sub(r'\s*,\s*', ',', r)
    m = re.match(r'(TIMESTAMP(\(\d+\))?( WITH (LOCAL )?TIME ZONE)?|[A-Z0-9_]+(\([^)]*\))?)', r)
    t = m.group(1) if m else r.split(' ')[0]
    t = re.sub(r'\((\d+) ?(CHAR|BYTE)\)', r'(\1 \2)', t)
    t = t.replace('NUMBER(38,0)', 'NUMBER(38)')
    return t


def _nuova_tabella(origine):
    return {'col': {}, 'ordine': [], 'pk': [], 'pk_nome': '', 'fk': [], 'uk': [], 'ck': [],
            'ix': [], 'commento': '', 'origine': [origine], 'note': [], 'esistente': False}


def _colonna(t, item, anomalie, tnome):
    m = re.match(r'"?(\w+)"?\s+(' + TIPI + r')\b(.*)$', item, re.I | re.S)
    if not m:
        return False
    col = m.group(1).upper()
    resto = m.group(2) + m.group(3)
    c = {'tipo': tipo_di(resto), 'nn': bool(re.search(r'\bNOT\s+NULL\b', resto, re.I)),
         'default': '', 'identity': '', 'virtuale': False, 'commento': '', 'ck': ''}
    md = re.search(r'\bDEFAULT\s+(ON\s+NULL\s+)?(.+?)(?=\s+(NOT\s+NULL|NULL|ENABLE|CONSTRAINT|'
                   r'PRIMARY|CHECK)\b|$)', resto, re.I | re.S)
    if md:
        c['default'] = re.sub(r'\s+', ' ', md.group(2)).strip()
    if re.search(r'GENERATED\s+(ALWAYS|BY\s+DEFAULT)(\s+ON\s+NULL)?\s+AS\s+IDENTITY', resto, re.I):
        c['identity'] = re.search(r'GENERATED\s+(ALWAYS|BY\s+DEFAULT(\s+ON\s+NULL)?)', resto,
                                  re.I).group(1).upper()
        c['nn'] = True
    elif re.search(r'GENERATED\s+ALWAYS\s+AS\s*\(', resto, re.I):
        c['virtuale'] = True
    if re.search(r'PRIMARY\s+KEY', resto, re.I):
        t['pk'] = [col]
        mn = re.search(r'CONSTRAINT\s+(\w+)\s+PRIMARY', resto, re.I)
        t['pk_nome'] = mn.group(1).upper() if mn else '(nome di sistema)'
        c['nn'] = True
    mck = re.search(r'CONSTRAINT\s+(\w+)\s+CHECK\s*\((.*)\)', resto, re.I | re.S)
    if mck:
        t['ck'].append({'nome': mck.group(1).upper(), 'testo': re.sub(r'\s+', ' ', mck.group(2))})
    t['col'][col] = c
    t['ordine'].append(col)
    return True


def _vincolo(t, v, tnome, anomalie):
    u = re.sub(r'\s+', ' ', v.replace('"', '')).strip()
    U = u.upper()
    nomev = re.match(r'CONSTRAINT (\S+)', U)
    nomev = nomev.group(1) if nomev else ''
    m = re.search(r'PRIMARY KEY ?\(([^)]*)\)', U)
    if m:
        t['pk'] = [x.strip() for x in m.group(1).split(',')]
        t['pk_nome'] = nomev
        return
    m = re.search(r'FOREIGN KEY ?\(([^)]*)\) ?REFERENCES ([\w\.$#]+) ?(\(([^)]*)\))?', U)
    if m:
        t['fk'].append({'nome': nomev, 'col': [x.strip() for x in m.group(1).split(',')],
                        'rif': nome(m.group(2)),
                        'rcol': [x.strip() for x in (m.group(4) or '').split(',') if x.strip()]})
        return
    m = re.search(r'UNIQUE ?\(([^)]*)\)', U)
    if m:
        t['uk'].append({'nome': nomev, 'col': [x.strip() for x in m.group(1).split(',')]})
        return
    m = re.search(r'CHECK ?\((.*)\)', u, re.I)
    if m:
        testo = m.group(1).strip()
        nn = re.match(r'"?(\w+)"?\s+IS\s+NOT\s+NULL$', testo.replace('"', ''), re.I)
        if nn and nn.group(1).upper() in t['col']:
            t['col'][nn.group(1).upper()]['nn'] = True
            return
        t['ck'].append({'nome': nomev, 'testo': testo})


def _create_table(t, stm, tnome, anomalie):
    i = stm.find('(')
    corpo, chiuso = blocco(stm, i)
    if not chiuso:
        anomalie.append((tnome, 'Nella CREATE TABLE manca la parentesi che chiude l’elenco '
                                'delle colonne: lo script, così com’è, non si esegue.'))
    for item in spezza(corpo):
        testa = item.split()[0].upper().replace('"', '')
        if testa in ('CONSTRAINT', 'PRIMARY', 'FOREIGN', 'UNIQUE', 'CHECK'):
            _vincolo(t, item, tnome, anomalie)
        elif not _colonna(t, item, anomalie, tnome):
            if item.strip() and not item.strip().upper().startswith('LOB'):
                anomalie.append((tnome, 'Elemento non riconosciuto nella CREATE: ' + item[:80]))


def leggi_tabelle(m, testi):
    tab, anomalie = m['tabelle'], m['anomalie']
    for path, s in testi:
        rel = path.split('/')[-1]
        sc = senza_commenti(s)
        stms = istruzioni(sc)
        create = [x for x in stms if re.match(r'CREATE\s+TABLE', x, re.I)]
        # un file con una sola CREATE e nessun «;» dopo di essa
        if create and not re.search(r'\)\s*;', sc) and sc.strip()[-1:] != ';' \
                and len(stms) == 1:
            anomalie.append((nome(re.match(r'CREATE\s+TABLE\s+([\w\."$#]+)', create[0],
                                           re.I).group(1)),
                             'Lo script non termina con «;»: eseguito in sequenza con altri, '
                             'si fonde con l’istruzione successiva.'))
        for stm in stms:
            mt = re.match(r'CREATE\s+TABLE\s+([\w\."$#]+)', stm, re.I)
            if mt:
                n = nome(mt.group(1))
                t = tab.setdefault(n, _nuova_tabella(rel))
                _create_table(t, stm, n, anomalie)
                continue
            ma = re.match(r'ALTER\s+TABLE\s+([\w\."$#]+)\s+ADD\s+(.*)$', stm, re.I | re.S)
            if ma:
                n = nome(ma.group(1))
                schema = ma.group(1).replace('"', '').split('.')[0].upper() \
                    if '.' in ma.group(1) else ''
                t = tab.get(n)
                resto = ma.group(2).strip()
                if re.match(r'(CONSTRAINT|PRIMARY|FOREIGN|UNIQUE|CHECK)\b', resto, re.I):
                    if t is None:
                        anomalie.append((n, 'ALTER su tabella non creata dagli script'))
                        continue
                    _vincolo(t, resto, n, anomalie)
                else:
                    if t is None:
                        t = tab.setdefault(n, _nuova_tabella(rel))
                        t['esistente'] = True
                        t['schema'] = schema
                    for item in spezza(resto[1:-1] if resto.startswith('(') else resto):
                        _colonna(t, item, anomalie, n)
                continue
            mi = re.match(r'CREATE\s+(UNIQUE\s+)?INDEX\s+([\w\."$#]+)\s+ON\s+([\w\."$#]+)\s*'
                          r'\((.*)\)', stm, re.I | re.S)
            if mi:
                n = nome(mi.group(3))
                if n in tab:
                    tab[n]['ix'].append({'nome': nome(mi.group(2)), 'unico': bool(mi.group(1)),
                                         'col': re.sub(r'\s+', ' ', mi.group(4)).strip()})
                continue
            mc = re.match(r"COMMENT\s+ON\s+(TABLE|COLUMN)\s+([\w\.\"$#]+)\s+IS\s+'(.*)'\s*$",
                          stm, re.I | re.S)
            if mc:
                testo = re.sub(r'\s+', ' ', mc.group(3).replace("''", "'")).strip()
                if mc.group(1).upper() == 'TABLE':
                    n = nome(mc.group(2))
                    if n in tab:
                        tab[n]['commento'] = testo
                else:
                    parti = mc.group(2).replace('"', '').split('.')
                    n, c = parti[-2].upper(), parti[-1].upper()
                    if n in tab and c in tab[n]['col']:
                        tab[n]['col'][c]['commento'] = testo
                continue
            ms = re.match(r'CREATE\s+SEQUENCE\s+([\w\."$#]+)', stm, re.I)
            if ms:
                m['sequenze'].append((nome(ms.group(1)), rel))
                continue
            mins = re.match(r'INSERT\s+INTO\s+([\w\."$#]+)', stm, re.I)
            if mins:
                n = nome(mins.group(1))
                if n in tab:
                    tab[n]['note'].append('Lo script di creazione inserisce anche la riga '
                                          'iniziale: ' + re.sub(r'\s+', ' ', stm)[:200])
                continue
    return tab


def leggi_viste(m, testi, nuove):
    for path, s in testi:
        rel = path.split('/')[-1]
        sc = senza_commenti(s)
        log = re.findall(r'--\s*(\d{4}-\d{2}-\d{2}\s+[^\n]*)', s)
        for stm in istruzioni(sc):
            mv = re.match(r'CREATE\s+(OR\s+REPLACE\s+)?(FORCE\s+)?(EDITIONABLE\s+)?VIEW\s+'
                          r'([\w\."$#]+)\s*(\((.*?)\))?\s*AS\s+(.*)$', stm, re.I | re.S)
            if mv:
                n = nome(mv.group(4))
                cols = [x.replace('"', '').strip().upper() for x in (mv.group(6) or '').split(',')
                        if x.strip()]
                v = m['viste'].setdefault(n, {'col': cols, 'sql': mv.group(7), 'nuova': nuove,
                                              'file': [], 'log': [], 'commento': ''})
                v['file'].append(rel)
                v['log'] += [re.sub(r'\s+', ' ', x).strip() for x in log]
                if cols:
                    v['col'] = cols
                continue
            mc = re.match(r"COMMENT\s+ON\s+TABLE\s+([\w\.\"$#]+)\s+IS\s+'(.*)'\s*$", stm,
                          re.I | re.S)
            if mc and nome(mc.group(1)) in m['viste']:
                m['viste'][nome(mc.group(1))]['commento'] = re.sub(
                    r'\s+', ' ', mc.group(2).replace("''", "'"))


def conta_dml(testi):
    """{file: (tabella, righe, colonne)} contando INSERT e UNION ALL."""
    out = {}
    for path, s in testi:
        rel = path.split('/')[-1]
        mi = re.search(r'INSERT\s+INTO\s+([\w\."$#]+)\s*\(([^)]*)\)', s, re.I)
        if not mi:
            continue
        # una tupla comincia dopo VALUES oppure dopo «),» a fine riga (insert a più righe);
        # i SELECT uniti da UNION ALL contano uno per ramo. Lettura per righe, perché alcuni
        # file hanno apici non raddoppiati che confondono un lettore per istruzioni.
        righe = len(re.findall(r'\bVALUES\s*\(', s, re.I)) + \
            len(re.findall(r'\),[ \t]*\n[ \t]*\(', s))
        if not righe:
            righe = len(re.findall(r'^\s*INSERT\s+INTO', s, re.I | re.M)) + \
                len(re.findall(r'\bUNION\s+ALL\b', s, re.I))
        out[rel] = (nome(mi.group(1)), righe,
                    [x.strip().upper() for x in mi.group(2).split(',')])
    return out


def conta_update(testi):
    out = {}
    for path, s in testi:
        rel = path.split('/')[-1]
        mt = re.findall(r'UPDATE\s+([\w\."$#]+)\s+SET\s+(\w+)', s, re.I)
        if mt:
            out[rel] = (nome(mt[0][0]), len(mt), mt[0][1].upper(),
                        mt[0][0].split('.')[0].upper() if '.' in mt[0][0] else '')
    return out


def leggi():
    m = {'tabelle': {}, 'viste': {}, 'trigger': [], 'sequenze': [], 'anomalie': [],
         'dml': {}, 'update': {}}
    leggi_tabelle(m, file_zip('TABELLE - CREAZIONE.zip'))
    if os.path.isdir(ALTER):
        testi = [(f, open(os.path.join(ALTER, f), encoding='utf-8', errors='replace').read())
                 for f in sorted(os.listdir(ALTER)) if f.upper().endswith('.SQL')]
        leggi_tabelle(m, testi)
    leggi_viste(m, file_zip('VISTE - CREAZIONE.zip'), True)
    leggi_viste(m, file_zip('VISTE - AGGIORNAMENTI.zip'), False)
    for path, s in file_zip('TRIGGER.zip'):
        mt = re.search(r'CREATE\s+(OR\s+REPLACE\s+)?TRIGGER\s+([\w\."$#]+)\s+(.*?)\bON\s+'
                       r'([\w\."$#]+)', s, re.I | re.S)
        if mt:
            m['trigger'].append({'nome': nome(mt.group(2)), 'evento':
                                 re.sub(r'\s+', ' ', mt.group(3)).strip(),
                                 'tabella': nome(mt.group(4)), 'file': path.split('/')[-1],
                                 'corpo': re.sub(r'\s+', ' ', s[s.upper().find('BEGIN'):])})
    m['dml'] = conta_dml(file_zip('DML - INSERT.zip'))
    m['update'] = conta_update(file_zip('DML - UPDATE.zip'))
    return m


if __name__ == '__main__':
    m = leggi()
    for n, t in sorted(m['tabelle'].items()):
        print(n, len(t['col']), 'PK', t['pk'], t['pk_nome'], 'FK',
              [(f['col'], f['rif']) for f in t['fk']], 'UK', t['uk'], 'IX',
              [i['nome'] for i in t['ix']], 'CK', len(t['ck']), 'ESIST' if t['esistente'] else '')
    print('VISTE', {n: (len(v['col']), v['nuova'], v['log']) for n, v in m['viste'].items()})
    print('TRIGGER', m['trigger'])
    print('SEQ', m['sequenze'])
    for a in m['anomalie']:
        print('ANOM', a)
    for k, v in m['dml'].items():
        print('DML', k, v[0], v[1])
    print(m['update'])


_LETT = re.compile(r"\s*(NULL|\w+\(\s*'(?:[^']|'')*'\s*\)|TIMESTAMP\s*'[^']*'|DATE\s*'[^']*'|TO_DATE\([^)]*\)|"
                   r"'(?:[^']|'')*'|-?\d+(?:\.\d+)?|[\w\.]+(?:\([^)]*\))?)\s*(,|\))", re.I | re.S)


def righe_dml(nome_file):
    """Le righe di un DML di inserimento come dizionari colonna → valore (testo, None per NULL).
    Si leggono le sole tuple VALUES; le righe che non si lasciano leggere sono saltate."""
    for path, s in file_zip('DML - INSERT.zip'):
        if path.split('/')[-1] != nome_file:
            continue
        testate = [(mi.start(), [x.strip().upper() for x in mi.group(1).split(',')])
                   for mi in re.finditer(r'INSERT\s+INTO\s+[\w\."$#]+\s*\(([^)]*)\)\s*VALUES',
                                         s, re.I)]
        out = []
        for mv in re.finditer(r'(?:\bVALUES\s*|\),[ \t]*\n[ \t]*)\(', s, re.I):
            j = mv.end()
            cols = [c for p, c in testate if p < j][-1:] or [None]
            cols = cols[0]
            if cols is None:
                continue
            vals = []
            while True:
                ml = _LETT.match(s, j)
                if not ml:
                    vals = None
                    break
                v = ml.group(1)
                if v.upper() == 'NULL':
                    v = None
                elif v.startswith("'"):
                    v = v[1:-1].replace("''", "'")
                elif re.match(r"\w+\(\s*'", v):
                    v = v[v.index("'") + 1:v.rindex("'")].replace("''", "'")
                vals.append(v)
                j = ml.end()
                if ml.group(2) == ')':
                    break
            if vals and len(vals) == len(cols):
                out.append(dict(zip(cols, vals)))
        return out
    return []

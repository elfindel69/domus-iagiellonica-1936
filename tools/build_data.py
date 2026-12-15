import json, sys, re, os, unicodedata, docx
OLD, LEADERS, MAPJSON, OUT = sys.argv[1:5]
old = json.load(open(OLD))
OC = {c['id']: c for c in old['countries']}

def slug(s):
    s = s.replace('–', ' ').replace('’', '')
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

# ---------- register from Leaders 1936.docx (canon) ----------
REGIONS = ['Europe', 'Africa', 'Middle East', 'Asia & Pacific', 'Americas']
doc = docx.Document(LEADERS)
ID_OVERRIDE = {'Federal Kingdom of America': 'federal-kingdom-of-america'}
old_by_name = {c['name']: c for c in old['countries']}
old_by_name['Mengkukuo'] = OC['mengoukuo']
register = []
for region, t in zip(REGIONS, doc.tables):
    for r in t.rows[1:]:
        name, cap, hos, gov, status = [c.text.strip() for c in r.cells]
        cid = ID_OVERRIDE.get(name, slug(name))
        o = old_by_name.get(name, {})
        register.append(dict(id=cid, name=name, capital=cap, headOfState=hos, government=gov,
                             status=status, region=region, searchTerms=[s for s in o.get('searchTerms', []) if 'Victor' not in s]))
assert len(register) == 106, len(register)
OLD2NEW = {'united-states': 'federal-kingdom-of-america', 'mengoukuo': 'mengkukuo'}

# ---------- text fixes applied to every string ----------
FIX = [
    ('Mengoukuo', 'Mengkukuo'),
    ('Poland-Lithuania', 'Poland–Lithuania'),
    ('the supplied ', 'the '), ('The supplied ', 'The '), (' supplied ', ' '),
]
DROP_SENT = re.compile(r'remains? open|still need|to reconcile|still leaves|appointment process and the precise limits')
def fx(s):
    if not isinstance(s, str): return s
    for a, b in FIX: s = s.replace(a, b)
    if DROP_SENT.search(s):
        parts = re.split(r'(?<=[.!?])\s+', s)
        s = ' '.join(x for x in parts if not DROP_SENT.search(x))
    return s
def deep(o):
    if isinstance(o, str): return fx(o)
    if isinstance(o, list): return [deep(x) for x in o]
    if isinstance(o, dict): return {k: deep(v) for k, v in o.items()}
    return o

# paragraph replacements: (country, startswith) -> new text or None (drop)
REPL = {
 ('italy', 'Badoglio governs'): "Badoglio governs through a military council. Togliatti builds his government around unions and workers’ organisations. De Gasperi restores parliamentary government under the First Republic’s plain tricolour. Umberto II of Savoy, the monarchist pretender living in exile in France, returns if a constituent assembly offers him the crown, establishing the first Savoy monarchy in unified Italy.",
 ('italy', 'By 1920, Italy holds'): "By 1920, Italy holds Trentino, Alto Adige, the Adriatic littoral and Istria, along with Libya, the Dodecanese, Eritrea and Italian Somaliland. Malta has passed to Britain, and Dalmatia is Croatian.",
 ('italy', 'These force totals'): None,
 ('italy', 'Monarchist path in the'): None,
 ('italy', 'The opening history still'): None,
 ('poland-lithuania', 'The Great Northern War of 1700'): "The Great Northern War of 1700–1721 ends with the loss of Ducal Prussia (Königsberg) to Brandenburg and of Baltic territories to Russia. In exchange for peace in the Baltic, the Commonwealth also cedes Kyiv and the left bank of the Dnieper to Russia. During the War of the Austrian Succession, disagreement with Vienna prompts the Commonwealth to leave the Austrian coalition. In the Seven Years War, Prussia capitulates: Poland regains Ducal Prussia, while Silesia returns to Austria.",
 ('poland-lithuania', 'Between 1800 and 1810'): "Between 1800 and 1810, the Second Northern War against Brandenburg brings Pomerania and eastern Brandenburg into the kingdom and fixes its frontier on the Oder in the Lubusz sector. John III succeeds in 1821. In the Silesian War of 1822–1825, the Commonwealth, allied with Russia, defeats Austria and acquires Silesia, extending its frontier along the Neisse; Austria keeps Austrian Silesia (Opava and Teschen). These acquisitions establish much of the western territorial framework inherited by the twentieth-century state.",
 ('poland-lithuania', 'In 1914, Poland–Lithuania fights'): "In 1914, Poland–Lithuania enters the Great War with the Entente Monarchies — France, Britain and Russia, joined by Italy in 1915 and the Federal Kingdom of America in 1917 — against Germany, Austria-Hungary, the Ottoman Empire and Bulgaria. Commonwealth offensives are launched from Galicia and Silesia. Russia leaves the war in January 1918. Austria-Hungary surrenders on 17 February and Constantinople falls on 1 March. The Kaiser abdicates on 12 March, and on 15 March Germany accepts the Stettin armistice in the east, led by Poland–Lithuania and the FKA, and the Rethondes armistice in the west.",
 ('poland-lithuania', 'Victory strengthens the kingdom'): "Victory strengthens the kingdom’s international standing under Jan V. Ukraine breaks away from Russia in 1920; at Riga in 1921, the Commonwealth recognises its independence, while Galicia and Volhynia remain in the Commonwealth. The Great Depression, beginning in 1929, brings renewed pressure on the European order as nationalist and socialist movements gain support. The Commonwealth enters 1936 with its dynasty and parliamentary institutions intact, but within a continent unsettled by economic crisis and German political radicalisation.",
 ('poland-lithuania', 'The Commonwealth’s East Africa Company began'): "The Berlin Conference of 1884–1885 recognised Polish East Africa, from the Mombasa coast to the eastern shore of Lake Victoria. Zanzibar retained sovereignty over the coastal strip while granting customs and administrative rights. Britain retained Uganda and commercial transit through Mombasa.",
 ('poland-lithuania', 'Warsaw took over company administration'): "The railway reached Kisumu in 1901, and Nairobi became the seat of government in 1907. A separate agreement with Zanzibar transferred sovereignty over the leased coast in 1920 and preserved local Muslim courts’ jurisdiction over personal and family matters.",
 ('poland-lithuania', 'Queen Ranavalona III’s government granted'): "The Commonwealth fought a series of wars against the Merina kingdom between 1883 and 1896. They ended with the annexation of Madagascar as a Crown Colony in 1896, and Queen Ranavalona III was deposed in 1897.",
 ('poland-lithuania', 'Prime Minister Rainilaiarivony refused'): "The Menalamba resistance continued after annexation. Warsaw recognised French control of the Comoros and Mayotte, and merchants based in Réunion kept access to Malagasy ports.",
 ('poland-lithuania', 'The current branch ends with a parliamentary monarchy'): "The current branch ends with a parliamentary monarchy: Jan V remains sovereign while elected ministries govern through the Sejm. A democratic government therefore need not abolish the dynasty.",
 ('poland-lithuania', 'Wasilewska’s movement challenges'): "Wasilewska’s movement challenges the dynastic settlement through workers councils, socialist mobilisation and a general strike. Its manifesto calls for social ownership and political equality. The proclamation of a Socialist Commonwealth replaces the Crown’s authority with revolutionary government.",
 ('poland-lithuania', 'These mutually exclusive conclusions'): "These mutually exclusive conclusions each remove Two Commonwealth Economies. None is restricted to a particular ideology, including Planned Federal Development.",
 ('poland-lithuania', 'Two Grom-class destroyers'): "Two Grom-class destroyers, Grom and Błyskawica, and two Orzeł-class submarines, Orzeł and Sęp, are ordered in the starting production programme. These ships are under construction and are not included in the sixteen commissioned warships.",
 ('france', 'The Assembly deposed Louis-Philippe'): "The Assembly deposed Louis-Philippe in February 1848. Louis-Napoléon Bonaparte became president and seized imperial power in 1852. The Franco-German War brought down the Empire in 1870. Philippe VII took the restored Orléans throne in 1871, with Adolphe Thiers as prime minister. Philippe VIII succeeded him in 1894, and Jean III followed in 1926.",
 ('france', 'France fought in the Great War'): "France fought in the Great War among the Entente Monarchies with Britain, Poland–Lithuania, Russia, Italy and later the Federal Kingdom of America, against Germany, Austria-Hungary, the Ottoman Empire and Bulgaria. The Rethondes armistice of 15 March 1918 ended the fighting in the west, and the 1919 Treaty of Versailles returned Alsace-Lorraine to France. The Depression sharpened political competition after 1929. By 1936 Lebrun governs alongside a Crown that has presided over more than six decades of parliamentary life since the restoration.",
 ('france', 'The totals come from'): "The totals count units present at the start in the No Step Back, By Blood Alone and Man the Guns setups. The carrier Béarn is with the western fleet at Brest. Dunkerque and Richelieu appear in the construction queue.",
 ('germany', 'The January 1919 Treaty'): "The January 1919 Treaty of Versailles returned Alsace-Lorraine to France, ceded Eupen-Malmedy to Belgium, removed Germany’s colonies and imposed reparations and disarmament. The Great Depression undermined the parliamentary coalition in 1929–1932, and emergency government expanded under Brüning, Papen and Schleicher. Wilhelm III appointed Alfred Hugenberg of the DNVP in 1933. Röhm re-created the German Workers’ Party (DAP) in 1934, and its SA became a rival to the regular army. In 1935, Hugenberg’s government excluded Jews from public service and the armed forces and imposed university quotas.",
 ('germany', 'Lore and artwork draw'): None,
 ('germany', 'The history recruits'): None,
 ('germany', 'The game script creates'): None,
 ('ukraine', 'The 1922 Treaty of Kyiv'): "Ukraine seceded from Russia in 1920. At Riga in 1921, Poland–Lithuania recognised its independence, while Galicia and Volhynia remained in the Commonwealth. Kyiv maintains embassies in Warsaw, Moscow, Paris and Berlin and sends observers to the League of Kings. Both neighbouring powers continue to exert pressure on Ukrainian affairs.",
 ('ukraine', 'The Ukrainian People’s Republic was proclaimed'): "The Ukrainian People’s Republic was proclaimed in 1917. Ukraine seceded from Russia in 1920, and Poland–Lithuania recognised its independence at Riga in 1921. Petliura established the first stable post-independence government that year. Livytskyi laid the foundations of the authoritarian state before Prokopovych succeeded him in January 1936.",
 ('ukraine', 'The lore starts with Prokopovych'): None,
 ('ukraine', 'Ukraine(1).docx'): None,
 ('russia', 'Game implementation.'): None,
 ('russia', 'Sources used'): None,
 ('russia', 'The land, air and naval figures come'): "The land, air and naval figures follow the No Step Back, By Blood Alone and Man the Guns orders of battle respectively. They count formations, deployed aircraft and ships present at the start. Production queues are additional.",
 ('russia', 'Michael II and Wrangel hold office'): "Michael II and Wrangel hold office on 1 January 1936. The paths below describe possible campaign developments.",
 ('federal-kingdom-of-america', 'Congress proclaimed the kingdom'): "The War of Independence ended with the Treaty of Paris, which recognised American independence in 1783. The constitutional monarchy emerged as a compromise among states that wanted a common head of state and limits on the power of the new federal executive. George Washington was crowned George I on 30 April 1789, founding the Federal Kingdom of America.",
 ('federal-kingdom-of-america', 'The 1815 map shows Maine'): None,
 ('federal-kingdom-of-america', 'Sources used'): None,
 ('federal-kingdom-of-america', 'John I is recruited'): None,
 ('federal-kingdom-of-america', 'Game sources.'): None,
 ('federal-kingdom-of-america', 'Long’s Share Our Wealth challenges'): "Long’s Share Our Wealth challenges Roosevelt’s New Deal. Lindbergh heads the Silver Legion path.",
}
DROP_SECTION_TITLES = {'Editorial notes and sources'}
DROP_AFTER_HEADING = {('germany', 'Game settings and lore alignment'), ('germany', 'Sources'), ('federal-kingdom-of-america', 'Character and territory notes')}
used = set()
def fix_blocks(cid, blocks):
    out = []
    skipping = False
    for b in blocks:
        if b['type'] == 'heading':
            skipping = (cid, b['text']) in DROP_AFTER_HEADING
        if skipping: continue
        t = b.get('text')
        if isinstance(t, str):
            hit = [k for k in REPL if k[0] == cid and t.startswith(k[1])]
            if hit:
                used.add(hit[0]); new = REPL[hit[0]]
                if new is None: continue
                b = dict(b, text=new)
        out.append(b)
    return out

# ---------- normalisers ----------
def P(t): return {'t': 'p', 'text': t}
def H(t): return {'t': 'h', 'text': t}
def T(rows): return {'t': 'table', 'rows': rows}
def prof(portrait, flag, flagAlt, eyebrow, name, lines=()):
    return {'t': 'profile', 'portrait': portrait, 'flag': flag, 'flagAlt': flagAlt, 'eyebrow': eyebrow, 'name': name, 'lines': [l for l in lines if l]}

def generic_blocks(cid, blocks, asset, handlers):
    res = []
    for i, b in enumerate(blocks):
        ty = b['type']
        if ty in handlers:
            r = handlers[ty](b, i, blocks)
            if r: res.extend(r)
        elif ty == 'paragraph': res.append(P(b['text']))
        elif ty == 'heading': res.append(H(b['text']))
        elif ty == 'table': res.append(T(b['rows']))
        elif ty == 'caption': res.append({'t': 'caption', 'text': b['text']})
        elif ty == 'affiliation': pass
        else: raise SystemExit(f'unhandled {cid} {ty}')
    return res

def sections_of(cid, dt, handlers, asset):
    out = []
    for s in dt['sections']:
        if s['title'] in DROP_SECTION_TITLES: continue
        bl = generic_blocks(cid, fix_blocks(cid, s['blocks']), asset, handlers)
        out.append({'id': s['id'], 'title': s['title'], 'blocks': bl})
    return out

dossiers = {}
A = lambda folder: (lambda n: f'assets/{folder}/{n}')

# Poland–Lithuania
a = A('commonwealth'); dt = OC['poland-lithuania']['detailed']
plProfiles = {
 'Consolidate the Crown under Jan V':['john-v.png','royal.png','Jan V Jagiellończyk','Royal authority'],
 'A constitutional government under Mościcki':['moscicki.png','non-aligned.png','Ignacy Mościcki','Constitutional balance'],
 'An authoritarian OZN government under Składkowski':['skladkowski.png','non-aligned.png','Felicjan Sławoj Składkowski','OZN executive'],
 'Appoint a democratic government under Witos':['witos.png','democratic.png','Wincenty Witos','Parliamentary reform'],
 'Communist takeover under Wasilewska':['wasilewska.png','socialist.png','Wanda Wasilewska','Socialist revolution'],
 'Nationalist takeover under Piasecki':['piasecki.png','nationalist.png','Bolesław Piasecki','Nationalist takeover']}
def pl_heading(b, i, bl):
    r = [H(b['text'])]
    p = plProfiles.get(b['text'])
    if p: r.append(prof(a(p[0]), a(p[1]), p[3] + ' flag variant', p[3] + ' · campaign path', p[2]))
    return r
def pl_caption(b, i, bl):
    t = b['text']
    if t.startswith('These are scripted') or t.startswith('Składkowski’s appointment'): return [{'t': 'caption', 'text': t}]
    return []
secs = sections_of('poland-lithuania', dt, {'heading': pl_heading, 'caption': pl_caption}, a)
for s in secs:
    if s['title'] == 'Royal authority and constitutional balance':
        s['blocks'].insert(0, {'t': 'note', 'text': 'Campaign possibilities · These routes describe alternative developments after 1 January 1936.'})
    if s['title'] == 'Political life on 1 January 1936':
        s['blocks'].append({'t': 'figure', 'src': a('political-tree.png'), 'alt': 'Political focus tree', 'caption': 'Political focus tree — six alternative routes'})
    if s['title'] == 'Economic development and the common market':
        s['blocks'].append({'t': 'figure', 'src': a('economic-tree.png'), 'alt': 'Economic focus tree', 'caption': 'Economic focus tree — development and market integration'})
dossiers['poland-lithuania'] = dict(eyebrow='The Commonwealth · 1 January 1936', title='Kingdom of Poland–Lithuania',
    native=[{'text': dt['subtitle'], 'lang': 'pl'}], motto='Pro Fide, Lege et Rege',
    flag={'src': a('royal.png'), 'alt': 'Royal state flag of Poland–Lithuania: crimson, white and crimson with crowned arms', 'caption': 'Royal state flag'},
    opening=[{'src': a('john-v.png'), 'name': 'Jan V Jagiellończyk', 'role': 'King since 1910'}, {'src': a('skladkowski.png'), 'name': 'F. Sławoj Składkowski', 'role': 'Prime minister since October 1935'}],
    facts=dt['facts'], anthem={'fact': 'Anthem', 'src': a('mazurek-dabrowskiego.ogg'), 'credit': 'Performed by the U.S. Navy Band'},
    factTitle='The Commonwealth', sections=secs)

# Russia
a = A('russia'); dt = OC['russia']['detailed']
ruP = {'Russian Empire under Michael II': ['Michael II Romanov','michael-ii','imperial','Monarchist · House of Romanov'],
 'Russian Federation under Alexander Kerensky': ['Alexander Kerensky','kerensky','democratic',None],
 'Russia under Anton Denikin': ['Anton Denikin','denikin','non-aligned',None],
 'Russian National State under Konstantin Rodzaevsky': ['Konstantin Rodzaevsky','rodzaevsky','nationalist',None],
 'RSFSR under Nikolai Bukharin': ['Nikolai Bukharin','bukharin','communist',None]}
def headed(profiles, asset):
    def h(b, i, bl):
        r = [H(b['text'])]; p = profiles.get(b['text'])
        if p:
            nxt = bl[i+1] if i+1 < len(bl) else None
            eb = nxt['text'] if nxt and nxt['type'] == 'affiliation' else (p[3] or '')
            r.append(prof(asset(p[1]+'.webp'), asset(p[2]+'.webp'), p[4] if len(p) > 4 else f'Flag for the {p[2]} path', eb, p[0]))
        return r
    return h
secs = sections_of('russia', dt, {'heading': headed(ruP, a)}, a)
dossiers['russia'] = dict(eyebrow='Europe & Asia · 1 January 1936', title=dt['title'], native=[{'text': dt['subtitle'], 'lang': 'ru'}],
    flag={'src': a('imperial.webp'), 'alt': 'Russian tricolour with a gold canton bearing the black imperial eagle', 'caption': 'Imperial flag of the Russian Empire'},
    opening=[{'src': a('michael-ii.webp'), 'name': 'Michael II Romanov', 'role': 'Tsar, crowned in 1926'}, {'src': a('wrangel.webp'), 'name': 'Pyotr Wrangel', 'role': 'Prime minister on 1 January 1936'}],
    facts=dt['facts'], anthem={'fact': 'Anthem', 'src': a('god-save-the-tsar.ogg')}, sections=secs)

# France
a = A('france'); dt = OC['france']['detailed']
frP = {'French Republic under Albert Lebrun': ['Albert Lebrun','lebrun','republican',None,'Plain French tricolour'],
 'French Commune under Maurice Thorez': ['Maurice Thorez','thorez','commune',None,'Tricolour with a gold-edged red star'],
 'Nation Française under Jacques Doriot': ['Jacques Doriot','doriot','fascist',None,'Tricolour with a francisque and seven gold stars'],
 'France under François de La Rocque': ['François de La Rocque','la-rocque','non-aligned',None,'Tricolour with a Gallic rooster and gold oak wreath']}
secs = sections_of('france', dt, {'heading': headed(frP, a)}, a)
for s in secs:
    for b in s['blocks']:
        if b['t'] == 'profile': b['eyebrow'] = b['eyebrow'].replace(' (proposed)', '')
dossiers['france'] = dict(eyebrow='Europe · 1 January 1936', title=dt['title'], native=[{'text': dt['subtitle'], 'lang': 'fr'}],
    flag={'src': a('royal.webp'), 'alt': 'French tricolour bearing the crowned royal arms', 'caption': 'National flag of the Kingdom of France'},
    opening=[{'src': a('jean-iii.webp'), 'name': 'Jean III d’Orléans', 'role': 'King since 1926'}, {'src': a('lebrun.webp'), 'name': 'Albert Lebrun', 'role': 'Prime minister since 1932'}],
    facts=dt['facts'], anthem={'fact': 'National anthem', 'src': a('la-parisienne.ogg'), 'credit': 'Lefébure-Wély arrangement, published in 1851'}, sections=secs)

# Germany
a = A('germany'); dt = OC['germany']['detailed']
geArt = {'Democratic': ['adenauer','republican','Black, red and gold republican tricolour'],
 'Communist': ['thaelmann','communist','Black, red and gold tricolour with a hammer, compass and wreath'],
 'Non-aligned': ['hugenberg','imperial-tricolour','Black, white and red imperial tricolour'],
 'Fascist': ['roehm','fascist','Diagonal black, white and red bands with a cogwheel and cross'],
 'Monarchist': ['wilhelm-iii','monarchist','Black, white and red tricolour with the crowned imperial eagle']}
def ge_roster(b, i, bl):
    r = []
    for slot, leader, state, party, full, short in b['rows']:
        p, f, alt = geArt[slot]; disp = state if short == state else f'{state} ({short})'
        r.append(prof(a(p+'.webp'), a(f+'.webp'), alt, f'{slot} · {party}', leader, [full, disp]))
    return r
def ge_settle(b, i, bl):
    return [P(b['text']), {'t': 'figure', 'src': a('constitutional-settlement.webp'), 'alt': 'Red flag with a gold-edged black cross', 'caption': 'Flag of Adenauer’s constitutional monarchy settlement'}]
secs = sections_of('germany', dt, {'roster': ge_roster, 'settlement': ge_settle}, a)
dossiers['germany'] = dict(eyebrow='Europe · 1 January 1936', title=dt['title'], native=[{'text': dt['subtitle'], 'lang': 'de'}],
    flag={'src': a('imperial-tricolour.webp'), 'alt': 'Black, white and red imperial tricolour', 'caption': 'Imperial tricolour on 1 January 1936'},
    opening=[{'src': a('wilhelm-iii.webp'), 'name': 'Wilhelm III', 'role': 'Kaiser since 1918'}, {'src': a('hugenberg.webp'), 'name': 'Alfred Hugenberg', 'role': 'Reich chancellor since 1933'}],
    facts=dt['facts'], anthem={'fact': 'State anthem', 'src': a('deutschlandlied.ogg'), 'credit': 'Performed by the U.S. Navy Band'}, sections=secs)

# Ukraine
a = A('ukraine'); dt = OC['ukraine']['detailed']
ukArt = {'Democratic': ['levytsky','republic','Blue and gold bicolour'],
 'Communist': ['khrushchev','socialist','Red flag with yellow initials and a hammer and sickle'],
 'Fascist': ['bandera','nationalist','Gold sword-trident on a blue field'],
 'Non-aligned': ['prokopovych','state','Light blue and gold flag with Cossack arms'],
 'Monarchist': ['skoropadskyi','hetmanate','Blue and gold flag with crowned arms']}
def uk_roster(b, i, bl):
    r = []
    for slot, leader, state, party, full in b['rows']:
        p, f, alt = ukArt[slot]; aff = 'Starting government · Non-aligned' if slot == 'Non-aligned' else slot
        r.append(prof(a(p+'.webp'), a(f+'.webp'), alt, f'{aff} · {party}', leader, [full, state]))
    return r
secs = sections_of('ukraine', dt, {'roster': uk_roster}, a)
dossiers['ukraine'] = dict(eyebrow='Europe · 1 January 1936', title=dt['title'],
    flag={'src': a('state.webp'), 'alt': 'Light blue and gold flag bearing the Cossack musketeer and trident', 'caption': 'Flag of the Ukrainian State on 1 January 1936'},
    opening=[{'src': a('prokopovych.webp'), 'name': 'Viacheslav Prokopovych', 'role': 'Head of state from January 1936'}],
    facts=dt['facts'], anthem={'fact': 'Anthem', 'src': a('anthem.mp3'), 'credit': 'Performed by the U.S. Navy Band'}, sections=secs)

# FKA
a = A('america'); dt = OC['united-states']['detailed']
amArt = {'Monarchist': ['john-i','royal','Crowned eagle with a ring of stars'], 'Democratic': ['roosevelt','democratic','Stars and Stripes'],
 'Communist': ['browder','communist','Gold hammer and stars on a red field with stripes'], 'Fascist': ['lindbergh','fascist','White fasces and stars on a navy field with stripes'],
 'Non-aligned': ['long','non-aligned','White eagle on a blue canton with stripes']}
def am_roster(b, i, bl):
    r = []
    for slot, leader, state, party in b['rows']:
        p, f, alt = amArt[slot]
        r.append(prof(a(p+'.webp'), a(f+'.webp'), alt, f"{'Starting government' if slot == 'Monarchist' else slot} · {party}", leader, [state]))
    return r
def am_maps(b, i, bl):
    return [{'t': 'figure', 'src': a('map-' + c[:4] + '.webp'), 'alt': f'Political world map in {c[:4]}', 'caption': c} for c in b['captions']]
secs = sections_of('federal-kingdom-of-america', dt, {'roster': am_roster, 'maps': am_maps}, a)
dossiers['federal-kingdom-of-america'] = dict(eyebrow='Americas · 1 January 1936', title=dt['title'],
    flag={'src': a('royal.webp'), 'alt': 'Red and white stripes with a crowned eagle in a ring of stars on a navy canton', 'caption': 'National flag of the Federal Kingdom of America'},
    opening=[{'src': a('john-i.webp'), 'name': 'John I Washington', 'role': 'King since 1920'}, {'src': a('roosevelt.webp'), 'name': 'Franklin D. Roosevelt', 'role': 'Prime minister since 1933'}],
    facts=dt['facts'], anthem={'fact': 'National anthem', 'src': a('hail-columbia.ogg'), 'credit': 'Performed by the United States Navy Band Ceremonial Band'}, sections=secs)

# Italy
a = A('italy'); dt = OC['italy']['detailed']
roster = []
for r in dt['roster']:
    if r['asset'] == 'monarchist':
        r = dict(r, leader='Umberto II (in exile)')
        portrait = a('umberto-ii.webp')
    else:
        portrait = a(r['asset'] + '-portrait.webp')
    roster.append(prof(portrait, a(r['asset'] + '.webp'), r['alt'], r['path'], r['leader'], [r['country'], r['party']]))
def it_roster(b, i, bl): return roster
def it_map(b, i, bl): return []
secs = sections_of('italy', dt, {'roster': it_roster, 'map': it_map}, a)
for s in secs:
    for b in s['blocks']:
        if b['t'] == 'table':
            b['rows'] = [[c.replace('1900–1923 · First Italian Republic', '1900–1922 · First Italian Republic').replace('1923–1936 · Mussolini’s regime', '1922–1936 · Mussolini’s regime').replace('Mussolini takes power and dismantles', 'The March on Rome brings Mussolini to power in 1922. He dismantles') for c in row] for row in b['rows']]
            b['rows'] = [[c.replace('12 June 1923', 'October 1922') for c in row] for row in b['rows']]
dossiers['italy'] = dict(eyebrow='Europe · 1 January 1936', title=dt['title'], motto='Ordine, Disciplina, Impero',
    flag={'src': a('fascism.webp'), 'alt': roster[0]['flagAlt'], 'caption': 'State flag of the Italian Empire'},
    opening=[{'src': a('fascism-portrait.webp'), 'name': 'Benito Mussolini', 'role': 'In power since 1922'}],
    facts=dt['facts'], sections=secs)

# UBD
a = A('ubd'); dt = OC['united-baltic-duchy']['detailed']
def ub_roster(b, i, bl):
    return [prof(a(r['portrait']+'.webp'), a(r['flag']+'.webp'), r['flagAlt'], r['ideology'], r['leader'], [r['faction'], r['country']]) for r in b['rows']]
secs = sections_of('united-baltic-duchy', dt, {'roster': ub_roster}, a)
dossiers['united-baltic-duchy'] = dict(eyebrow='Europe · 1 January 1936', title='United Baltic Duchy',
    native=[{'text': dt['native'][0], 'lang': 'de'}, {'text': dt['native'][1], 'lang': 'lv'}, {'text': dt['native'][2], 'lang': 'et'}],
    flag={'src': a('neutrality.webp'), 'alt': 'Black Nordic cross on white', 'caption': 'State flag of the United Baltic Duchy'},
    opening=[{'src': a('karl.webp'), 'name': 'Karl I Gero von Urach', 'role': 'Grand Duke since 1928'}, {'src': a('ulmanis.webp'), 'name': 'Kārlis Ulmanis', 'role': 'Prime minister since 1935'}],
    facts=dt['facts'], sections=secs)

# UK
a = A('britain'); dt = OC['united-kingdom']['detailed']
roster = [prof(a(r['portrait']+'.webp'), a(r['flag']+'.webp') if r['flag'] else None, r['flagAlt'], r['path'], r['leader'], [r['country'], r['faction'], r['role']]) for r in dt['roster']]
dossiers['united-kingdom'] = dict(eyebrow='Europe · 1 January 1936', title='United Kingdom', native=[{'text': dt['formalName'], 'lang': 'en'}],
    flag={'src': a('democratic.webp'), 'alt': 'Union Flag', 'caption': 'Flag of the United Kingdom on 1 January 1936'},
    opening=[{'src': a('george-v.webp'), 'name': 'George V', 'role': 'King on 1 January 1936'}, {'src': a('baldwin.webp'), 'name': 'Stanley Baldwin', 'role': 'Prime minister on 1 January 1936'}],
    facts=dt['facts'], anthem={'fact': 'National anthem', 'src': a('anthem.mp3'), 'credit': 'Performed by the Band of the Grenadier Guards · 1930s instrumental recording'},
    sections=[{'id': 'eng-politics', 'title': 'Political paths', 'blocks': [P('Edward VIII succeeds George V later in 1936. The ensuing constitutional crisis determines who governs and whether the Crown survives. The paths below describe the planned outcomes of that crisis. Chamberlain becomes prime minister at the 1939 bookmark.')] + roster},
              {'id': 'eng-forces', 'title': 'Armed forces and game setup', 'blocks': [T([['Indicator', '1 January 1936'], ['Stability', '60%'], ['War support', '10%'], ['Research slots', '4'], ['Convoys', '1,000']]), T(dt['forces']), P('Britain and the Federal Kingdom of America are both Allied powers at the opening bookmark, but London takes a cautious line towards Washington.')]}])

# China
a = A('china'); dt = OC['china']['detailed']
roster = [prof(a(r['portrait']+'.webp'), a(r['flag']+'.webp'), r['alt'], r['path'], r['leader'], [r['country'], r['party'], r['role']]) for r in dt['roster']]
dossiers['china'] = dict(eyebrow='Asia & Pacific · 1 January 1936', title=dt['title'], native=[{'text': 'Nominal unity, contested authority', 'lang': 'en'}],
    flag={'src': a('neutrality.webp'), 'alt': 'Red flag with a white sun in a blue canton', 'caption': 'Flag of China at the 1936 opening'},
    opening=[{'src': a('chiang.webp'), 'name': 'Chiang Kai-shek', 'role': 'Head of government · Kuomintang'}, {'src': a('lin.webp'), 'name': 'Lin Sen', 'role': 'Head of state · Kuomintang'}],
    facts=dt['facts'],
    sections=[{'id': 'chi-territory', 'title': 'Territorial situation', 'blocks': [P('Tibet has been independent since 1912. Following the 1931 invasion, Manchukuo is a Japanese puppet under Puyi. Mengkukuo, which includes Suiyuan, is a Mongol-led Japanese puppet. The DOI map also places East Hebei under Japan.')]},
              {'id': 'chi-politics', 'title': 'Political paths', 'blocks': [P('The struggle over national integration can preserve Kuomintang rule, produce a constitutional settlement, bring a communist or authoritarian takeover, or restore imperial government.')] + roster},
              {'id': 'chi-authority', 'title': 'Authority and integration', 'blocks': [P('Provincial leaders acknowledge the republic while retaining influence over military appointments, taxation and recruitment. Communist clandestine committees and rural strongholds remain inside Chinese territory. A political crisis could turn those networks into an open rebellion.'), T(dt['programmes'])]},
              {'id': 'chi-development', 'title': 'Campaign development', 'blocks': [P('An early China Democratic League coalition led by Hu Hanmin brings together constitutionalist Nationalists, civilian reformers and provincial representatives.'), P('Wang’s Blue Shirt route requires a factional rupture: radical officers leave Chiang after a failed centralisation campaign and accept Wang as their civilian leader.'), {'t': 'caption', 'text': 'Portraits are artistic reconstructions for 1936.'}]}])

# Short articles: Kenya, Madagascar, Liberia
short = {
 'kenya': [{'id': 'origins', 'title': 'Origins and administration', 'blocks': [
    P(REPL[('poland-lithuania', 'The Commonwealth’s East Africa Company began')]),
    P(REPL[('poland-lithuania', 'Warsaw took over company administration')]),
    P('On 1 January 1936, Aleksander Czartoryski-Młynarski heads the Crown Colony from Nairobi under King Jan V. African associations press for land restitution and elected representation. Garissa and Jubaland are northeastern frontier districts, with Kismayo serving as Jubaland’s port. Warsaw declined to cede Jubaland to Italy in 1925.')]}],
 'madagascar': [{'id': 'origins', 'title': 'Origins and administration', 'blocks': [
    P(REPL[('poland-lithuania', 'Queen Ranavalona III’s government granted')]),
    P(REPL[('poland-lithuania', 'Prime Minister Rainilaiarivony refused')]),
    P('On 1 January 1936, Maria Helena Ogińska-Radziwiłł heads the Crown Colony from Antananarivo under King Jan V. Malagasy municipal delegates link talks on expanding the Antsiranana naval station to a share of customs revenue and an end to compulsory labour on public works.')]}],
 'liberia': [{'id': 'monrovia', 'title': 'Treaty of Monrovia', 'blocks': [P(x) for x in OC['liberia']['sections'][0]['paragraphs']] + [P('Liberia retains its presidency, legislature, courts and flag. Edwin Barclay governs from Monrovia in January 1936.')]}],
}

intros = {}
for oid, c in OC.items():
    nid = OLD2NEW.get(oid, oid)
    if c.get('detailed') or c.get('sections'):
        intros[nid] = c.get('intro')
intros['madagascar'] = 'Madagascar is a Polish–Lithuanian Crown Colony, annexed in 1896 after the wars against the Merina kingdom.'
intros['kenya'] = 'Kenya is a Polish–Lithuanian Crown Colony in East Africa, governed from Nairobi in the name of King Jan V.'
intros['liberia'] = 'Liberia is a republic under Polish–Lithuanian protection since the 1935 Treaty of Monrovia.'
for cid, d in dossiers.items():
    d['intro'] = intros.get(cid)
for cid, secs in short.items():
    dossiers[cid] = dict(short=True, intro=intros.get(cid), sections=secs)
dossiers = deep(dossiers)
dossiers = json.loads(re.sub(r'(assets/commonwealth/[a-z-]+)\.png', r'\1.webp', json.dumps(dossiers, ensure_ascii=False)))
# fix intros with stale content
it = dossiers['italy']
ids = {c['id'] for c in register}
for cid in dossiers: assert cid in ids, cid
for c in register: c['dossier'] = c['id'] in dossiers

missing = [k for k in REPL if k not in used and k[1] not in ('The Commonwealth’s East Africa Company began','Warsaw took over company administration','Queen Ranavalona III’s government granted','Prime Minister Rainilaiarivony refused')]
print('unused REPL:', missing)

# ---------- map groups (canon) ----------
groups = json.load(open(MAPJSON))['groups']
LABEL = {'Poland-Lithuania': 'Poland–Lithuania'}
names = {c['name']: c['id'] for c in register}
mg = []
for color, g in groups.items():
    lab = LABEL.get(g['label'], g['label'])
    mg.append({'color': color, 'label': lab, 'id': names.get(lab), 'regions': [p.replace('_', ' ') for p in g['paths']]})
print('map labels without register entry:', [m['label'] for m in mg if not m['id']])
print('register without map:', [c['name'] for c in register if c['id'] not in {m['id'] for m in mg}][:60])

json.dump(register, open(os.path.join(OUT, 'register.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(mg, open(os.path.join(OUT, 'map-1936.json'), 'w'), ensure_ascii=False)
for cid, d in dossiers.items():
    json.dump(d, open(os.path.join(OUT, 'dossiers', cid + '.json'), 'w'), ensure_ascii=False, indent=1)
# leftover checks
blob = json.dumps(dossiers, ensure_ascii=False)
for w in ['Hitler', 'Victor Emmanuel', 'Mengoukuo', 'supplied', 'libfile', 'chatgpt', 'Hanover', '1778', 'Treaty of Kyiv', 'Oder–Neisse frontier']:
    if w in blob: print('LEFTOVER', w, [m.start() for m in re.finditer(w, blob)][:3])

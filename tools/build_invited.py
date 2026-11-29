# Build the Nan Forum base (researched forest/organic network + invited list 2569) for NanNetwork-v3
#
# Usage (from the repo root):   python3 tools/build_invited.py path/to/invited.csv
#   invited.csv = the organiser's attendee sheet exported as CSV
#   (columns: ลำดับ, นำเรียน, หน่วยงาน (C), ชื่อ-สกุล (D), เบอร์ติดต่อ, ภาคส่วน (F)).
#   The CSV holds phone numbers — keep it OUT of the repo (see tools/README.md).
# Reads data.json (project "nan-forest-organic" + nan_geo.json) and rewrites data.json › forumBase.
import csv, json, re, hashlib, collections, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + os.sep
CSV = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'invited.csv')
rows = list(csv.reader(open(CSV, encoding='utf-8')))[1:]
geo = json.load(open(ROOT + 'nan_geo.json', encoding='utf-8'))
TAM = {}
for f in geo['tambon']['features']:
    TAM.setdefault(f['properties']['tam_th'], []).append(f['properties']['amp_th'])
AMP = [f['properties']['amp_th'] for f in geo['amphoe']['features']]

MARKS = 'ัิ-ฺ็-๎'
def fix(s):
    s = re.sub(r'\s+', ' ', str(s or '')).strip()
    s = re.sub('่(?=้)', '', s)                         # ่้ -> ้
    s = re.sub(r'(([' + MARKS + r']){1,2})\1+', r'\1', s)          # repeated marks / mark pairs
    s = re.sub('([\u0E38\u0E39])[\u0E38\u0E39]', r'\1', s)            # ู + ุ
    return s
def key(s): return re.sub(r'[\s​.,;:()\[\]{}"\'“”‘’\-–—_/\\|ฯ]+', '', fix(s).lower())
def hid(s): return hashlib.md5(s.encode()).hexdigest()[:8]

dj = json.load(open(ROOT + 'data.json', encoding='utf-8'))
forest = [p for p in dj['projects'] if p['id'] == 'nan-forest-organic'][0]
fnodes = {n['id']: n for n in forest['nodes']}

# organisations named in the list that are the same as a researched node (checked by hand)
SAME = {
  'สำนักงานทรัพยากรธรรมชาติและสิ่งแวดล้อมจังหวัดน่าน': 'ORG10',
  'เกษตรจังหวัดน่าน': 'AGR02',
  'สำนักงานป้องกันและบรรเทาสาธารณภัยจังหวัดน่าน': 'ORG11',
  'ศูนย์ป่าไม้น่าน': 'ORG09',
  'วิทยาลัยชุมชนน่าน': 'AGR09',
  'มูลนิธิรักษ์ป่าน่าน': 'ORG24',
  'มูลนิธิรักษ์ไทย': 'ORG29',
  'รีคอฟ': 'ORG28',
  'Wyss Academy for Nature (ศูนย์เอเชียตะวันออกเฉียงใต้)': 'ORG30',
  'นักปฏิบัติการชุมชนชำนาญการพิเศษ สถาบันพัฒนาองค์กรชุมชน (องค์การมหาชน)': 'ORG14',
  'นักบริหารแผนงานชำนาญการ สสส.': 'ORG19',
  'ศูนย์วิจัยข้าวแพร่': 'AGR11',
}
SAME_NOTE = {
  'นักปฏิบัติการชุมชนชำนาญการพิเศษ สถาบันพัฒนาองค์กรชุมชน (องค์การมหาชน)': 'ในรายชื่อระบุเป็นตำแหน่ง (นักปฏิบัติการชุมชนชำนาญการพิเศษ) — รวมเข้ากับ พอช.',
  'นักบริหารแผนงานชำนาญการ สสส.': 'ในรายชื่อระบุเป็นตำแหน่ง (นักบริหารแผนงานชำนาญการ) — รวมเข้ากับ สสส.',
  'รีคอฟ': 'ในรายชื่อเขียนว่า "รีคอฟ" — รวมเข้ากับ RECOFTC',
  'เกษตรจังหวัดน่าน': 'ในรายชื่อเขียนว่า "เกษตรจังหวัดน่าน" — รวมเข้ากับ สำนักงานเกษตรจังหวัดน่าน',
  'Wyss Academy for Nature (ศูนย์เอเชียตะวันออกเฉียงใต้)': 'ชื่อในรายชื่อ: Wyss Academy for Nature (ศูนย์เอเชียตะวันออกเฉียงใต้)',
}
# rename position-like / variant entries to an organisation name
RENAME = {
  'ประธานสภาองค์กรชุมชนจังหวัดน่าน': 'สภาองค์กรชุมชนจังหวัดน่าน',
  'มจร': 'มหาวิทยาลัยมหาจุฬาลงกรณราชวิทยาลัย (มจร)',
}
# possible duplicates — kept separate, noted on the node (name in list -> note)
MAYBE = {
  'สำนักงานด้านความยั่งยืนและพัฒนาชุมชน จังหวัดน่าน เครือเจริญโภคภัณฑ์': 'อาจซ้ำ/เกี่ยวข้องกับ "ซีพีอาสา (เครือเจริญโภคภัณฑ์)" ในข้อมูลสืบค้น',
  'ศูนย์ประสานงานประชาคมจังหวัดน่าน': 'อาจซ้ำกับ "ศูนย์ประสานงานประชาคมน่าน" และ "ประชาคมจังหวัดน่าน" (ข้อมูลสืบค้น)',
  'ศูนย์ประสานงานประชาคมน่าน': 'อาจซ้ำกับ "ศูนย์ประสานงานประชาคมจังหวัดน่าน" และ "ประชาคมจังหวัดน่าน" (ข้อมูลสืบค้น)',
  'สมาคมสื่อมวลชนจังหวัดน่าน': 'อาจซ้ำกับ "สมาคมสื่อสารมวลชนจังหวัดน่าน" · รวมแถวที่สะกด "สื่ื่อมวลชน" ไว้ที่นี่แล้ว',
  'สมาคมสื่อสารมวลชนจังหวัดน่าน': 'อาจซ้ำกับ "สมาคมสื่อมวลชนจังหวัดน่าน"',
  'สถานีวิทยุกระจายเสียงแห่งประเทศไทยจังหวัดน่าน': 'เกี่ยวข้องกับ "ประชาสัมพันธ์จังหวัดน่าน" (สังกัดกรมประชาสัมพันธ์) — ตรวจว่าแยกหรือรวม',
  'ประชาสัมพันธ์จังหวัดน่าน': 'เกี่ยวข้องกับ "สถานีวิทยุกระจายเสียงแห่งประเทศไทยจังหวัดน่าน" (สังกัดกรมประชาสัมพันธ์)',
  'สถานีวิทยุอสมท.น่าน': 'ต่างจาก สวท.น่าน (คนละหน่วยงาน) — ตรวจชื่อ',
  'โรงเรียนศรีนครน่าน': 'ในรายชื่อช่อง "นำเรียน" ระบุ "ศูนย์การเรียนรู้โจ้โก้" — อาจเป็นกลุ่มเดียวกับ ศูนย์ PAT / ศูนย์การเรียนรู้โจ้โก้',
  'ศูนย์ PAT': 'ในรายชื่อช่อง "นำเรียน" ระบุ "ศูนย์การเรียนรู้โจ้โก้" — อาจซ้ำกับ ศูนย์การเรียนรู้โจ้โก้',
  'ศูนย์การเรียนรู้โจ้โก้': 'อาจเกี่ยวข้อง/ซ้ำกับ "ศูนย์ PAT" และ "โรงเรียนศรีนครน่าน" (นำเรียนเดียวกัน)',
  'บ้านกิ่วม่วง': 'อาจเป็นชุมชนเดียวกับ "กลุ่ม สสย. กิ่วม่วง"',
  'กิ่วม่วง': 'อาจเป็นชุมชนเดียวกับ "บ้านกิ่วม่วง" (พื้นที่ EU)',
  'อุทยานดอยภูคา': 'หน่วยงานในสังกัด "กรมอุทยานแห่งชาติ สัตว์ป่า และพันธุ์พืช" (ข้อมูลสืบค้น) — แยกไว้',
  'เครือข่ายสุขภาวะ/สสส./สคล.': 'อาจซ้ำ/เกี่ยวข้องกับ "สำนักงานกองทุนสนับสนุนการสร้างเสริมสุขภาพ (สสส.)" · ไม่ระบุภาคส่วน',
  'คณะกรรมการมูลนิธิฯ': 'ไม่ระบุชื่อมูลนิธิ — อาจหมายถึงมูลนิธิผู้จัด (เช่น มูลนิธิฮักเมืองน่าน) — ตรวจสอบ',
  'มหาวิทยาลัยมหาจุฬาลงกรณราชวิทยาลัย (มจร)': 'ในรายชื่อเขียนว่า "มจร" — อาจเป็นวิทยาเขตน่าน',
  'สภาองค์กรชุมชนจังหวัดน่าน': 'รวมแถว "ประธานสภาองค์กรชุมชนจังหวัดน่าน" ไว้ที่นี่',
  'ศิลาเพชร': 'ตำบลเดียวกับ "ป่าชุมชนห้วยบัง บ้านนาคำ" (ข้อมูลสืบค้น)',
  'ถืมตอง': 'ตำบลเดียวกับพื้นที่ "กลุ่มอนุรักษ์ป่าขุนสมุนเสมียน" (ข้อมูลสืบค้น)',
  'ดอนถืมตอง': 'อาจอยู่ใน ต.ถืมตอง — ตรวจพื้นที่',
  'เทศบาลตำบลสันติสุข': 'คนละหน่วยงานกับ "กลุ่มอนุรักษ์ป่าอำเภอสันติสุข"',
  'เชียงกลาง': 'กลุ่มเยาวชน สสย. — ไม่ใช่โรงพยาบาลเชียงกลาง',
  'ผู้อำนวยการฝ่ายปฎิบัติการภาคเหนือ': 'ในรายชื่อระบุเป็นตำแหน่ง ไม่ระบุหน่วยงาน — ตรวจสอบ',
  'ศูนย์พัฒนาราษฎรบนพื้นที่สูงจังหวัดน่าน': 'คนละหน่วยงานกับ "สถาบันวิจัยและพัฒนาพื้นที่สูง (สวพส.)" — ตรวจสอบ',
}
INDIV = {'นักวิชาการอิสระ', 'นักวิชาการเกษตรปฏิบัติการ', 'ผู้สื่อข่าวอิสระ', 'ข่าวสื่อออนไลน์'}

def otype_of(name, F):
    n = name
    if re.search(r'องค์การบริหารส่วน|เทศบาล', n): return 'local'
    if re.search(r'^วัด|ศรัทธาวัด', n): return 'religious'
    if re.search(r'โรงเรียน|มหาวิทยาลัย|วิทยาลัย|สถาบันสิ่งแวดล้อม', n): return 'academic'
    if re.search(r'สถานีวิทยุกระจายเสียงแห่งประเทศไทย|ประชาสัมพันธ์จังหวัด', n): return 'gov'
    if re.search(r'สื่อเนชั่น|เดลินิวส์|เพจ|ข่าวสื่อ|อสมท|เครือเจริญ', n): return 'business'
    if re.search(r'สมาคม|มูลนิธิ|ชมรม', n): return 'ngo'
    if re.search(r'Wyss|รีคอฟ|RECOFTC', n): return 'intl'
    return {'ภาครัฐ': 'gov', 'องค์กรพัฒนา': 'ngo', 'สถาบันวิชาการ/นักวิชาการ': 'academic', 'เอกชน': 'business',
            'เครือข่ายป่าชุมชน': 'community', 'เครือข่ายเกษตร': 'community', 'สสย.': 'community', 'พื้นที่ EU': 'community',
            'แกนนำชุมชน': 'community', 'ชุมชน': 'community', 'พื้นที่ ADAP น่าน': 'community'}.get(F, '')

SEC_OF_F = {'เครือข่ายป่าชุมชน': ['env'], 'เครือข่ายเกษตร': ['agri']}

skipped_blank = 0
groups = collections.OrderedDict()   # canonical name -> data
for r in rows:
    C, B, D, F = fix(r[2]), fix(r[1]), fix(r[3]), fix(r[5])
    if not C:
        skipped_blank += 1; continue
    C0 = C
    name, area = RENAME.get(C, C), ''
    if C in TAM and F in ('เครือข่ายป่าชุมชน', 'เครือข่ายเกษตร'):
        name = F + ' ต.' + C; area = 'ต.' + C + ' อ.' + TAM[C][0]
    elif F == 'เครือข่ายเกษตร':
        name = 'เครือข่ายเกษตร ' + C
    elif F == 'สสย.' and not re.search(r'^(โรงเรียน|วัด|สภา|ทีม|เด็ก|เยาวชน|มหาวิทยาลัย)', name):
        name = 'กลุ่ม สสย. ' + C
    if C in ('สมาคมสื่ื่อมวลชนจังหวัดน่าน',) or key(C) == key('สมาคมสื่อมวลชนจังหวัดน่าน'): name = 'สมาคมสื่อมวลชนจังหวัดน่าน'
    g = groups.setdefault(name, {'name': name, 'orig': set(), 'F': collections.Counter(), 'n': 0, 'people': [], 'pos': set(), 'area': area})
    g['orig'].add(C0); g['F'][F] += 1; g['n'] += 1
    if B and B != C0 and not re.match(r'^(นาย|นาง|คุณ|พี่|ผญ|ผศ|รศ|อาจารย์|ดร)', B) and not B.startswith(C0[:6]):
        if len(B) < 70: g['pos'].add(B)
    g['people'].append((D, F, C0))

def is_minor_or_placeholder(name, org):
    if not name or name.startswith('เจ้าหน้าที่'): return 'placeholder'
    if org.startswith('วัดนิโคร'): return 'youth'                 # youth programme (สสย.) incl. novices
    if org.startswith('โรงเรียน') and not re.search(r'ครู', name): return 'student'
    return ''

HUB = 'ORG02'  # มูลนิธิฮักเมืองน่าน
def link(lid, s, t, label, status='confirmed_doc', w=2, kind=''):
    d = {'id': lid, 's': s, 't': t, 'w': w, 'label': label, 'status': status, 'evidence': 'SRC36', 'created': 1764300000000}
    if kind: d['kind'] = kind   # 'invite' = invitation tie (shown lighter, can be hidden, excluded from network metrics)
    return d

base_nodes = [dict(n) for n in forest['nodes'] if n['type'] != 'person']
keep = {n['id'] for n in base_nodes}
base_links = [dict(l) for l in forest['links'] if l['s'] in keep and l['t'] in keep]
bn = {n['id']: n for n in base_nodes}
new_nodes, new_links, people_stats = [], [], collections.Counter()
ts = 1764300000000
for name, g in groups.items():
    F = [f for f, _ in g['F'].most_common() if f]
    grp = F[0] if F else ''
    extraF = F[1:]
    pos = sorted(g['pos'])
    role = 'ได้รับเชิญเข้าร่วมน่านฟอรั่ม 2569: ' + str(g['n']) + ' คน' + (' · เชิญ: ' + '; '.join(pos[:3]) if pos else '')
    origs = sorted(g['orig'])
    sid = next((SAME[o] for o in origs if o in SAME), None)
    notes = [MAYBE[x] for x in [name] + origs if x in MAYBE]
    notes += [SAME_NOTE[o] for o in origs if o in SAME_NOTE]
    if extraF: notes.append('ในรายชื่อมีหลายภาคส่วน: ' + ', '.join(F))
    if name in INDIV: notes.append('เป็นกลุ่มบุคคล/อาชีพ ไม่ใช่หน่วยงาน')
    notes = list(dict.fromkeys(notes))
    if any(o != name for o in origs) and not sid and name not in MAYBE and not name.startswith(('เครือข่าย', 'กลุ่ม สสย.')):
        notes.append('ชื่อในรายชื่อ: ' + ', '.join(origs))
    if sid:
        n = bn[sid]
        n['invited'] = '2569'; n['invN'] = g['n']; n['group'] = grp
        n['role'] = (n.get('role') or '') + ' · ' + role
        n['evidence'] = (n.get('evidence') or '') + '; SRC36'
        if notes: n['note'] = ((n.get('note') or '') + ' · ' + ' · '.join(notes)).strip(' ·')
        nid = sid
    else:
        nid = 'I' + hid(name)
        secs = SEC_OF_F.get(grp, [])
        new_nodes.append({'id': nid, 'name': name, 'name_en': '', 'type': 'org', 'role': role, 'sectors': secs,
            'otype': otype_of(name, grp), 'level': '', 'area': g['area'], 'status': 'confirmed_doc', 'evidence': 'SRC36',
            'note': ' · '.join(notes), 'group': grp, 'invited': '2569', 'invN': g['n'], 'a': None, 'created': ts}); ts += 1
        # every newly added invited organisation is linked to มูลนิธิฮักเมืองน่าน (ORG02) — requested by PD 28 พ.ย. 2569
        if nid != HUB:
            new_links.append(link('LH' + hid(nid + HUB), nid, HUB, 'ได้รับเชิญร่วมน่านฟอรั่ม 2569 (เชื่อมกับมูลนิธิฮักเมืองน่าน)', 'confirmed_doc', 2, 'invite'))
        if name.startswith('เครือข่ายป่าชุมชน ต.'):
            new_links.append(link('LI' + hid(name + 'ORG01'), nid, 'ORG01', 'ผู้แทนเครือข่ายป่าชุมชนระดับตำบล (จากรายชื่อผู้เข้าร่วม) — ตรวจสอบ', 'pending', 2))
    # people (adults with a real name only)
    for (D, F_, C0) in g['people']:
        why = is_minor_or_placeholder(D, C0)
        if why: people_stats[why] += 1; continue
        pid = 'Q' + hid(D + '|' + name)
        pnote = 'ผู้ได้รับเชิญน่านฟอรั่ม 2569 (ข้อมูลส่วนบุคคล — ซ่อนเป็นค่าเริ่มต้น)'
        if 'พิมลพรรณ' in D: pnote += ' · คนเดียวกับ ดร.พิมลพรรณ สกิดรัมย์ ผอ.วชช.น่าน (โปรเจคป่าชุมชน)'
        if 'ชาตรี เจริญศิริ' in D: pnote += ' · อาจเป็น นพ.ชาตรี เจริญศิริ (อดีต ผอ.วชช.น่าน)'
        new_nodes.append({'id': pid, 'name': D, 'name_en': '', 'type': 'person', 'role': '', 'note': pnote, 'status': 'confirmed_doc',
            'evidence': 'SRC36', 'group': F_ or grp, 'invited': '2569', 'a': None, 'created': ts}); ts += 1
        new_links.append(link('LP' + hid(pid), pid, nid, 'ผู้ได้รับเชิญ (น่านฟอรั่ม 2569)', 'confirmed_doc', 3))
        people_stats['named'] += 1

# ---- organisations added by the data maintainer (PD, 28 พ.ย. 2569) ----
EXTRA_ORGS = [
  {'id': 'X_IRD', 'name': 'สถาบันวิจัยเพื่อการพัฒนา ประเทศฝรั่งเศส (IRD)', 'name_en': 'IRD – French National Research Institute for Sustainable Development',
   'otype': 'academic', 'country': 'FR', 'sectors': ['env', 'agri'], 'area': 'ฝรั่งเศส',
   'role': 'บทบาทวิจัยและพัฒนา — ทำงานร่วมกับจุฬาลงกรณ์มหาวิทยาลัย และมหาวิทยาลัยเกษตรศาสตร์',
   'role_en': 'Research and development — works with Chulalongkorn University and Kasetsart University'},
  {'id': 'X_CU', 'name': 'จุฬาลงกรณ์มหาวิทยาลัย', 'name_en': 'Chulalongkorn University',
   'otype': 'academic', 'country': 'TH', 'sectors': ['env', 'agri'], 'area': 'กรุงเทพฯ',
   'role': 'มหาวิทยาลัย — ภาคีวิจัยและพัฒนากับ IRD ฝรั่งเศส', 'role_en': 'University — research and development partner of IRD'},
  {'id': 'X_KU', 'name': 'มหาวิทยาลัยเกษตรศาสตร์', 'name_en': 'Kasetsart University',
   'otype': 'academic', 'country': 'TH', 'sectors': ['agri', 'env'], 'area': 'กรุงเทพฯ',
   'role': 'มหาวิทยาลัย — ภาคีวิจัยและพัฒนากับ IRD ฝรั่งเศส', 'role_en': 'University — research and development partner of IRD'},
]
EXTRA_LINKS = [('X_IRD', 'X_CU', 'ความร่วมมือวิจัยและพัฒนา'), ('X_IRD', 'X_KU', 'ความร่วมมือวิจัยและพัฒนา')]
for o in EXTRA_ORGS:
    new_nodes.append(dict(o, type='org', level='', status='confirmed_org', evidence='SRC39', group='',
        note='เพิ่มโดยผู้ดูแลข้อมูล 28 พ.ย. 2569 · ด้าน: จัดโดยประเมิน — ตรวจสอบ', a=None, created=ts)); ts += 1
for s_, t_, lb in EXTRA_LINKS:
    new_links.append({'id': 'LX' + hid(s_ + t_), 's': s_, 't': t_, 'w': 4, 'label': lb, 'status': 'confirmed_org', 'evidence': 'SRC39', 'created': ts})
dj['sources']['SRC39'] = {'title': 'ข้อมูลจากผู้ดูแลโครงการ: IRD (ฝรั่งเศส) มีบทบาทวิจัยและพัฒนา ร่วมกับจุฬาลงกรณ์มหาวิทยาลัย และมหาวิทยาลัยเกษตรศาสตร์', 'publisher': 'ผู้ดูแลข้อมูล Nan Network',
    'url': '', 'date': '2569-11-28', 'read': 'แจ้งโดยตรง', 'supports': 'หน่วยงาน IRD, จุฬาฯ, ม.เกษตรศาสตร์ และเส้นเชื่อมระหว่างกัน'}

# ---- survey answers: spelling variants -> one canonical organisation name (applied in the web app) ----
_W = 'Wyss Academy for Nature – Hub Southeast Asia'
FEED_ALIASES = {
  'สสย': 'สถาบันสื่อเด็กและเยาวชน (สสย.)', 'สถาบันสื่อเด็กและเยาวชน': 'สถาบันสื่อเด็กและเยาวชน (สสย.)',
  'สดย.บ่อเกลือ': 'กลุ่ม สสย. บ่อเกลือ', 'เยาวชนกิ่วม่วงอำเภอสันติสุข จังหวัดน่าน': 'กลุ่ม สสย. กิ่วม่วง',
  'วิทยาลัยชุมชน': 'วิทยาลัยชุมชนน่าน', 'วิทยาลัยชุมชนน่าน, มูลนิธิน่านศึกษา': 'วิทยาลัยชุมชนน่าน',
  'วิส อคาเดมี่': _W, 'The WYZZ Academy for Nature': _W, 'Wyss academy': _W, 'Wyss Academy for Nature': _W,
  'มูลนิธิฮักน่าน': 'มูลนิธิฮักเมืองน่าน', 'มูลนิธิฮักเมืองย่าน': 'มูลนิธิฮักเมืองน่าน',
  'Ird - Chulalongkorn': 'สถาบันวิจัยเพื่อการพัฒนา ประเทศฝรั่งเศส (IRD)',
  'Ramangalan University of technology lana nan': 'มทร.ล้านนา น่าน / ศูนย์วนเกษตร-พฤกษเภสัช (PAD)', 'มทร.น่าน': 'มทร.ล้านนา น่าน / ศูนย์วนเกษตร-พฤกษเภสัช (PAD)',
  'มหาวิทยาลัยเทคโนโลยีราชมงคลล้านนา น่าน': 'มทร.ล้านนา น่าน / ศูนย์วนเกษตร-พฤกษเภสัช (PAD)',
  'สำนักงานด้านความยั่งยืนและพัฒนาชุมชน เครือเจริญโภคภัณฑ์': 'สำนักงานด้านความยั่งยืนและพัฒนาชุมชน จังหวัดน่าน เครือเจริญโภคภัณฑ์',
  'สำนักงานด้านความยั่งยืนและพัฒนาชุมชน จ.น่าน เครือเจริญโภคภัณฑ์': 'สำนักงานด้านความยั่งยืนและพัฒนาชุมชน จังหวัดน่าน เครือเจริญโภคภัณฑ์',
  'สำนักสำนักงานทรัพยากรธรรมชาติและสิ่งแวดล้อมจังหวัดน่าน': 'สำนักงานทรัพยากรธรรมชาติและสิ่งแวดล้อมจังหวัดน่าน',
  'สำนักงานทรัพยากรและสิ่งแวดล้อมจังหวัดน่าน': 'สำนักงานทรัพยากรธรรมชาติและสิ่งแวดล้อมจังหวัดน่าน',
  'สำนักกองทุนสนับสนุนการส่งเสริมสุขภาพ': 'สำนักงานกองทุนสนับสนุนการสร้างเสริมสุขภาพ (สสส.)',
  'สคล.': 'เครือข่ายสุขภาวะ/สสส./สคล.', 'สภาองค์กรชุมชน': 'สภาองค์กรชุมชนจังหวัดน่าน',
  'สถาบันพัฒนาองค์กรชุมชน': 'สถาบันพัฒนาองค์กรชุมชน (องค์การมหาชน) (พอช.)', 'พอช.การสร้างความเข้มแข็งองค์กรชุมชน': 'สถาบันพัฒนาองค์กรชุมชน (องค์การมหาชน) (พอช.)',
  'สภาเด็กอำเภอสันติสุข': 'สภาเด็ก อ.สันติสุข', 'สภาเด็กและเยาวชนอำเภอสันติสุข': 'สภาเด็ก อ.สันติสุข',
  'สภาเด็กและเภาวชนอำเภอนาหมื่น': 'สภาเด็กและเยาวชนอำเภอนาหมื่น',
  'โรงเรียนแม่จริม': 'โรงเรียนแม่จริม-สภาเด็กจังหวัด',
  'โรงเรียนพระปริยัติธรรมวัดนิโครธาราม': 'วัดนิโคร', 'รร.พระปริยัติธรรมวีดนิโครธาราม': 'วัดนิโคร', 'โรงเรียนวัดนิโครธาราม': 'วัดนิโคร',
  'บ้านพักเด็กจังหวัดน่าน2': 'บ้านพักเด็กและครอบครัวจังหวัดน่าน',
  'พ.ม.': 'สำนักงานพัฒนาสังคมและความมั่นคงของมนุษย์จังหวัดน่าน', 'พอมจน่าน': 'สำนักงานพัฒนาสังคมและความมั่นคงของมนุษย์จังหวัดน่าน',
  'ป่าชุมชน ต.อละ': 'เครือข่ายป่าชุมชน ต.และ', 'ป่าชุมชน ต.และ': 'เครือข่ายป่าชุมชน ต.และ',
  'ตำบลถืมตอง': 'กลุ่มชาวนาตำบลถืมตอง (ผลิตเมล็ดพันธุ์ข้าว)', 'กลุ่มชาวนาตำบลถืมตอง': 'กลุ่มชาวนาตำบลถืมตอง (ผลิตเมล็ดพันธุ์ข้าว)',
  'สำนักงานสาธารณสุขจังหวัด': 'สำนักงานสาธารณสุขจังหวัดน่าน', 'สสจ.น่าน + ร.พ.น่าน + ร.พ.บ่อเกลือ': 'สำนักงานสาธารณสุขจังหวัดน่าน',
  'ศูนย์คุ้มครองสิทธิผู้บริโภคจังหวัดน่าน พัฬนาระบบขนส่งที่เข้าถึงได้': 'ศูนย์คุ้มครองสิทธิผู้บริโภคจังหวัดน่าน', 'ศูนยคุ้มครองสิทธิผู้บริโภคจังหวัดน่าน': 'ศูนย์คุ้มครองสิทธิผู้บริโภคจังหวัดน่าน',
  'TEI': 'สถาบันสิ่งแวดล้อมไทย',
  'วิสาหกิจชุมชนเกษตรอินทรีย์ ต.ศรีษะเกษ': 'วิสาหกิจชุมชนกลุ่มเกษตรอินทรีย์ตำบลศรีษะเกษ',
  'วิสาหกิจชุมชนกลุ่มเกษตรอินทรีย์ตำบลศรีษะเกษ/สมาพันธ์เกษตรกรรมยั่งยืนจังหวัดน่าน': 'วิสาหกิจชุมชนกลุ่มเกษตรอินทรีย์ตำบลศรีษะเกษ',
  'เครือข่ายเกษตรอินทรีย์ ตำบลบัวใหญ่ นาน้อย': 'วิสาหกิจชุมชนกลุ่มเกษตรอินทรีย์ตำบลบัวใหญ่ (อ.นาน้อย)',
  'สนง.พาณิชย์จังหวัด': 'สำนักงานพาณิชย์จังหวัดน่าน', 'พานิชย์จังหวัด': 'สำนักงานพาณิชย์จังหวัดน่าน',
  'สน.เกษตรกรจังหวัด': 'สำนักงานเกษตรจังหวัดน่าน', 'เกษตรจังหวัด. เรื่องเกษตรอินทรีย์': 'สำนักงานเกษตรจังหวัดน่าน',
  'อบจ.น่าน เกษตรอินทรีย์มาตรฐานการรับรองแบบมีส่วนร่วม': 'องค์การบริหารส่วนจังหวัดน่าน (อบจ.)', 'อบจ': 'องค์การบริหารส่วนจังหวัดน่าน (อบจ.)',
  'พัฒนาชุมชน. การตลาด': 'สำนักงานพัฒนาชุมชนจังหวัดน่าน',
  'สพป. สพฐ.': 'สพป.น่าน เขต 1–2', 'สพป.น่าน เขต 1 และเขต 2': 'สพป.น่าน เขต 1–2', 'สพป.น่าน เขต 1': 'สพป.น่าน เขต 1–2', 'สพป.น่าน เขต 2': 'สพป.น่าน เขต 1–2',
  'ศูนย์วิจัยเกษตรที่สูงแบบโครงการหลวง': 'สถาบันวิจัยและพัฒนาพื้นที่สูง (สวพส.) / โครงการพัฒนาพื้นที่สูงแบบโครงการหลวงกลุ่ม 3 ลุ่มน้ำน่าน',
  'สถาบันวิจัยเกษตรที่สูงแบบการหลวง': 'สถาบันวิจัยและพัฒนาพื้นที่สูง (สวพส.) / โครงการพัฒนาพื้นที่สูงแบบโครงการหลวงกลุ่ม 3 ลุ่มน้ำน่าน',
  'สำนักงานศึกษาธิการจังหวัดน่าน': 'ศึกษาธิการจังหวัดน่าน',
  'ภาควิชาภูมิศาสตร์': 'ภาควิชาภูมิศาสตร์ มหาวิทยาลัยเชียงใหม่', 'ภาควิชาภูมิศาสตร์ มช': 'ภาควิชาภูมิศาสตร์ มหาวิทยาลัยเชียงใหม่',
  'องค์กรปกครองส่วนท้องถิ่น': 'องค์กรปกครองส่วนท้องถิ่น (อปท.)', 'อปท.': 'องค์กรปกครองส่วนท้องถิ่น (อปท.)', 'อปท': 'องค์กรปกครองส่วนท้องถิ่น (อปท.)', 'เทศบาลและ อบต.': 'องค์กรปกครองส่วนท้องถิ่น (อปท.)',
  'ป่าใม้': 'ป่าไม้', 'กรมทรัพย์พยากรสิ่งแวดล้อม': 'กรมทรัพยากรธรรมชาติและสิ่งแวดล้อม',
}
dj['feedAliases'] = FEED_ALIASES

import sector_fix
print('sector-assessed', sector_fix.apply(new_nodes, dj['sources']))
forum = {'name': 'น่านฟอรั่ม 2569 (สืบค้น + ผู้ได้รับเชิญ)', 'nodes': base_nodes + new_nodes, 'links': base_links + new_links}
dj['forumBase'] = forum
dj['sources']['SRC36'] = {'title': 'รายชื่อผู้ได้รับเชิญเข้าร่วมน่านฟอรั่ม 28 พ.ย. 2569 (ไฟล์ผู้จัด: คอลัมน์หน่วยงาน ชื่อ-สกุล ภาคส่วน)', 'publisher': 'ทีมผู้จัดน่านฟอรั่ม',
    'url': '', 'date': '2569-11-28', 'read': 'ข้อมูลภายใน (ไม่เผยแพร่เบอร์โทร)', 'supports': 'หน่วยงานและภาคส่วนของผู้ได้รับเชิญ; ชื่อบุคคลเฉพาะผู้ใหญ่ที่ระบุชื่อ (ซ่อนเป็นค่าเริ่มต้น)'}
dj['seedVersion'] = '2026-11-29-v3g'
json.dump(dj, open(ROOT + 'data.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
inv_orgs = [n for n in new_nodes if n['type'] == 'org']
print('groups', len(groups), 'new orgs', len(inv_orgs), 'merged', sum(1 for n in base_nodes if n.get('invited')), 'people', dict(people_stats), 'skipped blank C rows', skipped_blank)
print('noted', sum(1 for n in new_nodes + base_nodes if n.get('note') and 'อาจ' in n.get('note', '')))
if '-v' in sys.argv:
    for n in inv_orgs: print(n['id'], n['group'] or '-', n['otype'] or '-', '|', n['name'], '|', n['area'], '|', n['note'][:80])

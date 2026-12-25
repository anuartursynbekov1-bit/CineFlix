import pymupdf as f,json,textwrap
from pathlib import Path
D=f.open()
nav=(.06,.12,.21);red=(.76,.12,.23);teal=(.02,.39,.39);white=(1,1,1);ice=(.93,.96,.98)
def box(x,y,w,h,c):p.draw_rect((x,y,x+w,y+h),color=None,fill=c)
def t(x,y,a,s=11,font='helv',c=nav):
 assert x+f.get_text_length(a,font,s)<590,(a,x,s)
 p.insert_text((x,y),a,fontname=font,fontsize=s,color=c)
def page(k,title):
 global p,y
 p=D.new_page(width=595,height=842);box(0,0,595,6,red);t(40,40,'CINEFLIX    /    '+k,10,'hebo',red);t(40,83,title,24,'hebo');y=116
 box(40,788,515,1,ice);t(40,810,'ADVANCED DATABASES     /     SE-2505                                      DATA MODEL     /     0'+str(len(D)-1),10,'hebo',teal)
def h(a):
 global y
 t(40,y,a,14,'hebo',teal);y+=21
def para(a):
 global y
 for l in textwrap.wrap(a,93):t(40,y,l);y+=15
 y+=7;assert y<798,y
def code(a):
 global y
 ls=a.splitlines();box(40,y-12,515,14*len(ls)+11,ice)
 for l in ls:t(49,y+3,l,10,'cour');y+=14
 y+=20
def table(rows,xx):
 global y
 for i,row in enumerate(rows.splitlines()):
  box(40,y-14,515,22,nav if not i else ice if i%2 else (.98,.99,1))
  for x,a in zip(xx,row.split('|')):t(x,y,a,10,'hebo' if not i else 'helv',white if not i else nav)
  y+=22
 y+=15
p=D.new_page(width=595,height=842);box(0,0,595,842,nav);box(45,61,55,6,red)
t(45,100,'ASTANA IT UNIVERSITY     /     ADVANCED DATABASES (NoSQL)',11,'hebo',white)
for i in range(6):box(46+83*i,178,72,95,(.29+i*.1,.1,.23))
p.draw_polyline([(270,195),(270,254),(322,225),(270,195)],fill=white,color=white)
t(41,380,'CineFlix',75,'hebo',white);t(45,429,'Movie streaming service',26,'helv',white)
t(45,475,'Assignment 3   /   Topic 06   /   Data modeling with MongoDB',14,'helv',white)
t(45,618,'TEAM    /    SE-2505',12,'hebo',(.5,.88,.87))
for i,n in enumerate(['Anuar Tursynbekov','Zhanaiym Sadyk','Bissenbek Ayaulym']):t(45,659+i*31,n,17,'helv',white)
page('01    WORKLOAD','What happens when viewers press play?')
para('CineFlix lets subscribers browse movies and series, save titles and resume playback. Editors maintain the catalogue and viewers rate what they watch. The service must enforce paid access and preserve progress across devices. Video files live in object storage, outside MongoDB.')
h('Planning assumptions')
para('Start with 10,000 accounts and add 1,000 net per month. Assume 60% hold a current plan. Each day 20% of accounts start two sessions each. Linear growth gives 16,000 average accounts and 6,400 sessions per day over the next year.')
table("""Entity|Today|Year 1|Size each|Basis
User|10,000|22,000|1 KB|Profile and up to 30 saved IDs
Subscription|6,000|13,200|100 B|Current plan inside profile
Title|2,000|2,600|500 B|50 new releases per month
Viewing session|120,000|2,456,000|250 B|30 days initially, then 6,400/day
Rating|20,000|44,000|130 B|Two distinct ratings per account
Saved title|80,000|176,000|20 B|Eight IDs per user on average""",[47,152,220,288,355])
para('Sizes allow for field names and BSON overhead. Embedded values are included in profile budgets. Sessions dominate year-one storage at about 614 MB before indexes and replicas.')
h('Ranked daily operations at launch')
table("""Rank|Operation|Type|Per day|Service target
01|Check plan before playback|Read|4,000|Fresh primary read, under 50 ms
02|Open title with mean score|Read|8,000|Under 80 ms, score lag under 1 h
03|Save playback position|Write|80,000|Majority acknowledgement, 150 ms
04|List 10 recent sessions|Read|2,000|Under 100 ms
05|Start session|Write|4,000|Durable, retry with same ID
06|Renew current plan|Write|200|Majority, no lost renewal
07|Browse genre by release year|Read|6,000|Under 150 ms
08|Save or remove a title|Write|400|Atomic, no duplicate IDs
09|Create a rating|Write|66|Durable, one per user and title
10|Refresh rating summary|R/W|24 batches|Reconcile within one hour""",[47,87,261,310,369])
para('Each active user opens four detail pages, browses three lists and checks history once. Each session saves once a minute for 20 minutes. One in five active viewers edits a list. Monthly renewals average 6,000 / 30 per day. New users add about 2,000 ratings per month.')
def diagram(cr):
 global y
 top=y
 def node(x,b,w,n,ls):
  box(x,b,w,82,ice);box(x,b,w,23,teal if cr else nav);t(x+7,b+16,n,11,'hebo',white)
  for j,l in enumerate(ls):t(x+7,b+39+16*j,l,10)
 def line(x,b,u,v):p.draw_line((x,b),(u,v),color=red,width=1.4)
 a=top+13
 node(45,a+104,142,'users' if cr else 'User',['ID, email, display name','plan { tier, until }  0..1','savedIds[]  0..30'] if cr else ['Account ID, email','Display name'])
 node(408,a+104,142,'titles' if cr else 'Title',['ID, name, kind, year','genre, durationSec','stats { count, mean }'] if cr else ['Title ID, name, genre','Year, kind, duration'])
 for i,(name,ls) in enumerate([('watch_history' if cr else 'Viewing session',['userId, titleId','titleName, positionSec','updatedAt'] if cr else ['Session ID, position','Last update']),('ratings' if cr else 'Rating',['userId, titleId','stars, createdAt'])]):
  b=a+i*210;node(226,b,143,name,ls)
  for x,u,v,label in [(115,226,0,'1 : N'),(480,369,0,'N : 1')]:
   line(x,b+41,u,b+41);line(x,b+41,x,a+(186 if i else 104));t(x+6 if x==115 else x-43,b+34,label,10,'hebo',red)
 line(187,a+146,408,a+146);t(214,a+137,'Saves    M : N    (0-30 per user)',10,'hebo',red)
 if not cr:
  line(45,a+146,40,a+146);line(40,a+146,40,a+334);line(40,a+334,88,a+334);t(46,a+314,'1 : 0..1',10,'hebo',red)
  box(88,a+319,295,32,nav);t(96,a+339,'Subscription    /    plan tier, access expiry',11,'hebo',white)
 y=a+(375 if not cr else 315)
 p.get_pixmap(clip=(30,top,565,y-9),matrix=f.Matrix(3,3)).save('docs/a3/'+('CRD' if cr else 'ERD')+'.png')
page('02    RELATIONSHIPS','ERD  /  Viewer activity and access')
diagram(False)
para('Each session or rating belongs to exactly one viewer and one title. Both junction entities allow many viewers per title and many titles per viewer. N starts at zero. Counts below are launch averages, with no fixed maximum for activity.')
h('User and subscription    /    1 to 0 or 1')
para('Playback checks the plan by account ID on every start. There is no search by subscription and renewal changes the plan only monthly. Keep the current entitlement inside the user for an atomic access check. The billing provider retains invoice history.')
h('User and title    /    saved list')
para('Viewers load the list with their profile and change it independently only occasionally. No ranked query searches users by saved title. A viewer saves eight on average, while a title may have thousands of fans. Embed up to 30 unique references on the user side.')
page('02    RELATIONSHIPS','CRD  /  Four MongoDB collections')
diagram(True)
para('Red lines connect references. Each central document holds userId and titleId. A savedIds element points to titles._id. Braces indicate embedded objects and brackets indicate arrays.')
h('User to session    /    12 per account initially')
para('History loads separately by user and time. Progress changes every minute without a profile edit. The session count grows indefinitely, so store each session separately with userId.')
h('Title to session    /    60 per title initially')
para('Recent sessions need a title label every time. Playback queries use the session ID and progress changes far more than the catalogue. Reference titleId and copy the name at play time.')
h('User to rating    /    two per account on average')
para('The profile does not display votes. Users submit a score independently and a duplicate check needs both IDs. Store ratings separately with a user reference and a unique pair index.')
h('Title to rating    /    ten per title on average')
para('Details display the mean, while the refresh job reads votes by title. Votes arrive independently and popular titles can receive thousands. Reference the title and embed only a summary.')
def sample(n,s):
 Path('data/samples/'+n+'.json').write_text(json.dumps(json.loads(s),indent=2))
 code(s)
page('03    COLLECTIONS','Profiles and catalogue')
para('Samples use MongoDB Extended JSON. All listed fields are required unless marked optional. IDs are immutable strings with a collection prefix and digits. Dates use UTC.')
h('users    /    operations 01, 06, 08')
sample('users','''{
  "_id": "u104", "displayName": "Amina", "email": "amina@example.org",
  "plan": { "tier": "Standard",
            "until": { "$date": "2027-02-01T00:00:00Z" } },
  "savedIds": ["t208"]
}''')
para('_id: String u+digits. displayName: String 1-60 characters. email: lowercase String, valid address up to 254 characters. Optional plan: Object with tier (String Basic, Standard or Premium) and until (Date, exclusive expiry). Missing or expired plans deny playback.')
para('savedIds: Array of 0-30 unique title ID strings. Use a length guard and $addToSet in one update. Operations 01, 06 and 08 use the default _id index. A unique email index prevents duplicate signups. Renewals replace the plan, so no history array grows.')
h('titles    /    operations 02, 05, 07, 10')
sample('titles','''{
  "_id": "t208", "name": "Winter in Almaty", "kind": "film",
  "genre": "Drama", "year": 2025, "durationSec": 5940,
  "stats": { "count": 1, "mean": 4.0 }
}''')
para('_id: String t+digits. name: String 1-160 characters. kind: String film or episode. Each episode is independently playable. genre: one primary genre, String 1-40 characters. year: Int32 1888-2100. durationSec: Int32 1-86400.')
para('stats: Object with count (Int32, at least zero) and mean (Double 1-5, or null at zero votes). Store a rounded mean for display. The hourly job replaces both values together.')
para('Use _id for details, session creation and summary writes. For genre browsing, use {genre: 1, year: -1, _id: 1} to return newest titles first with stable ties. Votes stay outside this fixed-size summary. Media files never enter the document.')
page('03    COLLECTIONS','Progress and ratings')
h('watch_history    /    operations 03, 04, 05')
sample('watch_history','''{
  "_id": "s901", "userId": "u104", "titleId": "t208",
  "titleName": "Winter in Almaty", "positionSec": 960,
  "updatedAt": { "$date": "2026-12-20T18:16:00Z" }
}''')
para('_id: String s+digits, issued once per playback session. userId and titleId: String keys to users and titles. titleName: String 1-160 characters captured at start. positionSec: Int32 between zero and the title duration, checked by the player service. updatedAt: Date from a trusted session clock.')
para('Use _id for inserts and checkpoints. For recent sessions, {userId: 1, updatedAt: -1, _id: 1} supports a ten-row scan per user. A checkpoint updates that index, adding write cost.')
para('One document per session keeps size independent of viewing time. A 20-minute session produces 20 updates to one record. Even at 2.46 million sessions, profiles hold no playback arrays.')
h('ratings    /    operations 09, 10')
sample('ratings','''{
  "_id": "r507", "userId": "u104", "titleId": "t208",
  "stars": 4, "createdAt": { "$date": "2026-12-20T18:20:00Z" }
}''')
para('_id: String r+digits. userId and titleId: String references to existing records. stars: Int32 from 1 to 5. createdAt: Date at submission. The application checks references before writing.')
para('A unique {titleId: 1, userId: 1} index enforces one vote per pair and supports recounts by title. A full hourly reconciliation still reads all votes. At 44,000 ratings this is about 1.06 million vote reads per day. If this grows, recalculate only titles with changed votes.')
para('No voter array is stored on a title. Each new pair adds a fixed-size record. The service archives catalogue entries instead of deleting referenced IDs.')
page('04    PATTERNS','Two ways to reduce repeated reads')
h('Computed    /    show a title with its rating')
para('Before the change, operation 02 reads a title and aggregates every score for that title. The example has one vote. The same approach reads 10,000 votes on every visit to a hit film.')
code('''// Before: excerpts from titles and ratings
{ "_id": "t208", "name": "Winter in Almaty" }
{ "titleId": "t208", "userId": "u104", "stars": 4 }''')
code('''// After: title excerpt, with the source vote retained
{ "_id": "t208", "name": "Winter in Almaty",
  "stats": { "count": 1, "mean": 4.0 } }''')
para('Operation 10 groups votes by title every hour and writes the count and average together. A new five-star vote changes the next summary to 2 and 4.5. The 8,000 daily page reads use one document each. Viewers may see the old score until the refresh runs.')
para('A failed refresh leaves a stale summary. Monitor job completion and rerun the aggregation from ratings. Recomputing the result avoids incrementing a counter twice on retry.')
h('Extended Reference    /    list recent sessions')
para('Before the change, operation 04 needs catalogue data to label each session. The list displays only a name and a time, so copying a single field removes the join for that screen.')
code('''// Before: session excerpt
{ "_id": "s901", "titleId": "t208", "positionSec": 960 }''')
code('''// After: session excerpt
{ "_id": "s901", "titleId": "t208", "positionSec": 960,
  "titleName": "Winter in Almaty" }''')
para('Operation 05 copies the name at playback start. The viewer sees the original label even if editors rename a film. The detail page uses the current title. If the product later requires live names in history, fetch the ten titles in one batch instead.')
para('At 40 extra bytes per snapshot, 2,456,000 sessions cost about 98 MB in extra storage. This is included in the session estimate. The benefit is one indexed read for a list of ten sessions.')
queries=['''db.users.findOne(
  { _id: "u104", "plan.until": { $gt: ISODate("2026-12-20T18:00:00Z") } },
  { _id: 0, "plan.tier": 1 }
)''','''db.titles.findOne(
  { _id: "t208" },
  { _id: 0, name: 1, durationSec: 1, stats: 1 }
)''','''db.watch_history.updateOne(
  { _id: "s901", userId: "u104",
    updatedAt: { $lt: ISODate("2026-12-20T18:17:00Z") } },
  { $set: { positionSec: NumberInt(1020),
            updatedAt: ISODate("2026-12-20T18:17:00Z") } },
  { writeConcern: { w: "majority" } }
)''']
Path('queries.js').write_text(';\n\n'.join('printjson('+q+')' for q in queries)+';\n')
page('05    EVALUATION','Three queries against the samples')
h('01    Check access at the start of a session')
code(queries[0])
para('The sample returns Standard. The timestamp fixes the test at playback start. In production use current server time and the authenticated account ID. An expired or absent plan returns null.')
h('02    Open a detail page')
code(queries[1])
para('The detail card returns Winter in Almaty, 5,940 seconds and a mean of 4 from one vote. The plan and title reads each use one primary key and no join.')
h('03    Save the next checkpoint')
code(queries[2])
para('On a fresh sample, the position moves from 960 to 1,020 seconds. An older or repeated checkpoint matches zero documents. A later timestamp can still save a deliberate rewind.')
h('Why a mixed model fits')
para('In a normalized SQL design, separate plan and saved-title tables simplify billing history and foreign keys enforce valid links. Sessions and ratings remain separate in both models because they grow independently. MongoDB combines the bounded plan with the account and keeps only IDs for saved titles. The service must check references and tolerate stale labels and scores.')
para('We chose "a bit of both". Access stays current through a single account write, while scores can lag. If saved lists reach 100,000 items, move them to a separate collection with a unique user/title pair and paginate by saved time.')
h('AI usage')
para('The team selected the streaming topic and CineFlix name. OpenAI Codex proposed the workload, schema and examples and generated the diagrams, queries and report. This draft includes no further student revisions.')
out='A3_Tursynbekov_Anuar_SE-2505.pdf'
D.save(out,deflate=True)
sheet=f.open();s=sheet.new_page(width=1200,height=850)
for i,pg in enumerate(D):
 x=i%4*300;y=i//4*425;s.show_pdf_page((f.Rect(x,y,x+298,y+421)),D,i)
 print(i,max(b[3] for b in pg.get_text('blocks') if b[1]<784))
s.get_pixmap().save('../cine-check.png')


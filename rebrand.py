import re, shutil, glob, os
import xml.etree.ElementTree as ET
R='app/src/main/res'; A='{http://schemas.android.com/apk/res/android}'
ET.register_namespace('android',A[1:-1]); ET.register_namespace('app','http://schemas.android.com/apk/res-auto')
def rd(p): return open(p,encoding='utf-8').read()
def wr(p,s): open(p,'w',encoding='utf-8').write(s)

# Red and black theme (light mode uses the dark colors too)
night=dict(re.findall(r'<color name="(\w+)">([^<]+)</color>',rd(R+'/values-night/colors.xml')))
p=R+'/values/colors.xml'
wr(p,re.sub(r'<color name="(\w+)">([^<]+)</color>',lambda m:'<color name="%s">%s</color>'%(m[1],night.get(m[1],m[2])),rd(p)))
GREEN={'10B981':'E50914','059669':'B20710','34D399':'FF3B47','047857':'8B0000','1A3A2A':'3A0A0D'}
shutil.copy('likewise.png',R+'/drawable-nodpi/likewise_logo.png')
for p in glob.glob(R+'/**/*.xml',recursive=True)+glob.glob('app/src/main/java/**/*.*',recursive=True):
    s=o=rd(p)
    for g,r in GREEN.items(): s=re.sub('#([0-9A-Fa-f]{2})?'+g,lambda m:'#'+(m[1] or '')+r,s,flags=re.I)
    s=re.sub(r'R\.drawable\.ic_leaf_logo(_mono)?\b','R.drawable.likewise_logo',s)
    if '/values' in p: s=s.replace('LeviLauncher','LIKEWISE')
    if '/layout' in p:
        s=re.sub(r'<[^<>]*ic_leaf_logo[^<>]*>',lambda m:re.sub(r'\s(app:tint|android:tint|android:background)="[^"]*"','',m[0]),s)
        s=re.sub(r'@drawable/ic_leaf_logo(_mono)?\b','@drawable/likewise_logo',s).replace('"LeviLauncher"','"LIKEWISE"')
    if s!=o: wr(p,s)
for p in glob.glob(R+'/mipmap-anydpi-v26/ic_launcher*.xml'):
    wr(p,'<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@android:color/black"/><foreground><inset android:drawable="@drawable/likewise_logo" android:inset="17%"/></foreground></adaptive-icon>')

# Home screen: big play panel on the left, cards in a column on the right
p=R+'/layout/activity_main.xml'
tree=ET.parse(p); root=tree.getroot(); card,cards=list(root)
def put(e,**kw):
    for k,v in kw.items(): e.set(A+k,v)
    return e
root.tag='LinearLayout'; put(root,orientation='horizontal',baselineAligned='false')
put(card,layout_width='0dp',layout_height='match_parent',layout_weight='1.4')
head=list(card[0])[0]; title,*actions=list(head)
for e in list(head): head.remove(e)
put(head,orientation='vertical',gravity='center',layout_height='0dp',layout_weight='3')
head.append(put(ET.Element('ImageView'),layout_width='72dp',layout_height='72dp',src='@drawable/likewise_logo'))
put(title,layout_width='wrap_content',layout_weight='0',gravity='center'); head.append(title)
row=put(ET.Element('LinearLayout'),layout_width='wrap_content',layout_height='wrap_content',gravity='center',layout_marginTop='8dp')
row.extend(actions); head.append(row)
yt=(rd('yt.txt').strip().splitlines() if os.path.exists('yt.txt') else [])
if len(yt)>=2:
    text=('YouTube: '+yt[0].strip()+'\n'+yt[1].strip()).replace('\\','\\\\').replace("'","\\'").replace('"','\\"')
    if text[0] in '@?': text='\\'+text
    head.append(put(ET.Element('TextView'),layout_width='wrap_content',layout_height='wrap_content',layout_marginTop='8dp',
        gravity='center',text=text,textSize='12sp',textColor='@color/text_primary',textColorLink='#FF3B47',autoLink='web'))
root.remove(cards)
scroll=put(ET.SubElement(root,'ScrollView'),layout_width='0dp',layout_height='match_parent',layout_weight='1',layout_marginStart='10dp')
put(cards,layout_width='match_parent',layout_height='wrap_content',orientation='vertical',layout_marginTop='0dp',layout_weight='0')
for c in cards: put(c,layout_width='match_parent',layout_height='160dp',layout_weight='0',layout_marginStart='0dp',layout_marginEnd='0dp',layout_marginBottom='8dp')
scroll.append(cards)
tree.write(p,encoding='utf-8',xml_declaration=True)
print('Rebrand done')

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
    s=re.sub(r'0x([0-9A-Fa-f]{2})10B981',r'0x\1E50914',s,flags=re.I)
    if p.endswith('ModMenuButton.java'):
        # Show the logo button only in the pause (Esc) menu, in the top right corner
        assert '(!manager.isPauseMenuOnly() ||' in s
        s=s.replace('(!manager.isPauseMenuOnly() ||','(false ||')
        head,sep,tail=s.partition('buttonView.post(() -> {')
        for a in ('wmParams.x, wmParams.y','params.leftMargin, params.topMargin'):
            tail=tail.replace('buttonView, '+a+')','buttonView, activity.getWindow().getDecorView().getWidth(), 0)',1)
        s=head+sep+tail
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
put(head,orientation='vertical',gravity='center',layout_height='0dp',layout_weight='1')
for extra in list(card[0])[1:]: put(extra,visibility='gone')
put(card[0],paddingTop='6dp',paddingBottom='6dp')
for t in title.iter('TextView'):
    if t.get(A+'id')=='@+id/minecraft_title_text': put(t,textSize='22sp')
head.append(put(ET.Element('ImageView'),layout_width='48dp',layout_height='48dp',src='@drawable/likewise_logo'))
put(title,layout_width='wrap_content',layout_weight='0',gravity='center'); head.append(title)
row=put(ET.Element('LinearLayout'),layout_width='wrap_content',layout_height='wrap_content',gravity='center',layout_marginTop='4dp')
row.extend(actions); head.append(row)
yt=(rd('yt.txt').strip().splitlines() if os.path.exists('yt.txt') else [])
if len(yt)>=2:
    text=('YouTube: '+yt[0].strip()+'\n'+yt[1].strip()).replace('\\','\\\\').replace("'","\\'").replace('"','\\"')
    if text[0] in '@?': text='\\'+text
    head.append(put(ET.Element('TextView'),layout_width='wrap_content',layout_height='wrap_content',layout_marginTop='4dp',
        gravity='center',text=text,textSize='12sp',textColor='@color/text_primary',textColorLink='#FF3B47',autoLink='web'))
root.remove(cards)
scroll=put(ET.SubElement(root,'ScrollView'),layout_width='0dp',layout_height='match_parent',layout_weight='1',layout_marginStart='10dp')
put(cards,layout_width='match_parent',layout_height='wrap_content',orientation='vertical',layout_marginTop='0dp',layout_weight='0')
for c in cards: put(c,layout_width='match_parent',layout_height='160dp',layout_weight='0',layout_marginStart='0dp',layout_marginEnd='0dp',layout_marginBottom='8dp')
scroll.append(cards)
tree.write(p,encoding='utf-8',xml_declaration=True)
print('Rebrand done')

# Feature screen: square tiles in a grid, like Feather
def btn(i,src,label):
    return ('<ImageButton android:id="@+id/mod_card_%s" android:layout_width="34dp" android:layout_height="30dp" android:padding="6dp" '
            'android:scaleType="fitCenter" android:src="@drawable/%s" android:contentDescription="@string/%s"/>')%(i,src,label)
def text(i,extra):
    return '<TextView android:id="@+id/mod_card_%s" %s/>'%(i,extra)
gone='android:layout_width="0dp" android:layout_height="0dp" android:visibility="gone"'
wr(R+'/layout/item_mod_menu_card.xml',
 '<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android" android:layout_width="match_parent" android:layout_height="140dp" '
 'android:layout_margin="4dp" android:orientation="vertical" android:gravity="center_horizontal" android:padding="4dp" android:clickable="true" android:focusable="true">'
 '<LinearLayout android:layout_width="match_parent" android:layout_height="30dp" android:gravity="center">'
 +btn('favorite','ic_modmenu_star','mod_menu_favorite')+'<View android:layout_width="0dp" android:layout_height="1dp" android:layout_weight="1"/>'
 +btn('config','ic_modmenu_settings','settings')+'</LinearLayout>'
 '<ImageView android:id="@+id/mod_card_icon" android:layout_width="36dp" android:layout_height="36dp" android:importantForAccessibility="no"/>'
 +text('name','android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1" android:gravity="center" android:maxLines="2" android:ellipsize="end" android:textSize="12sp"')+
 '<org.levimc.launcher.core.mods.inbuilt.overlay.ModMenuToggle android:id="@+id/mod_card_toggle" android:layout_width="46dp" android:layout_height="30dp" android:saveEnabled="false"/>'
 +text('description',gone)+text('group',gone)+text('status',gone)+'</LinearLayout>')
p='app/src/main/java/org/levimc/launcher/core/mods/inbuilt/overlay/ModMenuGeometry.java'
s=rd(p); assert 'density * 254f)), 1, 4)' in s
wr(p,s.replace('density * 254f)), 1, 4)','density * 125f)), 2, 6)'))
print('Tiles done')

# Hide the news bell and the authors card; new About text (keeps the required credit)
def hide(p,wanted):
    t=ET.parse(p); found=[e for e in t.getroot().iter() if e.get(A+'id')=='@+id/'+wanted]
    assert found, wanted+' not found'
    for e in found: e.set(A+'visibility','gone')
    t.write(p,encoding='utf-8',xml_declaration=True)
hide(R+'/layout/shell_account_cluster.xml','nav_news_container')
hide(R+'/layout/activity_about.xml','about_people_column')
about=('<string name="copyright">LIKEWISE is inspired by LeviLauncher\\\'s source code.\\n'
       'Modified from LeviLauncher \u00a9 2024\u20132026 LeviMC (Apache 2.0).</string>')
for p in glob.glob(R+'/values*/strings.xml'):
    wr(p,re.sub(r'<string name="copyright"[^>]*>.*?</string>',lambda m:about,rd(p),flags=re.S))
print('Cleanup done')

J='app/src/main/java/org/levimc/launcher/'
def patch(p,a,b):
    s=rd(p); assert s.count(a)==1,(p,a); wr(p,s.replace(a,b))

# Keep checking for the pause menu, so the logo shows and hides while playing
p=J+'core/mods/inbuilt/overlay/ModMenuButton.java'
a='    private void applyRuntimeVisibility() {\n'
patch(p,a,'''    private final Runnable pausePoll = new Runnable() {
        @Override public void run() {
            if (buttonView == null) return;
            boolean visible = !ExternalModBridge.isFloatingModMenuButtonHidden()
                    && PreloaderInput.isPauseMenuOpen() && PreloaderInput.isShowingMenu();
            buttonView.setVisibility(visible ? View.VISIBLE : View.GONE);
            handler.postDelayed(this, 250);
        }
    };

'''+a+'''        handler.removeCallbacks(pausePoll);
        handler.postDelayed(pausePoll, 250);
''')

# Tap the hotbar to pick a slot while Pojav Controls are on
p='pojav_controls/src/main/java/org/levimc/pojavcontrols/PojavControlOverlay.java'
a='                int mode = !menuMode ? PointerGesture.GAME'
patch(p,a,'''                float dp = getResources().getDisplayMetrics().density;
                float left = getWidth() / 2f - 135 * dp;
                float tapX = event.getX(index);
                if (!menuMode && event.getY(index) >= getHeight() - 38 * dp
                        && tapX >= left && tapX < left + 270 * dp) {
                    int key = '1' + Math.min(8, (int) ((tapX - left) / (30 * dp)));
                    host.pojavSendKey(key, true);
                    host.pojavSendKey(key, false);
                    return true;
                }
'''+a)
print('Pause logo and hotbar done')

# Swipeable: sliding from one button to another presses the next one
p='pojav_controls/src/main/java/org/levimc/pojavcontrols/PojavControlOverlay.java'
patch(p,'        private boolean virtualMouseActive;\n','''        private boolean virtualMouseActive;
        private RuntimeButton swiped;

        private void swipeTo(float x, float y) {
            RuntimeButton target = null;
            android.view.ViewGroup parent = (android.view.ViewGroup) getParent();
            for (int i = parent.getChildCount() - 1; i >= 0 && target == null; i--) {
                View child = parent.getChildAt(i);
                if (child != this && child instanceof RuntimeButton && child.isShown()
                        && ((RuntimeButton) child).data.isSwipeable && !((RuntimeButton) child).data.isToggle
                        && x >= child.getX() && x < child.getX() + child.getWidth()
                        && y >= child.getY() && y < child.getY() + child.getHeight()) {
                    target = (RuntimeButton) child;
                }
            }
            if (target == swiped) return;
            endSwipe();
            swiped = target;
            if (swiped != null) swiped.press(true);
        }

        private void endSwipe() {
            if (swiped != null) swiped.press(false);
            swiped = null;
        }
''')
patch(p,'                outside = nowOutside;\n','''                outside = nowOutside;
                if (data.isSwipeable) swipeTo(getX() + event.getX(index), getY() + event.getY(index));
''')
patch(p,'                activePointer = -1;\n                if (rawPassThrough) sendMousePassThrough(event);\n                if (data.isToggle','                activePointer = -1;\n                endSwipe();\n                if (rawPassThrough) sendMousePassThrough(event);\n                if (data.isToggle')
patch(p,'        void release() {\n            cancelMacro();\n','        void release() {\n            endSwipe();\n            cancelMacro();\n')
patch(p,'                activePointer = -1;\n                if (rawPassThrough) sendMousePassThrough(event);\n                if (!data.isToggle','                activePointer = -1;\n                endSwipe();\n                if (rawPassThrough) sendMousePassThrough(event);\n                if (!data.isToggle')
print('Swipe done')

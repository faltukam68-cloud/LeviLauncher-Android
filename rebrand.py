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

# Sign every build with the same key, so a new APK updates the old one
import base64
open('likewise.keystore','wb').write(base64.b64decode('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'))
with open('app/build.gradle','a') as f:
    f.write('''
android.signingConfigs.debug {
    storeFile rootProject.file('likewise.keystore')
    storePassword 'android'
    keyAlias 'androiddebugkey'
    keyPassword 'android'
}
''')
print('Signing done')

# Holding a macro keeps its last mouse button down; click/crystal buttons repeat it like Java
p='pojav_controls/src/main/java/org/levimc/pojavcontrols/PojavControlOverlay.java'
patch(p,'            if (isMacro()) {\n','''            fingerDown = down;
            removeCallbacks(repeat);
            String label = String.valueOf(data.name).toLowerCase(java.util.Locale.ROOT);
            if (down && !data.isToggle && (label.contains("click") || label.contains("crystal"))) {
                for (int code : data.keycodes) {
                    if (code == -4) postDelayed(repeat, data.keycodes.length * 80L + 200L);
                }
            }
            if (!down && held != 0) {
                sendCode(held, false);
                held = 0;
            }
            if (isMacro()) {
''')
patch(p,'        private void startMacro() {\n','''        private boolean fingerDown;
        private int held;
        private final Runnable repeatPress = () -> {
            if (fingerDown) sendCode(-4, true);
        };
        private final Runnable repeat = new Runnable() {
            @Override public void run() {
                if (!fingerDown) return;
                sendCode(-4, false);
                postDelayed(repeatPress, 80L);
                postDelayed(this, 200L);
            }
        };

        private void startMacro() {
''')
patch(p,'''                final int code = data.keycodes[i];
''','''                final int code = data.keycodes[i];
                int next = i + 1;
                while (next < data.keycodes.length && data.keycodes[next] == 0) next++;
                final boolean holdLast = next == data.keycodes.length && (code == -3 || code == -4);
''')
patch(p,'''                    sendCode(code, true);
                    sendCode(code, false);
''','''                    sendCode(code, true);
                    if (holdLast && fingerDown) held = code;
                    else sendCode(code, false);
''')
patch(p,'        private void cancelMacro() {\n','''        private void cancelMacro() {
            removeCallbacks(repeatPress);
            if (held != 0) sendCode(held, false);
            held = 0;
''')
print('Hold done')

# Match Mojo: combos all at once, swipe releases the first button, joystick, margin, px(), scroll
V='pojav_controls/src/main/java/org/levimc/pojavcontrols/'
p=V+'PojavControlOverlay.java'
patch(p,'if (data.keycodes.length < 2) return false;','if (data.keycodes.length < 5) return false; // Mojo: no delayed combos')
patch(p,'data.keycodes[down ? i : count - 1 - i]','data.keycodes[i]')
patch(p,'            if (target == swiped) return;\n','''            boolean inside = x >= getX() && x < getX() + getWidth()
                    && y >= getY() && y < getY() + getHeight();
            if (!data.isToggle && pressed != inside) press(inside);
            if (target == swiped) return;
''')
patch(p,'SPECIALBTN_SCROLLUP && down)','SPECIALBTN_SCROLLUP && !down)')
patch(p,'SPECIALBTN_SCROLLDOWN && down)','SPECIALBTN_SCROLLDOWN && !down)')
patch(p,'strength < 0.28f','strength < 0.35f')
patch(p,'data.forwardLock && strength > 0.9f && direction == 3','data.forwardLock && direction == 3\n                    && distance > max + 60 * getResources().getDisplayMetrics().density')
patch(p,'values.put("margin", 8f * density);','values.put("margin", 2f * density);')
patch(V+'ExpressionEvaluator.java','        try {\n','''        Float margin = variables.get("margin");
        if (margin != null) {
            java.util.regex.Matcher px = java.util.regex.Pattern.compile("px\\\\(\\\\s*([0-9.]+)\\\\s*\\\\)").matcher(expanded);
            StringBuffer out = new StringBuffer();
            while (px.find()) px.appendReplacement(out, Float.toString(Float.parseFloat(px.group(1)) * margin / 2f));
            px.appendTail(out);
            expanded = out.toString();
        }
        try {
''')
print('Mojo match done')

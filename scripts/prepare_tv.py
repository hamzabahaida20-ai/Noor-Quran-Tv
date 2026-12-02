from pathlib import Path
import xml.etree.ElementTree as ET

manifest = Path('android/app/src/main/AndroidManifest.xml')
if not manifest.exists():
    raise SystemExit('AndroidManifest.xml not found; run npx cap add android first')
ET.register_namespace('android', 'http://schemas.android.com/apk/res/android')
A = '{http://schemas.android.com/apk/res/android}'
tree = ET.parse(manifest)
root = tree.getroot()

# TV devices do not necessarily have a touchscreen; do not require one.
for name, required in [('android.software.leanback', 'false'), ('android.hardware.touchscreen', 'false')]:
    found = any(x.get(A+'name') == name for x in root.findall('uses-feature'))
    if not found:
        ET.SubElement(root, 'uses-feature', {A+'name': name, A+'required': required})

# Add the Android TV launcher category to the existing MAIN/LAUNCHER filter.
app = root.find('application')
if app is None:
    raise SystemExit('application element missing from AndroidManifest.xml')
for activity in app.findall('activity'):
    for intent in activity.findall('intent-filter'):
        actions = [x.get(A+'name') for x in intent.findall('action')]
        cats = [x.get(A+'name') for x in intent.findall('category')]
        if 'android.intent.action.MAIN' in actions and 'android.intent.category.LAUNCHER' in cats:
            if 'android.intent.category.LEANBACK_LAUNCHER' not in cats:
                ET.SubElement(intent, 'category', {A+'name': 'android.intent.category.LEANBACK_LAUNCHER'})
            break

# Location is requested by the existing HTML app; keep the permission optional at runtime.
for perm in ['android.permission.ACCESS_FINE_LOCATION', 'android.permission.ACCESS_COARSE_LOCATION']:
    if not any(x.get(A+'name') == perm for x in root.findall('uses-permission')):
        ET.SubElement(root, 'uses-permission', {A+'name': perm})

tree.write(manifest, encoding='utf-8', xml_declaration=True)
print('Android TV manifest configured.')

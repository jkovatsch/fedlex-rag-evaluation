"""Check subdivision elements in Fedlex AKN."""
import xml.etree.ElementTree as ET
import glob
import os

# Resolve relative to script location -> project root
_script_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.abspath(os.path.join(_script_dir, '..', '..', '..'))
xml_dir = os.path.join(_project_root, 'data', 'xml')
ns = '{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}'

def strip_ns(t):
    return t.split('}')[-1] if '}' in t else t

def show(e, d=0, mx=3):
    t = strip_ns(e.tag)
    eid = e.get('eId', '')
    txt = (e.text or '').strip()[:40]
    line = f"{'  '*d}<{t}>"
    if eid: line += f" eId={eid}"
    if txt: line += f' "{txt}"'
    print(line)
    if d < mx:
        for c in e:
            show(c, d+1, mx)

# Find CC file with subdivision
for f in sorted(glob.glob(os.path.join(xml_dir, 'cc', '*.xml'))):
    tree = ET.parse(f)
    root = tree.getroot()
    subdivs = list(root.iter(ns + 'subdivision'))
    if subdivs:
        print(f'File: {os.path.basename(f)[:70]} ({len(subdivs)} subdivisions)')
        show(subdivs[0], mx=3)
        if len(subdivs) > 1:
            print('\nSecond subdivision:')
            show(subdivs[1], mx=3)
        break

# Check what's INSIDE subdivisions - do they contain articles or text?
print('\n\n=== SUBDIVISION CHILDREN ANALYSIS ===')
child_tags = {}
for coll in ['cc', 'oc', 'fga']:
    for f in sorted(glob.glob(os.path.join(xml_dir, coll, '*.xml'))):
        tree = ET.parse(f)
        root = tree.getroot()
        for subdiv in root.iter(ns + 'subdivision'):
            for child in subdiv:
                tag = strip_ns(child.tag)
                child_tags[tag] = child_tags.get(tag, 0) + 1

print('Children of <subdivision> elements:')
for tag, count in sorted(child_tags.items(), key=lambda x: -x[1]):
    print(f'  {tag}: {count}')

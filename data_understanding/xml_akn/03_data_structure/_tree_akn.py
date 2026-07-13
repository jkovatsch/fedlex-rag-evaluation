"""Print tree structure of sample Fedlex AKN files."""
import xml.etree.ElementTree as ET
import glob
import os
import sys

def strip_ns(tag):
    return tag.split('}')[-1] if '}' in tag else tag

def print_tree(elem, depth=0, max_depth=5):
    tag = strip_ns(elem.tag)
    attrs = dict(elem.attrib)
    eid = attrs.get('eId', '')
    text = (elem.text or '').strip()[:60]
    if depth <= max_depth:
        info = f"{'  '*depth}<{tag}>"
        if eid:
            info += f" eId={eid}"
        if text:
            info += f' "{text}"'
        print(info)
        for child in elem:
            print_tree(child, depth+1, max_depth)

base = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(base, '..', '..', '..'))
xml_dir = os.path.join(project_root, 'data', 'xml')

# 1. CC file with articles
print("=" * 70)
print("CC FILE WITH ARTICLES (old law)")
print("=" * 70)
f = os.path.join(xml_dir, 'cc', 'eli_cc_10_366_324_366_18871019_de_xml_fedlex-data-admin-ch-eli-cc-10-366_324_366-18871019-de-xml-2.xml')
tree = ET.parse(f)
for child in tree.getroot():
    print_tree(child, max_depth=5)

# 2. CC file with levels
print("\n" + "=" * 70)
print("CC FILE WITH LEVELS")  
print("=" * 70)
# Find a CC file that uses level elements
cc_files = sorted(glob.glob(os.path.join(xml_dir, 'cc', '*.xml')))
for f in cc_files[100:200]:
    tree = ET.parse(f)
    root = tree.getroot()
    has_level = False
    for elem in root.iter():
        if strip_ns(elem.tag) == 'level':
            has_level = True
            break
    if has_level:
        print(f"\nFile: {os.path.basename(f)[:70]}")
        for child in root:
            print_tree(child, max_depth=5)
        break

# 3. OC file with level elements
print("\n" + "=" * 70)
print("OC FILE WITH LEVELS")
print("=" * 70)
oc_files = sorted(glob.glob(os.path.join(xml_dir, 'oc', '*.xml')))
for f in oc_files[:50]:
    tree = ET.parse(f)
    root = tree.getroot()
    has_level = False
    for elem in root.iter():
        if strip_ns(elem.tag) == 'level':
            has_level = True
            break
    if has_level:
        print(f"\nFile: {os.path.basename(f)[:70]}")
        for child in root:
            print_tree(child, max_depth=5)
        break

# 4. FGA preface-only
print("\n" + "=" * 70)
print("FGA PREFACE-ONLY FILE")
print("=" * 70)
f = os.path.join(xml_dir, 'fga', 'eli_fga_2022_1262_de_xml_fedlex-data-admin-ch-eli-fga-2022-1262-de-xml.xml')
tree = ET.parse(f)
for child in tree.getroot():
    print_tree(child, max_depth=5)

# 5. File with components/attachments
print("\n" + "=" * 70)
print("CC FILE WITH COMPONENTS")
print("=" * 70)
for f in cc_files[:200]:
    tree = ET.parse(f)
    root = tree.getroot()
    has_components = False
    for child in root:  # act element
        for child2 in child:
            if strip_ns(child2.tag) == 'components':
                has_components = True
                break
    if has_components:
        # Check it has some content
        count = 0
        for elem in root.iter():
            if strip_ns(elem.tag) == 'article':
                count += 1
        if count > 3:
            print(f"\nFile: {os.path.basename(f)[:70]}")
            for child in root:
                print_tree(child, max_depth=4)
            break

"""Analyze specific Fedlex AKN patterns: level, components, FGA."""
import xml.etree.ElementTree as ET
import glob
import os

def strip_ns(tag):
    return tag.split('}')[-1] if '}' in tag else tag

def print_tree(elem, depth=0, max_depth=4):
    tag = strip_ns(elem.tag)
    attrs = dict(elem.attrib)
    eid = attrs.get('eId', '')
    name = attrs.get('name', '')
    text = (elem.text or '').strip()[:50]
    info = f"{'  '*depth}<{tag}>"
    if eid:
        info += f" eId={eid}"
    if name:
        info += f" name={name}"
    if text:
        info += f' "{text}"'
    print(info)
    if depth < max_depth:
        for child in elem:
            print_tree(child, depth+1, max_depth)

base = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(base, '..', '..', '..'))
xml_dir = os.path.join(project_root, 'data', 'xml')

# 1. Find a CC file with LEVEL elements and show its body structure
print("=" * 70)
print("PATTERN: CC FILE WITH <level> ELEMENTS")
print("=" * 70)
cc_files = sorted(glob.glob(os.path.join(xml_dir, 'cc', '*.xml')))
for f in cc_files:
    tree = ET.parse(f)
    root = tree.getroot()
    level_count = 0
    for elem in root.iter():
        if strip_ns(elem.tag) == 'level':
            level_count += 1
    if 3 <= level_count <= 15:
        print(f"File: {os.path.basename(f)[:70]} (levels={level_count})")
        # Find body and print it
        for child in root:
            for child2 in child:
                if strip_ns(child2.tag) == 'body':
                    print_tree(child2, max_depth=4)
        break

# 2. Find a CC file with section > article hierarchy
print("\n" + "=" * 70)
print("PATTERN: CC FILE WITH chapter > section > article HIERARCHY")
print("=" * 70)
for f in cc_files:
    tree = ET.parse(f)
    root = tree.getroot()
    has_chapter = has_section = has_article = False
    for elem in root.iter():
        tag = strip_ns(elem.tag)
        if tag == 'chapter': has_chapter = True
        if tag == 'section': has_section = True
        if tag == 'article': has_article = True
    if has_chapter and has_section and has_article:
        chap_count = sum(1 for e in root.iter() if strip_ns(e.tag) == 'chapter')
        if chap_count <= 5:
            print(f"File: {os.path.basename(f)[:70]}")
            for child in root:
                for child2 in child:
                    if strip_ns(child2.tag) == 'body':
                        print_tree(child2, max_depth=4)
            break

# 3. OC file with levels
print("\n" + "=" * 70)
print("PATTERN: OC FILE WITH <level> ELEMENTS")
print("=" * 70)
oc_files = sorted(glob.glob(os.path.join(xml_dir, 'oc', '*.xml')))
for f in oc_files:
    tree = ET.parse(f)
    root = tree.getroot()
    level_count = sum(1 for e in root.iter() if strip_ns(e.tag) == 'level')
    if 2 <= level_count <= 10:
        print(f"File: {os.path.basename(f)[:70]} (levels={level_count})")
        for child in root:
            for child2 in child:
                if strip_ns(child2.tag) in ('body', 'mainBody'):
                    print_tree(child2, max_depth=4)
        break

# 4. FGA file with body content
print("\n" + "=" * 70)
print("PATTERN: FGA FILE WITH <body> + <level>")
print("=" * 70)
fga_files = sorted(glob.glob(os.path.join(xml_dir, 'fga', '*.xml')))
for f in fga_files:
    tree = ET.parse(f)
    root = tree.getroot()
    has_body = any(strip_ns(e.tag) in ('body', 'mainBody') for child in root for e in child)
    level_count = sum(1 for e in root.iter() if strip_ns(e.tag) == 'level')
    if has_body and 3 <= level_count <= 10:
        print(f"File: {os.path.basename(f)[:70]} (levels={level_count})")
        for child in root:
            for child2 in child:
                if strip_ns(child2.tag) in ('body', 'mainBody'):
                    print_tree(child2, max_depth=4)
        break

# 5. FGA preface-only (show preface content)
print("\n" + "=" * 70)
print("PATTERN: FGA PREFACE-ONLY FILE")
print("=" * 70)
for f in fga_files:
    tree = ET.parse(f)
    root = tree.getroot()
    # Check it's preface-only
    children = []
    for child in root:
        for child2 in child:
            children.append(strip_ns(child2.tag))
    if 'body' not in children and 'preface' in children:
        # Get text length
        all_text = ''.join(root.itertext())
        if 200 < len(all_text) < 2000:
            print(f"File: {os.path.basename(f)[:70]} (text_len={len(all_text)})")
            for child in root:
                for child2 in child:
                    if strip_ns(child2.tag) == 'preface':
                        print_tree(child2, max_depth=3)
            break

# 6. CC file with components
print("\n" + "=" * 70)
print("PATTERN: CC FILE WITH <components> (attachments)")
print("=" * 70)
for f in cc_files:
    tree = ET.parse(f)
    root = tree.getroot()
    has_components = False
    comp_elem = None
    for child in root:
        for child2 in child:
            if strip_ns(child2.tag) == 'components':
                has_components = True
                comp_elem = child2
    if has_components and comp_elem is not None:
        comp_children = list(comp_elem)
        if 2 <= len(comp_children) <= 5:
            print(f"File: {os.path.basename(f)[:70]} ({len(comp_children)} components)")
            print_tree(comp_elem, max_depth=3)
            break

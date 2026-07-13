"""Analyze AKN document types and structure across Fedlex XML files."""
import xml.etree.ElementTree as ET
import os
import glob
from collections import Counter

NS = 'http://docs.oasis-open.org/legaldocml/ns/akn/3.0'

def strip_ns(tag):
    return tag.split('}')[-1] if '}' in tag else tag

HIER_TAGS = {
    'article', 'section', 'chapter', 'title', 'part', 'book',
    'paragraph', 'level', 'hcontainer', 'subsection', 'clause',
    'point', 'indent', 'alinea', 'division', 'subdivision',
    'subparagraph', 'subchapter', 'subpart', 'subtitle', 'tome',
    'rule', 'subrule', 'subclause', 'sublist', 'transitional',
    'proviso', 'blockContainer', 'tblock', 'container', 'list',
    'recital', 'citations', 'formula'
}

def analyze_file(path):
    tree = ET.parse(path)
    root = tree.getroot()
    
    # Find document type element (child of akomaNtoso)
    doc_elem = None
    for child in root:
        tag = strip_ns(child.tag)
        if tag not in ('meta',):
            doc_elem = child
            break
    
    if doc_elem is None:
        return None
    
    doc_type = strip_ns(doc_elem.tag)
    
    # Find top-level children of the document element
    top_children = []
    for child in doc_elem:
        top_children.append(strip_ns(child.tag))
    
    # Find all hierarchy elements used
    hier_elements = Counter()
    for elem in doc_elem.iter():
        tag = strip_ns(elem.tag)
        if tag in HIER_TAGS:
            hier_elements[tag] += 1
    
    return {
        'doc_type': doc_type,
        'top_children': top_children,
        'hier_elements': dict(hier_elements)
    }

def main():
    base = os.path.dirname(os.path.abspath(__file__))
    # Go up 3 levels: 01_data_overview -> xml_akn -> data_understanding -> project root
    project_root = os.path.abspath(os.path.join(base, '..', '..', '..'))
    xml_dir = os.path.join(project_root, 'data', 'xml')
    
    for collection in ['cc', 'oc', 'fga']:
        print(f"\n{'='*60}")
        print(f"  {collection.upper()} FILES")
        print(f"{'='*60}")
        
        files = sorted(glob.glob(os.path.join(xml_dir, collection, '*.xml')))
        
        # Count document types
        doc_type_counter = Counter()
        top_structure_counter = Counter()
        hier_counter = Counter()
        total = 0
        
        for f in files:
            try:
                result = analyze_file(f)
                if result:
                    total += 1
                    doc_type_counter[result['doc_type']] += 1
                    top_str = ' > '.join(result['top_children'])
                    top_structure_counter[top_str] += 1
                    for elem, count in result['hier_elements'].items():
                        hier_counter[elem] += count
            except Exception as e:
                pass
        
        print(f"\nTotal files: {total}")
        
        print(f"\nDocument types:")
        for dt, count in doc_type_counter.most_common():
            print(f"  {dt}: {count} ({100*count/total:.1f}%)")
        
        print(f"\nTop-level structure patterns (top 10):")
        for struct, count in top_structure_counter.most_common(10):
            print(f"  [{struct}]: {count}")
        
        print(f"\nHierarchy elements used:")
        for elem, count in hier_counter.most_common():
            print(f"  {elem}: {count}")
        
        # Show 3 detailed examples
        print(f"\n--- Detailed examples ---")
        sample_files = files[:3] if len(files) >= 3 else files
        for f in sample_files:
            try:
                result = analyze_file(f)
                if result:
                    fn = os.path.basename(f)[:70]
                    print(f"\n  {fn}")
                    print(f"    type: {result['doc_type']}")
                    print(f"    structure: [{' > '.join(result['top_children'])}]")
                    print(f"    hierarchy: {result['hier_elements']}")
            except:
                pass

if __name__ == '__main__':
    main()

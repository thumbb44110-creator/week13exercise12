import json

src = r'D:\114\remote_sensing\windsurf_project\week13\week13_exercise\Week13-Student.ipynb'
with open(src, 'r', encoding='utf-8') as f:
    nb = json.load(f)

for cell in nb['cells']:
    cid = cell.get('id', 'N/A')
    if cid in ['923c715c', '6499001f', 'f3579972', 'aa4b40ad']:
        old_src = cell['source']
        if isinstance(old_src, list):
            combined = ''.join(old_src)
            # Strip all newlines to see the actual text
            flat = combined.replace('\n', '')
            print(f'=== Cell {cid} ({cell["cell_type"]}) ===')
            print(f'Original fragments: {len(old_src)}')
            print(f'Text length (no newlines): {len(flat)}')
            print(f'First 500 chars: {flat[:500]}')
            print()

import json

src = r'D:\114\remote_sensing\windsurf_project\week13\week13_exercise\Week13-Student.ipynb'
with open(src, 'r', encoding='utf-8') as f:
    nb = json.load(f)

out = open(r'D:\114\remote_sensing\windsurf_project\week13\week13_exercise\s10_reconstructed.txt', 'w', encoding='utf-8')

for cell in nb['cells']:
    cid = cell.get('id', 'N/A')
    if cid in ['923c715c', '6499001f', 'f3579972', 'aa4b40ad']:
        old_src = cell['source']
        if isinstance(old_src, list):
            combined = ''.join(old_src)
            flat = combined.replace('\n', '')
            out.write(f'=== Cell {cid} ({cell["cell_type"]}) ===\n')
            out.write(f'Original fragments: {len(old_src)}\n')
            out.write(f'Text length (no newlines): {len(flat)}\n')
            out.write(f'Full text:\n{flat}\n')
            out.write('\n' + '='*60 + '\n\n')

out.close()
print('Done. See s10_reconstructed.txt')

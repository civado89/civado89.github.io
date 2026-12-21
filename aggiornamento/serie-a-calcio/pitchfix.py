import sys
REPL = [
 ('const l=(5+(1000-x)/1000*90).toFixed(1)', 'const l=Math.min(91,Math.max(9,50+(500-x)/1000*117)).toFixed(1)'),
 ('.pitch{position:relative;width:100%;max-width:420px;margin:0 auto;aspect-ratio:420/540;', '.pitch{position:relative;width:100%;max-width:600px;margin:0 auto;aspect-ratio:600/560;'),
 ('.fwrap{display:grid;grid-template-columns:minmax(0,420px) minmax(0,1fr);', '.fwrap{display:grid;grid-template-columns:minmax(0,600px) minmax(0,1fr);'),
 ('.tok{position:absolute;transform:translate(-50%,-17px);display:flex;flex-direction:column;align-items:center;width:min(96px,17.5%);', '.tok{position:absolute;transform:translate(-50%,-17px);display:flex;flex-direction:column;align-items:center;width:max-content;max-width:150px;'),
 ('.tok .tn{margin-top:3px;font-weight:800;font-size:12.5px;line-height:1.15;text-shadow:0 1px 3px rgba(0,0,0,.75);max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}', '.tok .tn{margin-top:3px;font-weight:800;font-size:12.5px;line-height:1.15;text-shadow:0 1px 3px rgba(0,0,0,.75);white-space:nowrap;text-align:center}'),
 ('@media(max-width:480px){.tok{transform:translate(-50%,-14px)}.tok .sh{width:28px;height:28px;font-size:11.5px}.tok .tn{font-size:10px}}', '@media(max-width:480px){.tok{transform:translate(-50%,-14px);max-width:21%}.tok .sh{width:28px;height:28px;font-size:11.5px}.tok .tn{font-size:10px;white-space:normal;overflow-wrap:anywhere}}'),
]
def fix(s):
    for a, b in REPL:
        if a not in s: raise SystemExit('manca: ' + a[:60])
        s = s.replace(a, b)
    return s
if __name__ == '__main__':
    for p in sys.argv[1:]:
        s = open(p, encoding='utf-8').read(); open(p, 'w', encoding='utf-8').write(fix(s)); print('ok', p)

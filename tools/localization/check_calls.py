from pathlib import Path
import json,struct,re
root=Path('game/Assets')
data=json.loads(Path('tools/localization/race_calls.json').read_text(encoding='utf8'))
names=re.search(r'enum Cue \{ (.+?) \}',(root/'Scripts/RaceCalls.cs').read_text())[1].split(', ')
assert names[1:]==list(data)
code=(root/'Scripts/RaceCaptions.cs').read_text()
guids=set()
for i,(cue,columns) in enumerate(data.items()):
    assert '"'+columns[0]+'"' in code
    for j,prefix in enumerate(['kn','tcy'],1):
        assert not any(c in columns[j] for c in ['\ufffd','\u200c','\u25cc'])
        path=root/f'Resources/Localization/Calls/{prefix}-{cue}.png'
        w,h=struct.unpack('>II',path.read_bytes()[16:24])
        assert 100<=w<=800 and 50<=h<=90
        guids.add(path.with_suffix('.png.meta').read_text().splitlines()[1])
assert len(guids)==24
print('PASS 12 complete cue sets, 24 shaped labels and distinct asset IDs')

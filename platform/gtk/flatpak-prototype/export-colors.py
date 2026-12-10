from pathlib import Path
import sys,time,os,re
source,target=map(Path,sys.argv[1:])
previous=None
while True:
    try:
        contents=source.read_bytes()
        # Yalnız KDE'nin ürettiği renk tanımları dışarı aktarılır.
        if contents and all(re.fullmatch(rb'@define-color [A-Za-z_][A-Za-z0-9_]* #[0-9a-fA-F]{6};', line) for line in contents.splitlines()):
            if contents!=previous:
                temporary=target.with_suffix('.new')
                temporary.write_bytes(contents)
                temporary.chmod(0o600)
                os.replace(temporary,target)
                previous=contents
    except FileNotFoundError:
        pass
    time.sleep(.1)

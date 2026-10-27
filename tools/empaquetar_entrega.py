"""Prepara un ZIP reproducible para la exposición universitaria."""
import hashlib
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    files=[]
    for filename in ['app.py','requirements.txt','.gitignore','README.md']:
        files.append(ROOT/filename)
    for directory in ['balance','database','templates','static','docs','output/pdf']:
        files.extend(p for p in (ROOT/directory).rglob('*') if p.is_file())
    files=[p for p in files if not any(part in {'__pycache__','node_modules'} for part in p.parts)
           and p.name not in {'.secret_key','.DS_Store'} and p.suffix not in {'.pyc','.log'}]
    out=ROOT/'entrega'/'Balance_modular_defensa.zip'
    out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        for p in sorted(set(files)):
            archive.write(p,p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(out) as archive:
        assert archive.testzip() is None
        assert 'output/pdf/Manual_de_usuario_Balance.pdf' in archive.namelist()
    print(f'Preparado: {out}')

if __name__=='__main__':
    main()

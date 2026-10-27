"""Paquete de código y documentación, sin datos ni claves locales."""
import hashlib
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parent


def main():
    files=[]
    for pattern in ['*.py','*.cjs','*.md']:
        files.extend(ROOT.glob(pattern))
    files.extend(ROOT/name for name in ['.gitignore','requirements.txt','Database_MariaDB_XAMPP.sql','migracion_fase2.sql','migracion_defensa.sql'])
    for directory in ['templates','static','docs/capturas','output/pdf']:
        files.extend(p for p in (ROOT/directory).rglob('*') if p.is_file())
    files=sorted(set(files))
    target=ROOT/'entrega'/'Balance_defensa_2026-10-27.zip'
    target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        for source in files:
            relative=source.relative_to(ROOT)
            assert not any(part in {'.venv','backups','archivos-locales','tmp','__pycache__'} for part in relative.parts)
            assert source.name not in {'.secret_key','.env'} and source.suffix!='.log'
            archive.write(source,relative.as_posix())
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        for name in archive.namelist():
            assert hashlib.sha256(archive.read(name)).digest()==hashlib.sha256((ROOT/name).read_bytes()).digest()
        assert 'output/pdf/Manual_de_usuario_Balance.pdf' in archive.namelist()
        assert 'migracion_defensa.sql' in archive.namelist()
        print(f'Paquete verificado: {len(archive.namelist())} archivos; {target.stat().st_size} bytes.')
    print(target)


if __name__=='__main__':
    main()

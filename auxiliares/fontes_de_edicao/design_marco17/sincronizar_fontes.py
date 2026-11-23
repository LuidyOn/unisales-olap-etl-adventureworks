"""Sincroniza fontes com PBIX salvo no Desktop e TMDL exportado do mesmo motor.

Executar somente depois da revisao e do salvamento nativo. Nao altera o PBIX.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'powerbi'


def synchronize(destination, files, prefixes):
    destination = destination.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    removed = []
    for name, data in files.items():
        relative = PurePosixPath(name)
        if relative.is_absolute() or '..' in relative.parts:
            raise ValueError('Caminho inesperado na fonte: ' + name)
        target = (destination / name).resolve()
        if destination not in target.parents:
            raise ValueError('Destino fora da pasta de fontes: ' + name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    for existing in destination.rglob('*'):
        if not existing.is_file():
            continue
        relative = existing.relative_to(destination).as_posix()
        if not any(relative.startswith(prefix) for prefix in prefixes):
            continue
        if relative not in files:
            if destination not in existing.resolve().parents:
                raise ValueError('Arquivo obsoleto fora da pasta prevista')
            existing.unlink()
            removed.append(relative)
    for name, data in files.items():
        assert (destination / name).read_bytes() == data, name
    return {'files': len(files), 'removed': removed,
            'manifest_sha256': hashlib.sha256('\n'.join(name + ':' + hashlib.sha256(data).hexdigest()
                for name, data in sorted(files.items())).encode()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbix', required=True)
    parser.add_argument('--tmdl-folder', required=True)
    args = parser.parse_args()
    with zipfile.ZipFile(args.pbix) as archive:
        assert archive.testzip() is None, 'CRC do PBIX'
        report = {name.removeprefix('Report/'): archive.read(name)
            for name in archive.namelist() if name.startswith('Report/') and not name.endswith('/')}
    pages = [name for name in report if name.startswith('definition/pages/') and name.endswith('/page.json')]
    assert len(pages) == 4, 'Quatro paginas obrigatorias'
    tmdl_root = Path(args.tmdl_folder).resolve()
    # O serializador nativo acrescenta uma linha vazia no EOF. Normaliza apenas
    # finais de linha para o padrao Git do projeto, preservando o conteudo TMDL.
    model = {path.relative_to(tmdl_root).as_posix():
             (path.read_text(encoding='utf-8-sig').rstrip('\r\n') + '\n').encode('utf-8')
             for path in tmdl_root.rglob('*.tmdl')}
    assert 'model.tmdl' in model and len(model) >= 8, 'Exportacao TMDL incompleta'
    result = {'pbix': str(Path(args.pbix).resolve()),
        'report': synchronize(SOURCE / 'dashboard_adventureworks.Report', report, ('definition/', 'StaticResources/')),
        'model': synchronize(SOURCE / 'dashboard_adventureworks.SemanticModel/definition', model, ('',))}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

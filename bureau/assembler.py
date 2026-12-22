"""Construit un dossier Electron portable depuis le même HTML que la version web."""
import argparse
import hashlib
from pathlib import Path
import shutil
import urllib.request
import zipfile

ICI = Path(__file__).resolve().parent
VERSION = '45.8.2'
# Empreintes du paquet npm officiel electron, fichier checksums.json.
SOMMES = {
    'linux': 'fac4e412c83c71d4fe78c098aba46486db84e76e7511bce28dfe914ee2c737a3',
    'win32': '995589212d0daceb6e37e828dcc565765c343aba9bf2b7acbc4f912c8b1be3b3',
}


def assembler(cible, sortie, archive):
    if sortie.exists() or (cible == 'win32' and any(Path(str(sortie)+ext).exists() for ext in ('.zip','.sha256'))):
        raise FileExistsError(f'Utiliser un dossier neuf pour la sortie : {sortie}')
    nom = f'electron-v{VERSION}-{cible}-x64.zip'
    if archive is None:
        archive = sortie.parent / nom
        if not archive.exists():
            urllib.request.urlretrieve(f'https://github.com/electron/electron/releases/download/v{VERSION}/{nom}', archive)
    with archive.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != SOMMES[cible]:
            raise ValueError(f'Archive Electron invalide : {archive}')
    with zipfile.ZipFile(archive) as z:
        for entree in z.infolist():
            if entree.filename == 'resources/default_app.asar':
                continue
            fichier = Path(z.extract(entree, sortie))
            if cible == 'linux' and entree.external_attr >> 16 & 0o111:
                fichier.chmod(0o755)
    ext = '.exe' if cible == 'win32' else ''
    (sortie / ('electron'+ext)).rename(sortie / ('Sillage'+ext))
    jeu = sortie / 'resources' / 'app'
    jeu.mkdir(parents=True)
    for fichier in (ICI/'main.cjs', ICI/'package.json', ICI.parent/'output/index.html'):
        shutil.copyfile(fichier, jeu/fichier.name)
    shutil.copyfile(ICI/'LIRE.txt', sortie/'LIRE.txt')
    shutil.copyfile(ICI.parent/'work/audio/credits.md', sortie/'CREDITS-AUDIO.txt')
    print(sortie)
    if cible == 'win32':
        chemin = Path(shutil.make_archive(str(sortie), 'zip', sortie.parent, sortie.name))
        with zipfile.ZipFile(chemin) as z:
            if z.testzip() is not None:
                raise ValueError('Archive Windows endommagée')
        with chemin.open('rb') as f:
            somme = hashlib.file_digest(f, 'sha256').hexdigest()
        chemin.with_suffix('.sha256').write_text(f'{somme}  {chemin.name}\n', encoding='ascii')
        print(chemin)


if __name__ == '__main__':
    args = argparse.ArgumentParser()
    args.add_argument('cible', choices=SOMMES)
    args.add_argument('sortie', type=Path)
    args.add_argument('--archive', type=Path)
    opt = args.parse_args()
    assembler(opt.cible,opt.sortie,opt.archive)

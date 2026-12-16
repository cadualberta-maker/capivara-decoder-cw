#!/bin/bash
# Monta o instalador Windows a partir do Linux (precisa de: curl, unzip, pip, makensis)
set -e
cd "$(dirname "$0")"; RAIZ=..; B=build
rm -rf $B && mkdir -p $B/wheels $B/CapivaraCW/python/Lib/site-packages $B/CapivaraCW/app
curl -sSL -o $B/py.zip https://www.python.org/ftp/python/3.12.7/python-3.12.7-embed-amd64.zip
unzip -q $B/py.zip -d $B/CapivaraCW/python
pip download -q --only-binary=:all: --platform win_amd64 --python-version 3.12 \
  --implementation cp --abi cp312 -d $B/wheels -r $RAIZ/requirements.txt
for w in $B/wheels/*.whl; do unzip -q -o "$w" -d $B/CapivaraCW/python/Lib/site-packages; done
printf 'python312.zip\r\n.\r\nLib\\site-packages\r\n..\\app\r\nimport site\r\n' > $B/CapivaraCW/python/python312._pth
cp -r $RAIZ/garimpo $RAIZ/capivara_cw.py $RAIZ/teste.wav $RAIZ/README.md \
      $RAIZ/LICENSE $RAIZ/docs/*.pdf $B/CapivaraCW/app/
cp $RAIZ/capivara.ico $B/CapivaraCW/
find $B/CapivaraCW -name __pycache__ -prune -exec rm -rf {} +
find $B/CapivaraCW/python/Lib/site-packages -type d -name tests -prune -exec rm -rf {} +
cp capivara.nsi $B/ && (cd $B && makensis -V2 capivara.nsi)
echo "Pronto: $B/CapivaraDecoderCW-0.6.0-Instalador.exe"

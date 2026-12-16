#!/bin/bash
# Gera o AppImage e o .deb do Capivara Decoder CW (rodar num Linux x86_64).
# Precisa de: curl, python3, mksquashfs (squashfs-tools), dpkg-deb, e do
# "runtime" do AppImage (runtime-x86_64) nesta pasta — baixe em
# https://github.com/AppImage/type2-runtime/releases ou compile a partir do código.
set -e
cd "$(dirname "$0")"; RAIZ=..; V=1.2.2; B=build; AD=$B/AppDir
rm -rf $B && mkdir -p $AD/usr/app $AD/usr/lib-reserva
# 1) Python portátil + PortAudio (conda-forge, via micromamba)
F=$(curl -s https://conda.anaconda.org/conda-forge/linux-64/repodata.json | python3 -c "
import json,sys; d=json.load(sys.stdin); p={**d['packages'],**d.get('packages.conda',{})}
c=sorted([(tuple(int(x) for x in v['version'].split('.')),k) for k,v in p.items() if v['name']=='micromamba' and k.endswith('.tar.bz2')]); print(c[-1][1])")
curl -sSL https://conda.anaconda.org/conda-forge/linux-64/$F | tar xj -C $B bin/micromamba
MAMBA_ROOT_PREFIX=$B/mroot $B/bin/micromamba create -y -q -p $AD/usr/conda -c conda-forge --override-channels python=3.12 portaudio pip
rm -f $AD/usr/conda/lib/libasound.so*          # usa o ALSA/PipeWire do sistema
$AD/usr/conda/bin/python3 -m pip install -q numpy scipy sounddevice PySide6-Essentials
# 2) aplicativo, lançador, ícone
cp -r $RAIZ/garimpo $RAIZ/capivara_cw.py $RAIZ/README.md $RAIZ/LICENSE $RAIZ/teste.wav $RAIZ/docs/*.pdf $AD/usr/app/
cp AppRun $AD/ && chmod +x $AD/AppRun
cp capivara-decoder-cw.desktop $AD/
cp $RAIZ/instalador/capivara_256.png $AD/capivara-decoder-cw.png && ln -sf capivara-decoder-cw.png $AD/.DirIcon
# (opcional) libxcb-cursor.so.0 de reserva em $AD/usr/lib-reserva
# 3) AppImage
mksquashfs $AD $B/app.sqfs -root-owned -noappend -comp zstd -quiet
cat runtime-x86_64 $B/app.sqfs > CapivaraDecoderCW-$V-x86_64.AppImage && chmod +x CapivaraDecoderCW-$V-x86_64.AppImage
echo "Pronto: CapivaraDecoderCW-$V-x86_64.AppImage"

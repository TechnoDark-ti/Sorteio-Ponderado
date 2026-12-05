#!/usr/bin/env bash
set -e

APP_NAME="SorteadorProporcional"
OUTPUT_DIR="/output"

echo ">>> Empacotando binário com flet pack..."
flet pack main.py --name "$APP_NAME" --yes

echo ">>> Montando estrutura AppDir..."
rm -rf AppDir
mkdir -p AppDir/usr/bin

cp "dist/$APP_NAME" "AppDir/usr/bin/$APP_NAME"
chmod +x "AppDir/usr/bin/$APP_NAME"

# Cria um ícone SVG mínimo caso você não tenha colocado um icon.png na raiz
if [ -f "icon.png" ]; then
    cp icon.png AppDir/sorteador.png
else
    cat << 'EOF' > AppDir/sorteador.svg
<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <rect width="256" height="256" rx="40" fill="#1976D2"/>
  <text x="50%" y="58%" font-size="120" text-anchor="middle" fill="#FFFFFF" font-family="sans-serif">S</text>
</svg>
EOF
fi

cat << EOF > AppDir/sorteador.desktop
[Desktop Entry]
Type=Application
Name=Sorteador Proporcional
Exec=$APP_NAME
Icon=sorteador
Categories=Utility;
Terminal=false
EOF

cat << EOF > AppDir/AppRun
#!/bin/sh
HERE="\$(dirname "\$(readlink -f "\${0}")")"
exec "\$HERE/usr/bin/$APP_NAME" "\$@"
EOF
chmod +x AppDir/AppRun

echo ">>> Gerando AppImage..."
mkdir -p "$OUTPUT_DIR"
ARCH=x86_64 APPIMAGE_EXTRACT_AND_RUN=1 /usr/local/bin/appimagetool AppDir "$OUTPUT_DIR/${APP_NAME}-x86_64.AppImage"

echo ">>> Concluído: $OUTPUT_DIR/${APP_NAME}-x86_64.AppImage"
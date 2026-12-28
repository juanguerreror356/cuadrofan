cd /opt/bl; rm -rf mn mb; mkdir -p mn mb; export GIRO=1
for p in 0 1 2 3; do MODO=negro v/bin/python clip.py /opt/bl/mn/ 540 960 14 0 8.6 24 $p 4 >/dev/null 2>&1 & done; wait
for p in 0 1 2 3; do MODO=blanco v/bin/python clip.py /opt/bl/mb/ 540 960 14 0 8.6 24 $p 4 >/dev/null 2>&1 & done; wait; ls mn/*.exr | wc -l; ls mb/*.exr | wc -l

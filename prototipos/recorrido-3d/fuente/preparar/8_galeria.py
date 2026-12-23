# Diseños nuevos de la galería por categorías, y versiones livianas de los que solo se ven ahí
from PIL import Image
from pathlib import Path
R=Path(__file__).resolve().parents[4]; A=R/'web_preview/assets/banco/arte'; I=R/'prototipos/recorrido-3d/img'
for i in ['B-CF-110','B-CF-054','B-CF-040','B-CF-070']:
    a=Image.open(A/f'{i}.webp').convert('RGB'); a.resize((560,700),Image.LANCZOS).save(I/f'{i}.webp',quality=80,method=6)
for i in ['H-golden-aurora','H-hincha-millos-ella','H-papa-hijo-cumple','H-gato-velero','B-CF-023','B-CF-106','H-mama-grado']:
    a=Image.open(I/f'{i}.webp').convert('RGB')
    if a.width>560: a.resize((560,700),Image.LANCZOS).save(I/f'{i}.webp',quality=80,method=6)

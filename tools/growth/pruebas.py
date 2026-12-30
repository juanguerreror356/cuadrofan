"""Pruebas de las tres herramientas. Uso: python3 tools/growth/pruebas.py"""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path
A = Path(__file__).parent; sys.path[:0] = [str(A), str(A / 'os')]
import puerta_video as P, revisa_ml as M, medir as D
def video(f, w=1080, h=1920, vol=.3, extra=''): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'testsrc2=s={w}x{h}:r=30:d=4{extra}', '-f', 'lavfi', '-i', f'sine=f=300:d=4', '-af', f'volume={vol}', '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', str(f)], check=True); return f
class T(unittest.TestCase):
    def setUp(s): s.d = Path(tempfile.mkdtemp())
    def test_video_bueno_y_malo(s):
        v = P.tecnico(video(s.d / 'a.mp4')); B, _ = P.fallas({'texto': 'hola #a'}, v); s.assertEqual(B, [])
        v = P.tecnico(video(s.d / 'b.mp4', 1920, 1080)); B, _ = P.fallas({'texto': 'Hoy $79.000'}, v); s.assertEqual(len(B), 2)
    def test_precio_hablado(s):
        b = dict(ancho=1080, alto=1920, audio=1, lufs=-14, pico=-2, negros=0, congelado=0, segundos=20, voz_desde=.8)
        s.assertIn('dice el precio', P.fallas({}, {**b, 'dicho': 'Setenta y nueve mil. Escríbenos por WhatsApp'})[0]); s.assertIn('dice el precio', P.fallas({}, {**b, 'dicho': 'son 79.000 con envío, WhatsApp'})[0])
        fin = ' Somos CuadroFan y hacemos el cuadro de tus sueños. Ilustración en alta calidad, marco blanco con vidrio, dos hojas para colorear y una hoja de stickers. WhatsApp'; s.assertEqual(P.fallas({}, {**b, 'dicho': '¿Tres mil? ¿Cinco mil fotos?' + fin}), ([], [])); s.assertIn('falta el cierre', P.fallas({}, {**b, 'dicho': 'Escríbenos por WhatsApp'})[0][0]); s.assertTrue(P.fallas({}, {**b, 'voz_desde': 2.5, 'dicho': 'WhatsApp'})[1])
    def test_en_pausa_no_pasa(s): s.assertTrue(P.fallas({'estado': 'en pausa: lleva precio'}, dict(ancho=1080, alto=1920, audio=1, lufs=-14, pico=-2, negros=0, congelado=0, segundos=20))[0])
    def test_clips_ml(s):
        import clips_ml as K; b = dict(ancho=1080, alto=1920, segundos=11, audio=1, congelado=0); s.assertEqual(K.fallas(b, 5, None), []); s.assertEqual(len(K.fallas({**b, 'ancho': 1920, 'alto': 1080, 'segundos': 70, 'audio': 0, 'congelado': 5}, 300, 'a.mp4')), 6)
    def test_ml(s):
        for i, t in (('MCO1', 'Cuadro Mascota Estilo Pixar Con Ia'), ('MCO2', 'Cuadro De Mascota Personalizado')): (s.d / f'{i}.json').write_text(json.dumps(dict(id=i, title=t, attributes=[], pictures=[1] * 6, sold_quantity=0, category_id='X', available_quantity=5, status='active')))
        (s.d / 'v.json').write_text(json.dumps(dict(desde='a', hasta='b', fuente='prueba', visitas={'MCO1': 9}))); o = M.main(s.d, s.d / 'v.json', s.d / 'o.csv'); s.assertEqual(o[0][0], 'MCO1'); s.assertIn('Pixar', o[0][5]); s.assertIn('sin pedidos', o[0][5]); s.assertNotIn('ajeno', o[1][5]); s.assertEqual(o[1][2], '')
    def test_medir(s):
        f = dict(video_id='1', title='a', platform='IG', format='Mascotas', window_hours='24', duration_s='15', views='100', skip_pct='40', skip_definition='x', source='p'); S, r = D.resume([f, {**f, 'video_id': '2', 'views': '300', 'skip_pct': '60'}, {**f, 'video_id': '3', 'skip_pct': ''}]); s.assertEqual(S[0]['salto'], 55); s.assertFalse(S[0]['firme']); s.assertIsNone(r['observations'][2]['skip_pct'])
if __name__ == '__main__': unittest.main(verbosity=2)

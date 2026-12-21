---
name: producir-video
description: Producir un video vertical de historia CuadroFan (guion JSON → render programático → control de calidad → entregables). Usar cuando se pida un video, reel, TikTok o variante de gancho.
---

# Producir un video CuadroFan

1. **Hipótesis primero.** Llena `hipotesis` en el JSON: público, emoción, ocasión, objeción, prueba y acción. Sin hipótesis no se produce.
2. **Guion como datos.** Copia `videos/historias/piloto_pareja_perro_25s.json`. Cada escena tiene:
   - `tipo`: foto_cam | celular | boceto_esc | vida | comparar | marco | kit | sala_esc | final.
   - `texto`: golpes separados por `|`; `*palabra*` la resalta.
   - Opcionales: `mov` (cámara), `fx` (punch | shake | whip | flash), `min`, `ty`.
   - Los ganchos alternativos van en `ganchos` y comparten el resto del video, para aislar la variable.
3. **Render.**

   ```bash
   python3 tools/video_historia.py videos/historias/X.json --voz <modelo.onnx> --gancho A_...
   ```

   La salida va a `videos/salida/<nombre>/`: mp4, `subtitulos.srt`, pistas de voz, música y efectos, `storyboard.json`, `guion.txt`, miniatura y `gancho_fotogramas.jpg`.
4. **Control de calidad.** Aplica `.claude/rules/calidad_video.md`:
   - Hoja de contacto a 1 fps.
   - ffprobe.
   - Rúbrica de 100 puntos.
   - Corrige y vuelve a renderizar si hace falta.
5. **Registro.**
   - Agrega una fila a `estudio/resultados.csv`, con las métricas vacías hasta tener datos reales.
   - Anota los costos reales (hoy $0: todo es local).

Limitaciones conocidas:
- La voz local (Piper) suena robótica. Para piezas comerciales usa la voz de Sebastián o una voz autorizada (ElevenLabs, previa aprobación de costo).
- La animación de personajes funciona solo sobre la ilustración de pareja + perro, porque las coordenadas de cabezas y ojos son manuales. Cada diseño nuevo necesita su ficha de capas.

---
name: analizar-referencia
description: Analizar un video de referencia (cortes, ritmo, movimiento, gancho, audio) con FFmpeg y dejar evidencia con tiempos. Usar cuando se reciba un video de otra marca o creador para estudiar su método.
---

# Analizar un video de referencia

Usa solo lo que se puede medir. No inventes datos.

1. **Metadatos:** `ffprobe -show_entries format=duration:stream=width,height,codec_type`.
2. **Cortes de plano:** `ffmpeg -i V -vf "scale=144:-1,select='gt(scene,0.28)',showinfo" -an -f null -`. Saca los `pts_time` y calcula el plano medio y la mediana, y cuántos cortes hay por cada 10 s.
3. **Movimiento dentro del plano:** pasa el video a 10 fps en gris (108×192) y calcula la diferencia media entre fotogramas. Reporta el % de fotogramas casi quietos (dif < 0,8).
4. **Gancho:** toma los fotogramas 0 / 0,3 / 1 / 2 / 3 s (`select=eq(n\,0)+eq(n\,9)+...`) y describe solo lo visible.
5. **Audio:** `silencedetect=n=-35dB:d=0.25` y `volumedetect` sirven para ver la continuidad de la voz y el volumen.
6. **Transcripción:** solo si hay Whisper disponible. Si no, dilo y trabaja con los subtítulos en pantalla.
7. **Conclusión:** separa qué se replica con animación programática y qué exige ilustración o generación nueva.
8. **Guardar:** escribe el resultado en `estudio/ANALISIS_<nombre>.md`.

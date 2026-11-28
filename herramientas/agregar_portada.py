"""Agrega la portada como último cuadro del video (0.3 s) para que TikTok (Buffer) la use de miniatura.
Uso: python3 herramientas/agregar_portada.py video.mp4 portada.jpg salida.mp4
Imprime el thumbnailOffset en milisegundos para pasar en Buffer (assets[0].video.metadata.thumbnailOffset).
"""
import sys, subprocess, json
v, p, out = sys.argv[1:4]
info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=width,height,r_frame_rate', '-of', 'json', v], capture_output=True, text=True).stdout)
dur = float(info['format']['duration']); st = [s for s in info['streams'] if 'width' in s][0]; W, H = st['width'], st['height']
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-loop', '1', '-t', '0.3', '-i', p, '-f', 'lavfi', '-t', '0.3', '-i', 'anullsrc=r=44100:cl=stereo',
  '-filter_complex', f'[1:v]scale={W}:{H},fps=30,format=yuv420p,setsar=1[c];[0:v]fps=30,format=yuv420p,setsar=1[a];[a][0:a][c][2:a]concat=n=2:v=1:a=1[vv][aa]',
  '-map', '[vv]', '-map', '[aa]', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
print('thumbnailOffset', int((dur + 0.15) * 1000))

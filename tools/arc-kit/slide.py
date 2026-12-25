"""slide.py IN.mp4 OUT.mp4 MS: move the sound MS earlier without re-encoding anything (whole 20 ms Opus packets are dropped at the start)"""
import subprocess, sys
i, o, ms = sys.argv[1], sys.argv[2], float(sys.argv[3])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', i, '-ss', f'{ms/1000:.4f}', '-i', i, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-map_metadata', '0', '-movflags', '+faststart', o], check=True)

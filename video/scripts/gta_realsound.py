"""Mix the user-supplied TikTok sound (unaltered: no EQ, no pitch/tempo change; only level + light ducking under the voice) with the narration.
Source: TikTok track 'Backrooms: Dreamcore' (Liminal Files: Backrooms Archive, Sad Face Prince), from tiktok.com/t/ZPN95QbEC, used at the user's request. Rights are not verified.
usage: gta_realsound.py A|B|C [music_db]"""
import sys, subprocess, soundfile as sf
from pathlib import Path
sys.path.insert(0, '/home/user/dropwatch-/video/scripts')
import mixlib2 as M
R = Path('/home/user/dropwatch-/video'); K = sys.argv[1]; MDB = float(sys.argv[2]) if len(sys.argv) > 2 else -4.0
C = R/'cache/gta_bed'/K; O = R/'out/gta/bed'; SRC = R/'cache/gta_bed/tiktok_sound/a4.m4a'
D = sf.info(C/'voice.wav').duration + 1.5; start = {'A': 0, 'B': 19, 'C': 38, 'D': 0}[K]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(D), '-i', str(SRC), '-af', f'afade=t=in:d=0.3,afade=t=out:st={D-0.8}:d=0.8', '-ar', '44100', '-ac', '2', str(C/'tiktok_seg.wav')], check=True)
M.voice_fx(str(C/'voice.wav'), str(C/'voice_fx.wav'))
TG = dict(music_db=MDB, amb_db=-15.0, sfx_peak=-9.0)
M.mix_final(C, str(C/'voice_fx.wav'), str(C/'tiktok_seg.wav'), None, [], D, str(C/'mix_tiktok.wav'), final=-14.0, targets=TG)
rep = M.stem_report(C, str(C/'voice_fx.wav'), str(C/'tiktok_seg.wav'), None, [], D, str(C/'mix_tiktok.wav'), targets=TG)
print(K, 'dur', round(D, 1), 'voice', round(rep['stems_lufs']['voice'], 1), 'music', round(rep['stems_lufs']['music'], 1), 'final', round(rep['final_lufs'], 1), rep['final_peak'])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(C/'mix_tiktok.wav'), '-c:a', 'aac', '-b:a', '192k', str(O/f'{K}_with_TIKTOK_sound.m4a')], check=True)

ffmpeg -nostdin -v error -y -i v7.wav -af "atrim=start=0.75,asetpts=PTS-STARTPTS,alimiter=limit=0.32:level=false,aresample=48000" a7.wav
set -- $(ffmpeg -nostdin -i a7.wav -af loudnorm=I=-14:TP=-2.5:LRA=11:print_format=json -f null - 2>&1 | python3 -c "
import sys,json,re;d=json.loads(re.search(r'\{[^{}]*input_i[^{}]*\}',sys.stdin.read())[0]);print(d['input_i'],d['input_tp'],d['input_lra'],d['input_thresh'],d['target_offset'])")
ffmpeg -nostdin -v error -y -i silent7.mp4 -i a7.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-2.5:LRA=11:measured_I=$1:measured_TP=$2:measured_LRA=$3:measured_thresh=$4:offset=$5:linear=true,aresample=48000" -ac 2 -c:a aac -b:a 192k -shortest -movflags +faststart BIS_v4_004_drop.mp4
ffmpeg -nostdin -i BIS_v4_004_drop.mp4 -vn -af loudnorm=I=-14:TP=-1.5:print_format=json -f null - 2>&1 | grep -E '"input_(i|tp)"|Duration'

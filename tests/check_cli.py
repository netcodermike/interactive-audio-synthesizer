import struct
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import wave

tool = Path(sys.argv[1]).resolve()


def samples(path):
    with wave.open(str(path), "rb") as audio:
        assert audio.getframerate() == 44100 and audio.getnchannels() == 1
        assert audio.getnframes() == 12789
        return struct.unpack("<12789h", audio.readframes(audio.getnframes()))


with TemporaryDirectory() as folder:
    commands = """freq 330oops
freq
show
freq 440
duration 0.29
delay 40
delay 12
echo 0
render dry sound.wav
echo 0.5
show
render "echo sound.wav"
quit
"""
    reply = subprocess.run([tool], cwd=folder, input=commands, text=True, capture_output=True, check=True)
    assert reply.stdout.count("Expected exactly one value") == 2, reply.stdout
    assert "sine 220Hz" in reply.stdout and "echo 0.5 (40ms)" in reply.stdout, reply.stdout
    assert "Value outside supported range" in reply.stdout, reply.stdout
    dry = samples(Path(folder) / "dry sound.wav")
    echo = samples(Path(folder) / "echo sound.wav")
    assert dry[:1764] == echo[:1764]
    assert any(left != right for left, right in zip(dry[1764:2000], echo[1764:2000]))

print("Strict input, sample duration, paths with spaces, and echo onset passed")

#!/usr/bin/env python3
"""Extract music, instruments, samples and effect data from a ROM.

    tools/extract_audio.py baserom.us.z64 -o build/us/assets/audio

music/NNN.mid      playable conversion      music/NNN.cseq  original bytes
music/banks.json   the instrument banks     music/waves/    instrument samples
sfx/NNN.wav        effect/voice samples     sfx/scripts/    raw effect scripts
"""
import argparse
import array
import json
import sys
import wave
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp3 import audio                                               # noqa: E402
from mp3.rom import Rom                                             # noqa: E402


def write_wav(job):
    path, raw, book, rate = job
    pcm = array.array("h", audio.vadpcm_decode(raw, book))
    if sys.byteorder == "big":
        pcm.byteswap()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm.tobytes())


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rom")
    ap.add_argument("-o", "--out", help="default: build/<version>/assets/audio")
    ap.add_argument("--no-wav", action="store_true", help="skip sample decoding")
    a = ap.parse_args()
    rom = Rom(a.rom)
    out = Path(a.out or "build/%s/assets/audio" % rom.version)
    music, waves = out / "music", out / "music" / "waves"
    sfx, scripts = out / "sfx", out / "sfx" / "scripts"
    for p in (waves, scripts):
        p.mkdir(parents=True, exist_ok=True)

    songs = audio.songs(rom.data, rom.info["mbf0"])
    index, first = [], {}
    for s in songs:
        division, tracks, _ = audio.cseq_events(s.data)
        entry = dict(index=s.index, bank=s.bank, volume=s.volume, size=s.size,
                     tracks=len(tracks), division=division,
                     notes=sum(m[0] >> 4 == 9 for _, _, ev in tracks for _, m in ev))
        if s.offset in first:
            entry["same_as"] = first[s.offset]
        else:
            first[s.offset] = s.index
            (music / ("%03d.cseq" % s.index)).write_bytes(s.data)
            (music / ("%03d.mid" % s.index)).write_bytes(audio.to_midi(s.data))
        index.append(entry)
    (music / "songs.json").write_text(json.dumps(index, indent=1))

    inst = audio.InstrumentFile(rom.data, rom.info["mbf0"])
    (music / "banks.json").write_text(json.dumps(inst.banks, indent=1))
    jobs = [(waves / ("%06X.wav" % o), inst.tbl[o:o + w["length"]], w["book"], 32000)
            for o, w in sorted(inst.waves.items())]

    bank = audio.SoundBank(rom.data, rom.info["sbf0"])
    meta = []
    for i in range(bank.n_samples):
        s = bank.sample(i)
        meta.append({k: getattr(s, k) for k in ("index", "rate", "pan", "volume", "attack",
                                                "decay", "release", "offset", "length", "loop")})
        jobs.append((sfx / ("%03d.wav" % i), bank.raw(s), s.book, s.rate))
    (sfx / "samples.json").write_text(json.dumps(meta, indent=1))
    effects = bank.effects()
    for i, (_, b) in enumerate(effects):
        (scripts / ("%04d.bin" % i)).write_bytes(b)
    for i, (_, b) in enumerate(bank.curves()):
        (sfx / ("curve_%d.bin" % i)).write_bytes(b)
    fx = audio.effects_params(rom.data, rom.info["fxd0"])
    (out / "reverb.json").write_text(json.dumps(fx, indent=1))
    if not a.no_wav:
        with Pool() as p:
            list(p.imap_unordered(write_wav, jobs, 8))
    print("%s: %d song slots (%d distinct), %d instrument waves, %d samples, "
          "%d effect scripts, %d reverb presets" % (
              rom.version, len(songs), len(first), len(inst.waves), bank.n_samples,
              len(effects), len(fx)))


if __name__ == "__main__":
    main()

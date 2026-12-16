#!/usr/bin/env python3
"""Compact, read-only release checks for Episode 02 delivery files.

Run from any directory with:
  python Episode-02/release_check.py

The default report is Episode-02/work/review/QC.json.  A local decoder smoke
test can be run without evaluating delivery requirements:
  python Episode-02/release_check.py --decode-only work/encoded/shutter.mp4 \
      --out work/review/release-check-smoke.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_REPORT = ROOT / "work" / "review" / "QC.json"
FPS = 30
FRAMES = 4380
DURATION = 146.0
SRT_NAME = "Teamwork-02.zh-TW.srt"


def run(args: list[str], *, binary: bool = False):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=not binary)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def probe(path: Path, *, count_frames: bool = False) -> dict:
    entries = "format=duration,format_name:stream=index,codec_type,codec_name,width,height,avg_frame_rate,r_frame_rate,nb_read_frames,sample_rate,channels,channel_layout,duration"
    cmd = ["ffprobe", "-v", "error"]
    if count_frames:
        cmd.append("-count_frames")
    cmd += ["-show_chapters", "-show_streams", "-show_format",
            "-show_entries", entries,
            "-of", "json", str(path)]
    return json.loads(run(cmd).stdout)


def decode(path: Path) -> None:
    run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(path),
         "-map", "0:v?", "-map", "0:a?", "-f", "null", "-"])


def faststart(path: Path) -> bool:
    """Check top-level ISO BMFF box order, including extended-size boxes."""
    first_moov = first_mdat = None
    size_file = path.stat().st_size
    with path.open("rb") as f:
        pos = 0
        while pos + 8 <= size_file:
            f.seek(pos)
            header = f.read(8)
            size = int.from_bytes(header[:4], "big")
            kind = header[4:8]
            head_size = 8
            if size == 1:
                ext = f.read(8)
                if len(ext) != 8:
                    break
                size = int.from_bytes(ext, "big")
                head_size = 16
            elif size == 0:
                size = size_file - pos
            if size < head_size or pos + size > size_file:
                break
            if kind == b"moov" and first_moov is None:
                first_moov = pos
            if kind == b"mdat" and first_mdat is None:
                first_mdat = pos
            pos += size
    return first_moov is not None and first_mdat is not None and first_moov < first_mdat


def subtitle_check() -> dict:
    rows = json.loads((ROOT / "lines.json").read_text(encoding="utf-8"))
    blocks = (ROOT / SRT_NAME).read_text(encoding="utf-8-sig").strip().split("\n\n")
    cues = []
    time_re = re.compile(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})")

    def seconds(s: str) -> float:
        m = time_re.fullmatch(s)
        if not m:
            raise ValueError(f"Bad SRT timestamp: {s}")
        h, minute, sec, ms = map(int, m.groups())
        return h * 3600 + minute * 60 + sec + ms / 1000

    for expected_index, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if len(lines) != 3 or lines[0].strip() != str(expected_index):
            raise ValueError(f"Malformed SRT block {expected_index}")
        a, b = lines[1].split(" --> ")
        role, text = lines[2].split("\u3000", 1)
        cues.append({"start": seconds(a), "end": seconds(b),
                     "role": role, "text": text})

    mismatches = []
    by_id = {}
    for row in rows:
        matching = [c for c in cues
                    if row["start"] - .2 <= (c["start"] + c["end"]) / 2 <= row["end"] + .2]
        joined = "".join(c["text"] for c in matching)
        role_bad = any(c["role"] != row["role"] for c in matching)
        if joined != row["text"] or role_bad or not matching:
            mismatches.append({"id": row["id"], "expected": row["text"],
                               "got": joined, "role_mismatch": role_bad,
                               "cue_count": len(matching)})
        by_id[row["id"]] = len(matching)
    return {"cue_count": len(cues), "expected_cues": 34,
            "line_count": len(rows), "lines_matched": len(rows) - len(mismatches),
            "cue_texts_match_lines": not mismatches,
            "mismatches": mismatches,
            "sha256": sha256(ROOT / SRT_NAME)}


def media_check(path: Path, expected_size: tuple[int, int], master_audio: Path) -> dict:
    result = {"file": path.name, "sha256": sha256(path)}
    facts = probe(path, count_frames=True)
    streams = facts.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    chapters = facts.get("chapters", [])
    duration = float(facts.get("format", {}).get("duration", 0))
    checks = {
        "video_present": video is not None,
        "video_h264": bool(video and video.get("codec_name") == "h264"),
        "dimensions": bool(video and (video.get("width"), video.get("height")) == expected_size),
        "frame_rate_30": bool(video and video.get("avg_frame_rate") == "30/1"),
        "frames_4380": bool(video and int(video.get("nb_read_frames", "0")) == FRAMES),
        "duration_146s": abs(duration - DURATION) <= .06,
        "audio_aac_48k_stereo": bool(audio and audio.get("codec_name") == "aac"
                                         and audio.get("sample_rate") == "48000"
                                         and int(audio.get("channels", 0)) == 2),
        "chapters_10": len(chapters) == 10,
        "faststart": faststart(path),
    }
    decode(path)
    checks["full_decode"] = True
    # Raw copied AAC packets are compared byte-for-byte, without transcoding.
    def audio_bytes(p: Path) -> bytes:
        return run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(p),
                    "-map", "0:a:0", "-c:a", "copy", "-f", "data", "pipe:1"], binary=True).stdout
    movie_audio = audio_bytes(path)
    master_bytes = audio_bytes(master_audio)
    checks["audio_packets_match_master"] = movie_audio == master_bytes
    result.update({"width": video.get("width") if video else None,
                   "height": video.get("height") if video else None,
                   "fps": video.get("avg_frame_rate") if video else None,
                   "frames": int(video.get("nb_read_frames", "0")) if video else None,
                   "duration_s": round(duration, 3),
                   "audio_codec": audio.get("codec_name") if audio else None,
                   "audio_sample_rate": int(audio.get("sample_rate", 0)) if audio else None,
                   "audio_channels": int(audio.get("channels", 0)) if audio else None,
                   "chapter_count": len(chapters),
                   "audio_payload_sha256": hashlib.sha256(movie_audio).hexdigest(),
                   "audio_master_payload_sha256": hashlib.sha256(master_bytes).hexdigest(),
                   "checks": checks,
                   "passed": all(checks.values())})
    return result


def preview_check(path: Path) -> dict:
    result = {"file": path.name, "sha256": sha256(path)}
    facts = probe(path, count_frames=True)
    duration = float(facts.get("format", {}).get("duration", 0))
    decode(path)
    result.update({"duration_s": round(duration, 3),
                   "frames_decoded": int(next((s.get("nb_read_frames", "0") for s in facts.get("streams", [])
                                                if s.get("codec_type") == "video"), "0")),
                   "duration_about_18_4s": abs(duration - 18.4) <= .75,
                   "full_decode": True})
    result["passed"] = result["duration_about_18_4s"] and result["full_decode"]
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=DEFAULT_REPORT,
                    help="QC JSON output path (default: work/review/QC.json)")
    ap.add_argument("--decode-only", type=Path,
                    help="Smoke-test full video decoding of one local sample, then exit")
    args = ap.parse_args()
    report = {"schema": 1}
    try:
        if args.decode_only:
            sample = args.decode_only if args.decode_only.is_absolute() else ROOT / args.decode_only
            facts = probe(sample, count_frames=True)
            decode(sample)
            stream = next((s for s in facts.get("streams", []) if s.get("codec_type") == "video"), {})
            report.update({"mode": "decode_smoke", "file": sample.name,
                           "frames_decoded": int(stream.get("nb_read_frames", "0")),
                           "decode_ok": True, "sha256": sha256(sample)})
        else:
            master_audio = ROOT / "Sound" / "Master.m4a"
            outputs = {}
            failures = []
            for name, size in (("Teamwork-02-2K.mp4", (2560, 1440)),
                               ("Teamwork-02.mp4", (1920, 1080))):
                path = ROOT / name
                if not path.is_file():
                    outputs[name] = {"file": name, "passed": False, "missing": True}
                    failures.append(f"missing:{name}")
                    continue
                try:
                    outputs[name] = media_check(path, size, master_audio)
                    if not outputs[name]["passed"]:
                        failures.append(f"checks:{name}")
                except Exception as exc:
                    outputs[name] = {"file": name, "passed": False,
                                     "error": type(exc).__name__}
                    failures.append(f"error:{name}")
            preview_path = ROOT / "PM-Preview.mp4"
            if preview_path.is_file():
                try:
                    preview = preview_check(preview_path)
                except Exception as exc:
                    preview = {"file": preview_path.name, "passed": False,
                               "error": type(exc).__name__}
            else:
                preview = {"file": preview_path.name, "passed": False, "missing": True}
            if not preview.get("passed"):
                failures.append("preview")
            try:
                subtitles = subtitle_check()
                if subtitles["cue_count"] != 34 or not subtitles["cue_texts_match_lines"]:
                    failures.append("subtitles")
            except Exception as exc:
                subtitles = {"passed": False, "error": type(exc).__name__}
                failures.append("subtitles_error")
            report.update({"mode": "release", "video": outputs,
                           "preview": preview, "subtitles": subtitles,
                           "passed": not failures, "issues": failures})
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, separators=(",", ":")))
        return 0 if report.get("passed", report.get("decode_ok", False)) else 1
    except Exception as exc:
        report.update({"passed": False, "error": type(exc).__name__})
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, separators=(",", ":")))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""
Ananke OS — HyperFrames Audio & Captions Pipeline (Google AI Studio / Gemini API)
=================================================================================

Scene-based TTS narration, real duration measurement via ffprobe, hash caching,
synchronized SRT/JSON caption generation, and optional API hook for BGM/SFX.

Design goals:
- Zero required third-party Python packages (stdlib + ffprobe).
- Never logs, prints, or commits GEMINI_API_KEY.
- Supports --dry-run to validate manifests and payloads without spending quota.
- Derives exact scene start/duration from real measured WAV durations to eliminate drift.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

DEFAULT_TTS_MODEL = os.environ.get("GEMINI_TTS_MODEL", "gemini-2.5-flash-preview-tts")
DEFAULT_TTS_VOICE = os.environ.get("GEMINI_TTS_VOICE", "Kore")
DEFAULT_MUSIC_MODEL = os.environ.get("GEMINI_MUSIC_MODEL", "")
DEFAULT_SAMPLE_RATE = 24000
DEFAULT_PAUSE_SECONDS = 0.25
API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"


def load_dotenv_file(env_path: Path) -> None:
    """Load simple KEY=VALUE lines from .env without overriding existing env vars."""
    if not env_path.exists() or not env_path.is_file():
        return
    try:
        for raw in env_path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value
    except Exception:
        # Never dump file contents on parse errors
        pass


def get_api_key(project_dir: Path) -> Optional[str]:
    """Resolve GEMINI_API_KEY from env or project/workspace .env files."""
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"].strip()
    load_dotenv_file(project_dir / ".env")
    load_dotenv_file(Path.cwd() / ".env")
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    return key or None


def compute_scene_hash(text: str, voice: str, model: str) -> str:
    payload = json.dumps({"text": text.strip(), "voice": voice, "model": model}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def load_cache(cache_path: Path) -> Dict[str, Any]:
    if not cache_path.exists():
        return {}
    try:
        return json.loads(cache_path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_cache(cache_path: Path, cache: Dict[str, Any]) -> None:
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8")


def write_pcm_as_wav(pcm_bytes: bytes, output_path: Path, sample_rate: int = DEFAULT_SAMPLE_RATE, channels: int = 1, sample_width: int = 2) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output_path), "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(sample_width)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_bytes)


def parse_sample_rate(mime_type: str, default: int = DEFAULT_SAMPLE_RATE) -> int:
    match = re.search(r"rate=(\d+)", mime_type or "")
    if match:
        try:
            return int(match.group(1))
        except ValueError:
            return default
    return default


def synthesize_scene_tts(
    text: str,
    voice: str,
    model: str,
    api_key: str,
    output_path: Path,
    timeout: int = 90,
) -> None:
    """Call Google AI Studio Gemini REST generateContent for TTS audio output."""
    url = f"{API_BASE}/{model}:generateContent?key={api_key}"
    body = {
        "contents": [{"parts": [{"text": text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {
                        "voiceName": voice
                    }
                }
            },
        },
    }
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw_json = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:400]
        raise RuntimeError(f"Gemini TTS HTTP {exc.code} (model={model}): {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error calling Gemini TTS: {exc.reason}") from exc

    parsed = json.loads(raw_json)
    candidates = parsed.get("candidates") or []
    for candidate in candidates:
        parts = (candidate.get("content") or {}).get("parts") or []
        for part in parts:
            inline = part.get("inlineData") or {}
            b64_data = inline.get("data")
            mime = inline.get("mimeType", "")
            if not b64_data:
                continue
            audio_bytes = base64.b64decode(b64_data)
            if audio_bytes[:4] == b"RIFF" or "wav" in mime.lower():
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_bytes(audio_bytes)
            else:
                sample_rate = parse_sample_rate(mime, DEFAULT_SAMPLE_RATE)
                write_pcm_as_wav(audio_bytes, output_path, sample_rate=sample_rate)
            return

    raise RuntimeError(f"Gemini TTS response contained no audio payload (model={model}). Check model compatibility in Google AI Studio.")


def measure_audio_duration(audio_path: Path) -> float:
    """Measure real audio duration in seconds via ffprobe."""
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(audio_path),
    ]
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return round(float(proc.stdout.strip()), 3)
    except FileNotFoundError as exc:
        raise RuntimeError("ffprobe not found in PATH. Install FFmpeg to measure real audio durations.") from exc
    except Exception as exc:
        raise RuntimeError(f"Failed to measure duration for {audio_path}: {exc}") from exc


def chunk_caption_text(text: str, max_chars: int = 44) -> List[str]:
    """Split scene narration into readable caption chunks (1-2 short lines)."""
    words = text.strip().split()
    if not words:
        return []
    chunks: List[str] = []
    current: List[str] = []
    current_len = 0
    for word in words:
        added = len(word) + (1 if current else 0)
        if current and current_len + added > max_chars:
            chunks.append(" ".join(current))
            current = [word]
            current_len = len(word)
        else:
            current.append(word)
            current_len += added
    if current:
        chunks.append(" ".join(current))
    return chunks


def format_srt_time(seconds: float) -> str:
    seconds = max(0.0, seconds)
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    ms = int(round((seconds - math.floor(seconds)) * 1000))
    if ms >= 1000:
        ms = 0
        secs += 1
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def build_captions(scenes_timeline: List[Dict[str, Any]], max_chars: int = 44) -> Tuple[List[Dict[str, Any]], str]:
    """Distribute caption chunks proportionally across each scene's real audio duration."""
    items: List[Dict[str, Any]] = []
    srt_lines: List[str] = []
    idx = 1

    for scene in scenes_timeline:
        chunks = chunk_caption_text(scene["text"], max_chars=max_chars)
        if not chunks:
            continue
        start = scene["audio_start"]
        duration = scene["audio_duration"]
        total_chars = sum(max(1, len(c)) for c in chunks)
        cursor = start
        for i, chunk in enumerate(chunks):
            weight = max(1, len(chunk)) / total_chars
            chunk_dur = duration * weight
            end = start + duration if i == len(chunks) - 1 else cursor + chunk_dur
            item = {
                "index": idx,
                "scene_id": scene["id"],
                "start": round(cursor, 3),
                "end": round(end, 3),
                "text": chunk,
            }
            items.append(item)
            srt_lines.extend([
                str(idx),
                f"{format_srt_time(item['start'])} --> {format_srt_time(item['end'])}",
                chunk,
                "",
            ])
            cursor = end
            idx += 1

    return items, "\n".join(srt_lines).strip() + ("\n" if srt_lines else "")


def try_generate_optional_audio(
    kind: str,
    prompt: str,
    output_path: Path,
    model: str,
    api_key: Optional[str],
    dry_run: bool,
) -> Dict[str, Any]:
    """Optional API hook for BGM/SFX generation with graceful explicit fallback."""
    if not prompt:
        return {"status": "skipped"}

    if not model:
        return {
            "status": "unavailable",
            "reason": f"GEMINI_MUSIC_MODEL not set for {kind}. Supply a local CC0 audio file or set a compatible model env var.",
        }

    if dry_run:
        return {
            "status": "dry_run",
            "kind": kind,
            "model": model,
            "prompt": prompt,
            "output": str(output_path),
            "api_key_configured": bool(api_key),
        }

    if not api_key:
        return {
            "status": "fallback",
            "reason": "GEMINI_API_KEY missing; skipping optional API audio generation. Provide a local file instead.",
        }

    url = f"{API_BASE}/{model}:generateContent?key={api_key}"
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["AUDIO"]},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            parsed = json.loads(resp.read().decode("utf-8"))
        for candidate in parsed.get("candidates") or []:
            for part in (candidate.get("content") or {}).get("parts") or []:
                inline = part.get("inlineData") or {}
                b64_data = inline.get("data")
                mime = inline.get("mimeType", "")
                if not b64_data:
                    continue
                audio_bytes = base64.b64decode(b64_data)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                if audio_bytes[:4] == b"RIFF" or "wav" in mime.lower():
                    output_path.write_bytes(audio_bytes)
                else:
                    write_pcm_as_wav(audio_bytes, output_path, sample_rate=parse_sample_rate(mime, 48000))
                return {"status": "generated", "path": str(output_path)}
        return {"status": "fallback", "reason": f"Model '{model}' returned no audio bytes for {kind}. Use a local CC0 file."}
    except Exception as exc:
        return {"status": "fallback", "reason": f"Optional {kind} API call failed ({exc}). Use a local CC0 file."}


def validate_manifest(manifest: Dict[str, Any]) -> List[Dict[str, Any]]:
    scenes = manifest.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Manifest must contain a non-empty 'scenes' list.")
    validated: List[Dict[str, Any]] = []
    seen_ids = set()
    for i, scene in enumerate(scenes, start=1):
        scene_id = str(scene.get("id") or f"scene-{i:02d}").strip()
        text = str(scene.get("text") or "").strip()
        if scene_id in seen_ids:
            raise ValueError(f"Duplicate scene id: '{scene_id}'")
        if not text:
            raise ValueError(f"Scene '{scene_id}' has empty 'text'.")
        seen_ids.add(scene_id)
        validated.append({
            "id": scene_id,
            "text": text,
            "pause_after": float(scene.get("pause_after", manifest.get("pause_seconds", DEFAULT_PAUSE_SECONDS))),
            "voice": str(scene.get("voice") or manifest.get("voice") or DEFAULT_TTS_VOICE).strip(),
        })
    return validated


def run_pipeline(args: argparse.Namespace) -> int:
    manifest_path = Path(args.manifest).resolve()
    if not manifest_path.exists():
        print(f"ERROR: Manifest not found: {manifest_path}", file=sys.stderr)
        return 2

    project_dir = manifest_path.parent
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    scenes = validate_manifest(manifest)

    model = (args.model or manifest.get("model") or DEFAULT_TTS_MODEL).strip()
    music_model = (args.music_model or DEFAULT_MUSIC_MODEL).strip()
    audio_dir = project_dir / "audio"
    captions_dir = project_dir / "captions"
    cache_path = audio_dir / ".cache.json"
    cache = load_cache(cache_path)
    api_key = get_api_key(project_dir)

    print(f"Project: {project_dir}")
    print(f"Scenes: {len(scenes)} | TTS Model: {model} | Key configured: {'yes' if api_key else 'no'}")

    if args.dry_run:
        plan = []
        for scene in scenes:
            wav_path = audio_dir / f"{scene['id']}.wav"
            scene_hash = compute_scene_hash(scene["text"], scene["voice"], model)
            cached = cache.get(scene["id"]) == scene_hash and wav_path.exists()
            plan.append({
                "id": scene["id"],
                "voice": scene["voice"],
                "chars": len(scene["text"]),
                "pause_after": scene["pause_after"],
                "cache_hit": cached,
                "output": str(wav_path.relative_to(project_dir)),
            })
        bgm_plan = try_generate_optional_audio("bgm", args.bgm_prompt, audio_dir / "bgm.wav", music_model, api_key, dry_run=True)
        sfx_plan = try_generate_optional_audio("sfx", args.sfx_prompt, audio_dir / "sfx.wav", music_model, api_key, dry_run=True)
        report = {
            "mode": "dry-run",
            "model": model,
            "api_key_configured": bool(api_key),
            "scenes": plan,
            "optional_bgm": bgm_plan,
            "optional_sfx": sfx_plan,
        }
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    if not api_key:
        print(
            "ERROR: GEMINI_API_KEY is not configured.\n"
            "Set it in PowerShell: $env:GEMINI_API_KEY = \"<your-key>\" "
            "or place it in a gitignored .env file.\n"
            "Aborting so no silent video is produced.",
            file=sys.stderr,
        )
        return 3

    audio_dir.mkdir(parents=True, exist_ok=True)
    captions_dir.mkdir(parents=True, exist_ok=True)

    timeline_scenes: List[Dict[str, Any]] = []
    cursor = 0.0

    for scene in scenes:
        wav_path = audio_dir / f"{scene['id']}.wav"
        scene_hash = compute_scene_hash(scene["text"], scene["voice"], model)
        if cache.get(scene["id"]) == scene_hash and wav_path.exists():
            print(f"[CACHE] {scene['id']}.wav")
        else:
            print(f"[TTS] Generating {scene['id']}.wav (voice={scene['voice']})...")
            synthesize_scene_tts(
                text=scene["text"],
                voice=scene["voice"],
                model=model,
                api_key=api_key,
                output_path=wav_path,
            )
            cache[scene["id"]] = scene_hash
            save_cache(cache_path, cache)

        audio_duration = measure_audio_duration(wav_path)
        scene_duration = round(audio_duration + scene["pause_after"], 3)
        timeline_scenes.append({
            "id": scene["id"],
            "text": scene["text"],
            "audio_file": str(wav_path.relative_to(project_dir)).replace("\\", "/"),
            "audio_start": round(cursor, 3),
            "audio_duration": audio_duration,
            "pause_after": scene["pause_after"],
            "scene_start": round(cursor, 3),
            "scene_duration": scene_duration,
            "scene_end": round(cursor + scene_duration, 3),
        })
        cursor += scene_duration

    total_duration = round(cursor, 3)
    caption_items, srt_text = build_captions(timeline_scenes, max_chars=args.max_caption_chars)

    timeline = {
        "slug": manifest.get("slug") or project_dir.name,
        "model": model,
        "total_duration": total_duration,
        "scenes": timeline_scenes,
    }
    if args.bgm_prompt:
        timeline["optional_bgm"] = try_generate_optional_audio("bgm", args.bgm_prompt, audio_dir / "bgm.wav", music_model, api_key, dry_run=False)
    if args.sfx_prompt:
        timeline["optional_sfx"] = try_generate_optional_audio("sfx", args.sfx_prompt, audio_dir / "sfx.wav", music_model, api_key, dry_run=False)

    (project_dir / "timeline.json").write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
    (captions_dir / "captions.json").write_text(json.dumps(caption_items, indent=2, ensure_ascii=False), encoding="utf-8")
    (captions_dir / "captions.srt").write_text(srt_text, encoding="utf-8")

    print(f"DONE: timeline.json (total_duration={total_duration}s), captions.json ({len(caption_items)} chunks), captions.srt")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Ananke OS — HyperFrames Google AI Studio Audio & Captions Pipeline")
    parser.add_argument("--manifest", required=True, help="Path to videos/<slug>/scenes.json")
    parser.add_argument("--model", default="", help="Override GEMINI_TTS_MODEL")
    parser.add_argument("--music-model", default="", help="Override GEMINI_MUSIC_MODEL for optional BGM/SFX")
    parser.add_argument("--bgm-prompt", default="", help="Optional prompt for background music API generation")
    parser.add_argument("--sfx-prompt", default="", help="Optional prompt for SFX API generation")
    parser.add_argument("--max-caption-chars", type=int, default=44, help="Max characters per caption chunk")
    parser.add_argument("--dry-run", action="store_true", help="Validate manifest and cache without calling external APIs")
    return parser


if __name__ == "__main__":
    sys.exit(run_pipeline(build_parser().parse_args()))

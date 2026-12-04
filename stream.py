#!/usr/bin/env python3
"""Small one-way live audio/video streamer over MPEG-TS/UDP."""
import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def ffmpeg_path(name):
    result = shutil.which(name)
    if not result:
        raise SystemExit(f"Programa ausente: {name}. Instale FFmpeg com ffplay.")
    return result


def port(value):
    number = int(value)
    if not 1024 <= number <= 65535:
        raise argparse.ArgumentTypeError("porta deve estar entre 1024 e 65535")
    return number


def address(host, udp_port, receive=False):
    if receive:
        return f"udp://@{host}:{udp_port}?fifo_size=100000&overrun_nonfatal=1"
    return f"udp://{host}:{udp_port}?pkt_size=1316"


def sender(host, udp_port, source, camera, microphone, seconds=None, camera_size="640x480"):
    cmd = [ffmpeg_path("ffmpeg"), "-hide_banner", "-loglevel", "warning", "-y"]
    if source == "test":
        cmd += ["-re", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=24",
                "-re", "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000"]
    elif source == "linux":
        cmd += ["-thread_queue_size", "512", "-f", "v4l2", "-framerate", "24",
                "-video_size", camera_size, "-i", camera,
                "-thread_queue_size", "512", "-f", "pulse", "-i", microphone]
    elif source == "windows":
        cmd += ["-f", "dshow", "-i", f"video={camera}:audio={microphone}"]
    else:
        raise ValueError(source)
    cmd += ["-map", "0:v:0", "-map", "1:a:0" if source != "windows" else "0:a:0",
            "-vf", "scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2,format=yuv420p" + (",fps=24" if source != "test" else ""), "-c:v", "libx264", "-preset", "ultrafast",
            "-tune", "zerolatency", "-g", "24", "-bf", "0", "-b:v", "900k",
            "-c:a", "aac", "-b:a", "96k", "-ar", "48000", "-ac", "1",
            "-muxdelay", "0", "-muxpreload", "0", "-f", "mpegts"]
    if seconds is not None:
        cmd += ["-t", str(seconds)]
    if source != "test":
        # Physical devices can deliver jittered audio timestamps and other frame rates.
        cmd += ["-af", "aresample=async=1:first_pts=0"]
    cmd += [address(host, udp_port)]
    return cmd


def receiver(host, udp_port, headless=False, seconds=None):
    url = address(host, udp_port, receive=True)
    if headless:
        cmd = [ffmpeg_path("ffmpeg"), "-hide_banner", "-loglevel", "info",
               "-i", url, "-map", "0:v:0", "-map", "0:a:0"]
        if seconds is not None:
            cmd += ["-t", str(seconds)]
        cmd += ["-f", "null", "-"]
    else:
        cmd = [ffmpeg_path("ffplay"), "-hide_banner", "-loglevel", "warning",
               "-fflags", "nobuffer", "-flags", "low_delay", "-framedrop", url]
    return cmd


def decoded_bytes(log, media):
    """Accept both FFmpeg's older kB and newer KiB summary formats."""
    values = re.findall(r"\b" + media + r":\s*([0-9.]+)\s*(?:KiB|kB)", log)
    return bool(values) and float(values[-1]) > 0


def selftest(udp_port, seconds, output):
    """Loopback smoke test: confirm receiver detects and decodes both streams."""
    if seconds < 5:
        raise SystemExit("Use pelo menos 5 segundos para o autoteste.")
    recv = receiver("127.0.0.1", udp_port, headless=True, seconds=seconds - 1)
    send = sender("127.0.0.1", udp_port, "test", "", "", seconds=seconds)
    started = time.monotonic()
    receiving = subprocess.Popen(recv, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                 text=True)
    sending = None
    try:
        time.sleep(0.6)
        sending = subprocess.Popen(send, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                   text=True)
        send_err = sending.communicate(timeout=seconds + 20)[1]
        recv_err = receiving.communicate(timeout=10)[1]
    except subprocess.TimeoutExpired:
        raise SystemExit("Autoteste excedeu o tempo limite; verifique a porta UDP.")
    finally:
        for proc in (sending, receiving):
            if proc is not None and proc.poll() is None:
                proc.kill()
                proc.communicate()
    streams = {
        "video_h264_detected": "Video: h264" in recv_err,
        "audio_aac_detected": "Audio: aac" in recv_err,
        "video_decoded": decoded_bytes(recv_err, "video"),
        "audio_decoded": decoded_bytes(recv_err, "audio"),
    }
    # ffmpeg's null muxer reports video/audio byte counts when decoding succeeds.
    result = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "scenario": "synthetic A/V via UDP loopback (127.0.0.1)",
        "duration_requested_seconds": seconds,
        "wall_clock_seconds": round(time.monotonic() - started, 2),
        "ffmpeg_version": subprocess.check_output([ffmpeg_path("ffmpeg"), "-version"],
                                               text=True).splitlines()[0],
        "sender_exit_code": sending.returncode,
        "receiver_exit_code": receiving.returncode,
        "checks": streams,
        "pass": sending.returncode == 0 and receiving.returncode == 0
                and all(streams.values()),
        "limitations": "Loopback decode check only; no end-to-end latency, LAN loss, CPU, or camera/mic measurement.",
        "sender_log_tail": send_err[-1400:],
        "receiver_log_tail": recv_err[-2800:],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("log_tail")},
                     ensure_ascii=False, indent=2))
    print(f"Registro: {output}")
    return 0 if result["pass"] else 1


def main():
    p = argparse.ArgumentParser(description="Protótipo AED: live streaming unidirecional na LAN")
    sub = p.add_subparsers(dest="action", required=True)
    send = sub.add_parser("send", help="Transmitir vídeo e áudio")
    send.add_argument("--host", required=True, help="IP do receptor na rede local")
    send.add_argument("--port", type=port, default=5000)
    send.add_argument("--source", choices=["test", "linux", "windows"], default="test")
    send.add_argument("--camera", default="/dev/video0")
    send.add_argument("--camera-size", default="640x480", help="Resolução de captura suportada pela câmera")
    send.add_argument("--microphone", default="default")
    send.add_argument("--seconds", type=int)
    receive = sub.add_parser("receive", help="Exibir a transmissão no receptor")
    receive.add_argument("--bind", default="0.0.0.0")
    receive.add_argument("--port", type=port, default=5000)
    check = sub.add_parser("selftest", help="Testar envio/decodificação na própria máquina")
    check.add_argument("--port", type=port, default=5010)
    check.add_argument("--seconds", type=int, default=8)
    check.add_argument("--output", type=Path, default=Path("results/loopback.json"))
    args = p.parse_args()
    if args.action == "selftest":
        return selftest(args.port, args.seconds, args.output)
    cmd = (receiver(args.bind, args.port) if args.action == "receive" else
           sender(args.host, args.port, args.source, args.camera, args.microphone,
                  args.seconds, args.camera_size))
    try:
        return subprocess.call(cmd)
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())

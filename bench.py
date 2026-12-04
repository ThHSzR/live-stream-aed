#!/usr/bin/env python3
"""Bounded LAN experiment. Counts UDP payloads; never changes host networking."""
import argparse
import json
from pathlib import Path
import random
import re
import resource
import socket
import subprocess
import threading
import time
from datetime import datetime, timezone

import stream


def run(args):
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        raise SystemExit(f"Refusing to overwrite {out}")
    stats = {"received_packets": 0, "received_payload_bytes": 0,
             "dropped_packets": 0, "forwarded_payload_bytes": 0}
    stop = threading.Event()
    first = last = None
    relay_error = []
    sock = forward = None
    proc = None
    viewer = None
    recording = None
    rng = random.Random(42)
    started = time.monotonic()
    usage_start = resource.getrusage(resource.RUSAGE_CHILDREN)

    def relay():
        nonlocal first, last
        try:
            while not stop.is_set():
                try:
                    packet, peer = sock.recvfrom(65535)
                except socket.timeout:
                    continue
                if args.peer and peer[0] != args.peer:
                    continue
                now = time.monotonic()
                first = now if first is None else first
                if now >= first + args.seconds:
                    break
                last = now
                stats["received_packets"] += 1
                stats["received_payload_bytes"] += len(packet)
                if rng.random() < args.loss:
                    stats["dropped_packets"] += 1
                else:
                    if recording is not None:
                        recording.write(packet)
                    forward.sendto(packet, ("127.0.0.1", args.decoder_port))
                    if args.view and viewer.poll() is None:
                        forward.sendto(packet, ("127.0.0.1", args.decoder_port + 1))
                    stats["forwarded_payload_bytes"] += len(packet)
        except OSError as exc:
            relay_error.append(str(exc))

    log_path = out.with_suffix(".log")
    progress_path = out.with_suffix(".progress")
    log = log_path.open("x")
    worker = None
    timed_out = False
    try:
        if args.mode == "receive":
            if args.record:
                recording = out.with_suffix(".ts").open("xb")
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4 * 1024 * 1024)
            sock.bind((args.bind, args.port))
            sock.settimeout(0.2)
            forward = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            cmd = stream.receiver("127.0.0.1", args.decoder_port, True, args.seconds - 2)
            # Progress timestamps refer to decoded media, not glass-to-glass latency.
            cmd[1:1] = ["-nostdin", "-nostats", "-progress", str(progress_path)]
            proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=log)
            if args.view:
                view_cmd = stream.receiver("127.0.0.1", args.decoder_port + 1)
                view_cmd[1:1] = ["-window_title", "AED - recepcao LAN", "-volume", "30"]
                viewer = subprocess.Popen(view_cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=log)
            time.sleep(0.5)
            if proc.poll() is not None or (viewer is not None and viewer.poll() is not None):
                raise SystemExit(f"Receiver failed to start; see {log_path}")
            worker = threading.Thread(target=relay, daemon=True)
            worker.start()
            print("READY", flush=True)
            deadline = time.monotonic() + args.wait
            while True:
                now = time.monotonic()
                if first is None:
                    if proc.poll() is not None:
                        break
                    if now >= deadline:
                        timed_out = True
                        break
                elif now >= first + args.seconds:
                    stop.set()
                    if proc.poll() is not None:
                        break
                    if now >= first + args.seconds + 10:
                        timed_out = True
                        break
                time.sleep(0.1)
        else:
            cmd = stream.sender(args.host, args.port, args.source, args.camera,
                                args.microphone, args.seconds)
            cmd[1:1] = ["-nostdin"]
            proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=log)
            try:
                proc.wait(timeout=args.seconds + 20)
            except subprocess.TimeoutExpired:
                timed_out = True
    finally:
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        stop.set()
        if viewer is not None and viewer.poll() is None:
            viewer.terminate()
            try:
                viewer.wait(timeout=3)
            except subprocess.TimeoutExpired:
                viewer.kill()
                viewer.wait()
        if worker:
            worker.join(timeout=2)
        for channel in (sock, forward):
            if channel:
                channel.close()
        log.close()
        if recording is not None:
            recording.close()
    end = time.monotonic()
    usage_end = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu_seconds = usage_end.ru_utime + usage_end.ru_stime - usage_start.ru_utime - usage_start.ru_stime
    log_text = log_path.read_text()
    progress = progress_path.read_text() if progress_path.exists() else ""
    frames = re.findall(r"^frame=(\d+)$", progress, re.M)
    media_us = re.findall(r"^out_time_us=(\d+)$", progress, re.M)
    media_seconds = int(media_us[-1]) / 1e6 if media_us else None
    rx_seconds = last - first if first is not None and last is not None else None
    checks = ({"video_h264": "Video: h264" in log_text,
               "audio_aac": "Audio: aac" in log_text,
               "video_decoded": stream.decoded_bytes(log_text, "video"),
               "audio_decoded": stream.decoded_bytes(log_text, "audio")}
              if args.mode == "receive" else {})
    result = {"timestamp_utc": datetime.now(timezone.utc).isoformat(),
              "mode": args.mode, "source": args.source, "duration_requested_seconds": args.seconds,
              "wall_seconds": round(end - started, 3), "media_seconds": media_seconds,
              "frames_decoded": int(frames[-1]) if frames else None,
              "ffmpeg_exit_code": proc.returncode, "timed_out": timed_out,
              "cpu_seconds": round(cpu_seconds, 3),
              "cpu_percent_one_core_over_requested_duration": round(cpu_seconds / args.seconds * 100, 2),
              "max_rss_kib": usage_end.ru_maxrss,
              "loss_requested": args.loss, "loss_seed": 42,
              "view_requested": args.view,
              "recorded_transport_stream": out.with_suffix(".ts").name if args.record else None,
              "receive_interval_seconds": rx_seconds,
              "udp_payload_mbps": round(stats["received_payload_bytes"] * 8 / rx_seconds / 1e6, 4) if rx_seconds else None,
              "relay_error": relay_error, "checks": checks, **stats,
              "pass": proc.returncode == 0 and not timed_out and not relay_error and all(checks.values()),
              "limitations": "CPU covers FFmpeg and optional FFplay; RSS is child peak. UDP payload excludes headers. Relay drops are simulated, not measured network loss. Decode frames do not measure display stalls or end-to-end latency."}
    with out.open("x") as result_file:
        json.dump(result, result_file, indent=2)
        result_file.write("\n")
    print(json.dumps(result), flush=True)
    return 0 if result["pass"] else 1


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["send", "receive"])
    p.add_argument("--output", required=True)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--bind", default="127.0.0.1")
    p.add_argument("--peer")
    p.add_argument("--view", action="store_true")
    p.add_argument("--record", action="store_true", help="Save forwarded MPEG-TS media locally")
    p.add_argument("--port", type=stream.port, default=5020)
    p.add_argument("--decoder-port", type=stream.port, default=15020)
    p.add_argument("--seconds", type=int, default=60)
    p.add_argument("--wait", type=int, default=120)
    p.add_argument("--loss", type=float, default=0)
    p.add_argument("--source", choices=["test", "linux"], default="test")
    p.add_argument("--camera", default="/dev/video0")
    p.add_argument("--microphone", default="default")
    args = p.parse_args()
    if args.seconds < 5 or args.wait < 1 or not 0 <= args.loss < 1:
        p.error("seconds >= 5, wait >= 1 and 0 <= loss < 1 required")
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())

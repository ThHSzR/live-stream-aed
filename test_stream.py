import unittest
from unittest.mock import Mock, patch
from pathlib import Path
import stream


class StreamTests(unittest.TestCase):
    def test_decode_requires_positive_summary(self):
        for log in ("Stream #0: Video: h264 Audio: aac", "video:0kB audio:0kB", "video:0KiB audio:0KiB"):
            self.assertFalse(stream.decoded_bytes(log, "video"))
            self.assertFalse(stream.decoded_bytes(log, "audio"))
        for unit in ("kB", "KiB"):
            self.assertTrue(stream.decoded_bytes(f"video:51{unit}", "video"))

    @patch("stream.ffmpeg_path", return_value="ffmpeg")
    def test_camera_capture_and_output_are_separate(self, _):
        cmd = stream.sender("127.0.0.1", 5000, "linux", "/dev/video0", "default", 6)
        self.assertEqual(cmd[cmd.index("-video_size") + 1], "640x480")
        self.assertIn("pad=640:360", cmd[cmd.index("-vf") + 1])
        self.assertIn("fps=24", cmd[cmd.index("-vf") + 1])
        self.assertEqual(cmd[cmd.index("-af") + 1], "aresample=async=1:first_pts=0")

    def test_port_bounds(self):
        for p in (1024, 65535):
            self.assertEqual(stream.port(str(p)), p)
        for p in (0, 1023, 65536):
            with self.assertRaises(Exception):
                stream.port(str(p))

    @patch("stream.time.sleep")
    @patch("stream.ffmpeg_path", return_value="ffmpeg")
    @patch("stream.subprocess.Popen")
    def test_receiver_is_cleaned_up_when_sender_cannot_start(self, popen, *_):
        receiving = Mock()
        receiving.poll.return_value = None
        popen.side_effect = [receiving, OSError("cannot start")]
        with self.assertRaises(OSError):
            stream.selftest(5010, 5, Path("unused.json"))
        receiving.kill.assert_called_once()
        receiving.communicate.assert_called_once()


if __name__ == "__main__":
    unittest.main()

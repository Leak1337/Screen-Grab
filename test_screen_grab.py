import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import requests

import storage
from uploads import upload, valid_link

URL = "https://example.org/test.png"


@patch("uploads.requests.post")
class UploadTests(unittest.TestCase):
    def test_api_hosts(self, post):
        for provider, field, result in [
            ("ImgBB", "image", "data"),
            ("Freeimage.host", "source", "image"),
        ]:
            with self.subTest(provider=provider):
                post.return_value.status_code = 200
                post.return_value.json.return_value = {result: {"url": URL}}
                self.assertEqual(upload(provider, "abc", ".png", b"test"), URL)
                kwargs = post.call_args.kwargs
                self.assertEqual(kwargs["data"]["key"], "abc")
                self.assertEqual(
                    kwargs["files"][field], ("image.png", b"test", "image/png")
                )
                self.assertFalse(kwargs["allow_redirects"])

    def test_anonymous(self, post):
        post.return_value.status_code = 200
        post.return_value.text = URL + "\n"
        self.assertEqual(upload("Catbox", "never-send", ".png", b"test"), URL)
        self.assertEqual(post.call_args.kwargs["data"], {"reqtype": "fileupload"})
        self.assertIn("fileToUpload", post.call_args.kwargs["files"])

    def test_litterbox(self, post):
        post.return_value.status_code = 200
        post.return_value.text = URL
        self.assertEqual(upload("Litterbox", "secret", ".png", b"test"), URL)
        self.assertEqual(
            post.call_args.kwargs["data"], {"reqtype": "fileupload", "time": "24h"}
        )
        self.assertIn("fileToUpload", post.call_args.kwargs["files"])

    def test_uguu(self, post):
        post.return_value.status_code = 200
        post.return_value.json.return_value = {"files": [{"url": URL}]}
        self.assertEqual(upload("Uguu", "secret", ".png", b"test"), URL)
        self.assertEqual(post.call_args.kwargs["data"], {})
        self.assertIn("files[]", post.call_args.kwargs["files"])
        post.return_value.json.return_value = {"files": []}
        with self.assertRaises(RuntimeError):
            upload("Uguu", "", ".png", b"test")

    def test_missing_key(self, post):
        with self.assertRaises(ValueError):
            upload("ImgBB", "", ".png", b"test")
        post.assert_not_called()

    def test_no_fallback(self, post):
        post.return_value.status_code = 429
        with self.assertRaisesRegex(RuntimeError, "429"):
            upload("Catbox", "", ".png", b"test")
        post.assert_called_once()

    def test_timeout_does_not_retry(self, post):
        post.side_effect = requests.Timeout()
        with self.assertRaisesRegex(RuntimeError, "timed out"):
            upload("Uguu", "", ".png", b"test")
        post.assert_called_once()

    def test_invalid_files_never_sent(self, post):
        for extension, content in [(".txt", b"test"), (".png", b"")]:
            with self.assertRaises(ValueError):
                upload("Catbox", "", extension, content)
        post.assert_not_called()

    def test_bad_response(self, post):
        post.return_value.status_code = 200
        post.return_value.json.return_value = {"data": None}
        with self.assertRaises(RuntimeError):
            upload("ImgBB", "key", ".png", b"test")
        for value in (
            "file:///tmp/test",
            "javascript:void(0)",
            None,
            "https://[",
            "https://x y",
        ):
            self.assertFalse(valid_link(value))


class StorageTests(unittest.TestCase):
    def test_corrupt_history(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "history.json"
            path.write_text("{", encoding="utf-8")
            with patch.object(storage, "HISTORY", path):
                self.assertEqual(storage.load_history(), [])

    @patch.dict(os.environ, {"IMGBB_API_KEY": ""})
    def test_default_and_saved_host(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(storage, "CONFIG", Path(folder) / "config.json"),
        ):
            self.assertEqual(storage.load_settings()["provider"], "Catbox")
            storage.write_json(
                storage.CONFIG, {"provider": "Uguu", "imgbb_api_key": "old"}
            )
            self.assertEqual(storage.load_settings()["provider"], "Uguu")

    def test_legacy_history(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "history.json"
            with patch.object(storage, "HISTORY", path):
                storage.write_json(
                    path, [None, {"url": "file:///test"}] + [{"url": URL}] * 30
                )
                entries = storage.load_history()
                self.assertEqual(len(entries), 25)
                self.assertEqual(entries[0]["provider"], "ImgBB")

    @patch.dict(os.environ, {"FREEIMAGE_API_KEY": "env"}, clear=True)
    def test_keys_are_separate(self):
        config = {"imgbb_api_key": "old", "freeimage_api_key": "saved"}
        self.assertEqual(storage.get_key(config, "ImgBB"), "old")
        self.assertEqual(storage.get_key(config, "Freeimage.host"), "env")
        self.assertEqual(storage.get_key(config, "Catbox"), "")


@unittest.skipUnless(os.getenv("SCREEN_GRAB_GUI_TEST") == "1", "Requires desktop")
class GuiTests(unittest.TestCase):
    def test_provider_change_and_capture(self):
        import screenshot_uploader_gui as gui

        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(storage, "CONFIG", Path(folder) / "config.json"),
            patch.object(storage, "HISTORY", Path(folder) / "history.json"),
            patch.dict(
                os.environ, {"IMGBB_API_KEY": "test-key", "FREEIMAGE_API_KEY": ""}
            ),
            patch.object(gui, "capture", return_value=b"test"),
            patch.object(gui, "upload", return_value=URL) as send,
        ):
            app = gui.ScreenGrab()
            try:
                app.withdraw()
                app.auto_copy.deselect()
                self.assertEqual(app.key.get(), "test-key")
                app.change_provider("Freeimage.host")
                self.assertEqual(app.key.get(), "")
                app.group.set(gui.NO_KEY)
                app.change_group(gui.NO_KEY)
                self.assertEqual(
                    app.destination.cget("values"), ["Catbox", "Uguu", "Litterbox"]
                )
                app.change_provider("Uguu")
                self.assertIn("3h", app.key_status.cget("text"))
                app.group.set(gui.WITH_KEY)
                app.change_group(gui.WITH_KEY)
                self.assertEqual(app.provider, "Freeimage.host")
                app.change_provider("ImgBB")
                app.group.set(gui.NO_KEY)
                app.change_group(gui.NO_KEY)
                self.assertEqual(app.provider, "Uguu")
                self.assertEqual(app.key.get(), "")
                app.change_provider("Catbox")
                app.start_capture()
                app.after(1200, app.quit)
                app.mainloop()
                send.assert_called_once_with("Catbox", "", ".png", b"test")
                self.assertFalse(app.busy)
                self.assertEqual(storage.load_history()[0]["url"], URL)
                self.assertEqual(storage.load_settings()["provider"], "Catbox")
            finally:
                app.destroy()

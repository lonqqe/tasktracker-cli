"""Проверки конфигурации logging."""
import logging
import tempfile
import unittest
from pathlib import Path
from tasktracker.logger import setup_logging


class TestLogging(unittest.TestCase):
    def tearDown(self):
        logger = logging.getLogger("tasktracker")
        for handler in list(logger.handlers):
            logger.removeHandler(handler)
            handler.close()

    def test_writes_to_file_and_appends(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "logs" / "app.log"
            logger = setup_logging(path, verbose=False)
            logger.debug("debug-entry")
            logger.info("info-entry")
            setup_logging(path, verbose=True).warning("warning-entry")
            content = path.read_text(encoding="utf-8")
            self.assertIn("[DEBUG] debug-entry", content)
            self.assertIn("[INFO] info-entry", content)
            self.assertIn("[WARNING] warning-entry", content)
            self.assertEqual(len(logging.getLogger("tasktracker").handlers), 2)

    def test_console_level_switches(self):
        with tempfile.TemporaryDirectory() as directory:
            logger = setup_logging(Path(directory) / "app.log", verbose=False)
            console = next(h for h in logger.handlers if isinstance(h, logging.StreamHandler)
                           and not isinstance(h, logging.FileHandler))
            self.assertEqual(console.level, logging.INFO)
            setup_logging(Path(directory) / "app.log", verbose=True)
            console = next(h for h in logger.handlers if isinstance(h, logging.StreamHandler)
                           and not isinstance(h, logging.FileHandler))
            self.assertEqual(console.level, logging.DEBUG)


if __name__ == "__main__":
    unittest.main()

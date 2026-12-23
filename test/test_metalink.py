import unittest

from d3a_fsspec import metalink


class TestMetalinkParsing(unittest.TestCase):
    def test_parse_valid_document(self):
        xml = """<?xml version="1.0" encoding="utf-8"?>
        <metalink xmlns="urn:ietf:params:xml:ns:metalink">
          <file name="data/file.txt">
            <url>https://example.com/file.txt</url>
          </file>
        </metalink>"""
        document = metalink.parse_metalink_document(xml)
        self.assertEqual(
            document,
            metalink.MetalinkDocument(
                files=[
                    metalink.MetalinkFile(
                        name="data/file.txt",
                        urls=["https://example.com/file.txt"],
                    )
                ]
            ),
        )

    def test_wrong_root_raises(self):
        xml = '<notmetalink xmlns="urn:ietf:params:xml:ns:metalink"/>'
        with self.assertRaisesRegex(ValueError, "Not a Metalink file"):
            metalink.parse_metalink_document(xml)

    def test_no_file_entries_raises(self):
        xml = '<metalink xmlns="urn:ietf:params:xml:ns:metalink"></metalink>'
        message = r"No <file> entries found in Metalink file"
        with self.assertRaisesRegex(ValueError, message):
            metalink.parse_metalink_document(xml)

    def test_no_url_entries_raises(self):
        xml = """<?xml version="1.0" encoding="utf-8"?>
        <metalink xmlns="urn:ietf:params:xml:ns:metalink">
          <file name="data/file.txt"></file>
        </metalink>"""
        message = r"No <url> entries found in <file>"
        with self.assertRaisesRegex(ValueError, message):
            metalink.parse_metalink_document(xml)

    def test_no_file_name_raises(self):
        xml = """<?xml version="1.0" encoding="utf-8"?>
        <metalink xmlns="urn:ietf:params:xml:ns:metalink">
          <file>
            <url>https://example.com/file.txt</url>
          </file>
        </metalink>"""
        message = r"No name attribute on <file>"
        with self.assertRaisesRegex(ValueError, message):
            metalink.parse_metalink_document(xml)

    def test_illegal_file_path_raises(self):
        for path in (
            "",
            ".",
            "..",
            "/",
            "//",
            "/a",
            "./a",
            "../a",
            "a/",
            "a/.",
            "a/..",
            "a//b",
            "a/./b",
            "a/../b",
        ):
            xml = f"""<metalink xmlns="urn:ietf:params:xml:ns:metalink">
              <file name="{path}"><url>https://example.com/file.txt</url></file>
            </metalink>"""
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, "Illegal file path"):
                    metalink.parse_metalink_document(xml)

    def test_legal_file_path(self):
        for path in ("...", "a", ".a", "..a", "a.", "a..", "ab", "a.b", "a..b"):
            xml = f"""<metalink xmlns="urn:ietf:params:xml:ns:metalink">
              <file name="{path}"><url>https://example.com/file.txt</url></file>
            </metalink>"""
            with self.subTest(path=path):
                metalink.parse_metalink_document(xml)

"""
Mddoc Paste - Background Windows tool
Converts Markdown in clipboard to Word-compatible HTML (CF_HTML) on Ctrl+Alt+V.
"""

import time
import keyboard
import win32clipboard
import win32con
import markdown
from markdown.extensions.tables import TableExtension
from markdown.extensions.fenced_code import FencedCodeExtension
from markdown.extensions.codehilite import CodeHiliteExtension


# ---------------------------------------------------------------------------
# CF_HTML helpers
# ---------------------------------------------------------------------------

def make_cf_html(html_body: str) -> bytes:
    """
    Wrap an HTML fragment in the CF_HTML clipboard envelope that Windows
    (and MS Word / Google Docs) expects.
    Reference: https://docs.microsoft.com/en-us/windows/win32/dataxchg/html-clipboard-format
    """
    MARKER = "00000000"
    header = (
        "Version:0.9\r\n"
        f"StartHTML:{MARKER}\r\n"
        f"EndHTML:{MARKER}\r\n"
        f"StartFragment:{MARKER}\r\n"
        f"EndFragment:{MARKER}\r\n"
    )
    prefix = (
        '<html>\r\n<body>\r\n'
        '<!--StartFragment-->'
    )
    suffix = (
        '<!--EndFragment-->\r\n'
        '</body>\r\n</html>'
    )

    full = header + prefix + html_body + suffix

    start_html   = len(header.encode("utf-8"))
    start_frag   = len((header + prefix).encode("utf-8"))
    end_frag     = len((header + prefix + html_body).encode("utf-8"))
    end_html     = len(full.encode("utf-8"))

    # Patch the placeholder offsets (8-digit zero-padded)
    full = full.replace(MARKER, "", 0)  # no-op guard
    pieces = full.split(MARKER)
    # pieces[0]  ...StartHTML:
    # pieces[1]  \r\nEndHTML:
    # pieces[2]  \r\nStartFragment:
    # pieces[3]  \r\nEndFragment:
    # pieces[4]  rest

    full = (
        f"Version:0.9\r\n"
        f"StartHTML:{start_html:08d}\r\n"
        f"EndHTML:{end_html:08d}\r\n"
        f"StartFragment:{start_frag:08d}\r\n"
        f"EndFragment:{end_frag:08d}\r\n"
        + prefix + html_body + suffix
    )

    return full.encode("utf-8")


# ---------------------------------------------------------------------------
# CSS for nice-looking pasted content
# ---------------------------------------------------------------------------

PASTE_CSS = """
<style>
    body { font-family: Calibri, Arial, sans-serif; font-size: 11pt; line-height: 1.5; color: #222; }
    h1 { font-size: 18pt; font-weight: bold; margin: 12pt 0 6pt 0; }
    h2 { font-size: 15pt; font-weight: bold; margin: 10pt 0 5pt 0; }
    h3 { font-size: 13pt; font-weight: bold; margin: 8pt 0 4pt 0; }
    h4 { font-size: 11pt; font-weight: bold; margin: 6pt 0 3pt 0; }
    code { font-family: Consolas, 'Courier New', monospace; background-color: #f4f4f4; padding: 1px 4px; border-radius: 3px; font-size: 10pt; }
    pre  { font-family: Consolas, 'Courier New', monospace; background-color: #f4f4f4; padding: 8px 12px; border-radius: 4px; font-size: 10pt; white-space: pre-wrap; border: 1px solid #ddd; }
    pre code { background: none; padding: 0; }
    blockquote { border-left: 3px solid #ccc; margin: 6pt 0; padding: 4pt 12pt; color: #555; }
    table { border-collapse: collapse; margin: 8pt 0; }
    th, td { border: 1px solid #bbb; padding: 4pt 8pt; }
    th { background-color: #e9e9e9; font-weight: bold; }
    ul, ol { margin: 4pt 0 4pt 20pt; }
    li { margin: 2pt 0; }
    a { color: #0563C1; text-decoration: underline; }
    hr { border: none; border-top: 1px solid #ccc; margin: 10pt 0; }
    strong { font-weight: bold; }
    em { font-style: italic; }
</style>
"""


# ---------------------------------------------------------------------------
# Core conversion
# ---------------------------------------------------------------------------

def md_to_cf_html(md_text: str) -> bytes:
    """Convert Markdown text to CF_HTML bytes ready for the clipboard."""
    extensions = [
        TableExtension(),
        FencedCodeExtension(),
        CodeHiliteExtension(noclasses=True, guess_lang=False),
        'nl2br',
        'sane_lists',
    ]
    html_body = markdown.markdown(md_text, extensions=extensions)
    html_body = PASTE_CSS + html_body
    return make_cf_html(html_body)


# ---------------------------------------------------------------------------
# Clipboard read / write
# ---------------------------------------------------------------------------

def get_clipboard_text() -> str | None:
    """Return plain-text content from the clipboard, or None."""
    try:
        win32clipboard.OpenClipboard()
        if win32clipboard.IsClipboardFormatAvailable(win32con.CF_UNICODETEXT):
            data = win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
            return data
        return None
    except Exception:
        return None
    finally:
        try:
            win32clipboard.CloseClipboard()
        except Exception:
            pass


def set_clipboard_html(cf_html_bytes: bytes, plain_fallback: str) -> bool:
    """Write CF_HTML (and a plain-text fallback) to the clipboard."""
    CF_HTML = win32clipboard.RegisterClipboardFormat("HTML Format")
    try:
        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(CF_HTML, cf_html_bytes)
        # Also keep plain text so Ctrl+V still works in plain editors
        win32clipboard.SetClipboardData(
            win32con.CF_UNICODETEXT, plain_fallback
        )
        return True
    except Exception:
        return False
    finally:
        try:
            win32clipboard.CloseClipboard()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Hotkey handler
# ---------------------------------------------------------------------------

def on_hotkey():
    """Called when Ctrl+Alt+V is pressed."""
    md_text = get_clipboard_text()
    if not md_text:
        return

    cf_html = md_to_cf_html(md_text)
    if not set_clipboard_html(cf_html, md_text):
        return

    # Small delay to let the clipboard settle, then simulate Ctrl+V
    time.sleep(0.05)
    keyboard.send("ctrl+v")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    keyboard.add_hotkey("ctrl+alt+v", on_hotkey, suppress=True)
    # Block forever – the tool runs silently in the background
    keyboard.wait()


if __name__ == "__main__":
    main()

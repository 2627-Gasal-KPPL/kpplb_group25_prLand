"""Opens a PR page in the web browser."""
import subprocess
import sys

TIMEOUT_SECONDS = 10
# webbrowser.open lets the browser write its log into this terminal, which breaks
# the screen. So another Python process opens the page, with its output thrown away.
OPEN_PAGE = "import sys, webbrowser; sys.exit(0 if webbrowser.open(sys.argv[1]) else 1)"


def open_page(number, url):
    """R3: open the page and return the answer for the user."""
    try:
        result = subprocess.run([sys.executable, "-c", OPEN_PAGE, url],
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, timeout=TIMEOUT_SECONDS, check=False)
        page_opened = result.returncode == 0
    except subprocess.TimeoutExpired:
        page_opened = False
    if page_opened:
        return f"Opened PR {number} in the browser"
    return f"Cannot open the browser. Link: {url}"

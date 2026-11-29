import html
import os
import secrets
import sqlite3
import string
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8000"))
DB_PATH = os.environ.get("DATABASE_PATH", "urls.db")

ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 6


def init_db(db_path: str = DB_PATH) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                original_url TEXT NOT NULL,
                clicks INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def normalize_and_validate_url(raw_url: str) -> str | None:
    cleaned = raw_url.strip()
    if not cleaned:
        return None
    if not cleaned.startswith(("http://", "https://")):
        cleaned = "https://" + cleaned
    parsed = urlparse(cleaned)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return None
    return cleaned


def generate_unique_code(conn: sqlite3.Connection) -> str:
    while True:
        code = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))
        row = conn.execute("SELECT 1 FROM urls WHERE code = ?", (code,)).fetchone()
        if row is None:
            return code


def render_page(
    base_url: str,
    rows: list[tuple[str, str, int]],
    short_url: str | None = None,
    error: str | None = None,
) -> str:
    error_html = f'<div class="error">{html.escape(error)}</div>' if error else ""

    if short_url:
        escaped_short = html.escape(short_url)
        result_html = (
            f'<div class="result">Short URL: '
            f'<a href="{escaped_short}" target="_blank" rel="noopener noreferrer">{escaped_short}</a>'
            f"</div>"
        )
    else:
        result_html = ""

    if rows:
        table_rows = []
        for code, original_url, clicks in rows:
            full_short = f"{base_url}/{code}"
            table_rows.append(
                "<tr>"
                f'<td><a href="/{html.escape(code)}" target="_blank" rel="noopener noreferrer">{html.escape(full_short)}</a></td>'
                f"<td>{html.escape(original_url)}</td>"
                f"<td>{clicks}</td>"
                "</tr>"
            )
        tbody_html = "\n".join(table_rows)
    else:
        tbody_html = '<tr><td colspan="3">No links shortened yet.</td></tr>'

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Python URL Shortener</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 720px; margin: 40px auto; padding: 0 16px; color: #1f2937; }}
    form {{ display: flex; gap: 8px; margin-bottom: 24px; }}
    input[type="text"] {{ flex: 1; padding: 10px 12px; font-size: 16px; border: 1px solid #cbd5e1; border-radius: 6px; }}
    button {{ padding: 10px 18px; font-size: 16px; background: #2563eb; color: #fff; border: 0; border-radius: 6px; cursor: pointer; }}
    button:hover {{ background: #1d4ed8; }}
    .error {{ color: #b91c1c; background: #fef2f2; padding: 10px 12px; border-radius: 6px; margin-bottom: 16px; }}
    .result {{ background: #eff6ff; border: 1px solid #bfdbfe; padding: 14px; border-radius: 6px; margin-bottom: 24px; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{ text-align: left; padding: 10px 8px; border-bottom: 1px solid #e2e8f0; word-break: break-all; }}
    th {{ font-size: 13px; text-transform: uppercase; color: #64748b; }}
  </style>
</head>
<body>
  <h1>Python URL Shortener</h1>
  <form method="post" action="/shorten">
    <input type="text" name="url" placeholder="https://example.com/very/long/link" required>
    <button type="submit">Shorten</button>
  </form>
  {error_html}
  {result_html}
  <h2>Recent Links</h2>
  <table>
    <thead>
      <tr>
        <th>Short Link</th>
        <th>Target URL</th>
        <th>Clicks</th>
      </tr>
    </thead>
    <tbody>
      {tbody_html}
    </tbody>
  </table>
</body>
</html>
"""


class ShortenerHandler(BaseHTTPRequestHandler):
    def _base_url(self) -> str:
        host_header = self.headers.get("Host", f"{HOST}:{PORT}")
        return f"http://{host_header}"

    def _send_html(self, content: str, status_code: int = 200) -> None:
        encoded = content.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def _send_text(self, message: str, status_code: int = 404) -> None:
        encoded = message.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def _recent_rows(self, conn: sqlite3.Connection) -> list[tuple[str, str, int]]:
        return conn.execute(
            "SELECT code, original_url, clicks FROM urls ORDER BY id DESC LIMIT 25"
        ).fetchall()

    def do_GET(self) -> None:
        parsed_path = urlparse(self.path).path
        code = parsed_path.lstrip("/")

        with sqlite3.connect(DB_PATH) as conn:
            if code == "":
                page = render_page(self._base_url(), self._recent_rows(conn))
                self._send_html(page, 200)
                return

            row = conn.execute(
                "SELECT original_url FROM urls WHERE code = ?", (code,)
            ).fetchone()
            if row is None:
                self._send_text("Short URL not found.", 404)
                return

            conn.execute("UPDATE urls SET clicks = clicks + 1 WHERE code = ?", (code,))
            conn.commit()
            self.send_response(302)
            self.send_header("Location", row[0])
            self.end_headers()

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/shorten":
            self._send_text("Not found.", 404)
            return

        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8", errors="replace")
        form_data = parse_qs(body)
        raw_url = form_data.get("url", [""])[0]
        valid_url = normalize_and_validate_url(raw_url)

        with sqlite3.connect(DB_PATH) as conn:
            if not valid_url:
                page = render_page(
                    self._base_url(),
                    self._recent_rows(conn),
                    error="Please enter a valid http:// or https:// URL.",
                )
                self._send_html(page, 400)
                return

            existing = conn.execute(
                "SELECT code FROM urls WHERE original_url = ?", (valid_url,)
            ).fetchone()
            if existing:
                code = existing[0]
            else:
                code = generate_unique_code(conn)
                conn.execute(
                    "INSERT INTO urls (code, original_url) VALUES (?, ?)",
                    (code, valid_url),
                )
                conn.commit()

            short_url = f"{self._base_url()}/{code}"
            page = render_page(
                self._base_url(),
                self._recent_rows(conn),
                short_url=short_url,
            )
            self._send_html(page, 200)


def main() -> None:
    init_db(DB_PATH)
    server = ThreadingHTTPServer((HOST, PORT), ShortenerHandler)
    print(f"Running URL shortener at http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

"""JIZURA Local Studio Server - SQLite Backend & Static File Server.
Zero external dependencies (uses standard library http.server, sqlite3, json, os).
"""

import sys
import os
import re
import json
import sqlite3
import hashlib
import uuid
import mimetypes
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Set directory to project root
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT_DIR)

DATA_DIR = os.path.join(ROOT_DIR, 'data')
AUDIO_DIR = os.path.join(DATA_DIR, 'audio')
DB_PATH = os.path.join(DATA_DIR, 'jizura.db')

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL DEFAULT '',
            artist TEXT DEFAULT '',
            audio_name TEXT DEFAULT '',
            duration REAL DEFAULT 0,
            bpm REAL DEFAULT 0,
            lyrics TEXT DEFAULT '',
            data_json TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now', 'localtime')),
            updated_at TEXT DEFAULT (datetime('now', 'localtime'))
        );

        CREATE TABLE IF NOT EXISTS project_audio (
            project_id TEXT PRIMARY KEY REFERENCES projects(id) ON DELETE CASCADE,
            filename TEXT NOT NULL,
            file_path TEXT NOT NULL,
            mime_type TEXT DEFAULT 'audio/mpeg',
            file_size INTEGER DEFAULT 0,
            updated_at TEXT DEFAULT (datetime('now', 'localtime'))
        );

        CREATE TABLE IF NOT EXISTS ai_alignment_cache (
            audio_hash TEXT NOT NULL,
            lyrics_hash TEXT NOT NULL,
            result_json TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now', 'localtime')),
            PRIMARY KEY (audio_hash, lyrics_hash)
        );

        CREATE INDEX IF NOT EXISTS idx_projects_updated ON projects(updated_at DESC);
        """)


init_db()


class StudioRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT_DIR, **kwargs)

    # Disable annoying request logging spam in console if needed, or keep clean
    def log_message(self, format, *args):
        # Keep API logs clean
        msg = format % args
        if '/api/' in msg:
            sys.stdout.write(f"[API] {msg}\n")
        elif ' 404 ' in msg or ' 500 ' in msg:
            sys.stderr.write(f"[ERR] {msg}\n")
        else:
            # quiet static file logs
            pass

    def send_json(self, status_code, data):
        payload = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(payload)))
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-Audio-Filename, Range')
        self.end_headers()
        self.wfile.write(payload)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-Audio-Filename, Range')
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip('/')

        # API routing
        if path == '/api/status':
            self.handle_api_status()
            return

        if path == '/api/projects':
            self.handle_api_list_projects()
            return

        # /api/projects/<id>
        m_proj = re.match(r'^/api/projects/([^/]+)$', path)
        if m_proj:
            project_id = m_proj.group(1)
            self.handle_api_get_project(project_id)
            return

        # /api/projects/<id>/audio
        m_audio = re.match(r'^/api/projects/([^/]+)/audio$', path)
        if m_audio:
            project_id = m_audio.group(1)
            self.handle_api_get_audio(project_id)
            return

        # Default static file handler
        super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip('/')

        if path == '/api/projects':
            self.handle_api_save_project()
            return

        m_dup = re.match(r'^/api/projects/([^/]+)/duplicate$', path)
        if m_dup:
            project_id = m_dup.group(1)
            self.handle_api_duplicate_project(project_id)
            return

        m_audio = re.match(r'^/api/projects/([^/]+)/audio$', path)
        if m_audio:
            project_id = m_audio.group(1)
            self.handle_api_upload_audio(project_id)
            return

        if path == '/api/ai_cache/lookup':
            self.handle_api_ai_cache_lookup()
            return

        if path == '/api/ai_cache/store':
            self.handle_api_ai_cache_store()
            return

        self.send_json(404, {'error': 'API endpoint not found'})

    def do_PUT(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip('/')
        m_proj = re.match(r'^/api/projects/([^/]+)$', path)
        if m_proj:
            project_id = m_proj.group(1)
            self.handle_api_save_project(project_id)
            return
        self.send_json(404, {'error': 'Not found'})

    def do_DELETE(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip('/')

        m_proj = re.match(r'^/api/projects/([^/]+)$', path)
        if m_proj:
            project_id = m_proj.group(1)
            self.handle_api_delete_project(project_id)
            return

        m_audio = re.match(r'^/api/projects/([^/]+)/audio$', path)
        if m_audio:
            project_id = m_audio.group(1)
            self.handle_api_delete_audio(project_id)
            return

        self.send_json(404, {'error': 'Not found'})

    # ---------------- API HANDLERS ---------------- #

    def handle_api_status(self):
        with get_db() as conn:
            cur = conn.execute("SELECT COUNT(*) AS c FROM projects")
            count = cur.fetchone()['c']
        self.send_json(200, {
            'status': 'ok',
            'version': 'studio-sqlite-1.0',
            'db': DB_PATH,
            'projects_count': count
        })

    def handle_api_list_projects(self):
        with get_db() as conn:
            cur = conn.execute("""
                SELECT p.id, p.title, p.artist, p.audio_name, p.duration, p.bpm, p.created_at, p.updated_at,
                       (pa.project_id IS NOT NULL) AS has_audio
                FROM projects p
                LEFT JOIN project_audio pa ON p.id = pa.project_id
                ORDER BY p.updated_at DESC
            """)
            rows = [dict(r) for r in cur.fetchall()]
        self.send_json(200, rows)

    def handle_api_get_project(self, project_id):
        with get_db() as conn:
            cur = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
            row = cur.fetchone()
            if not row:
                self.send_json(404, {'error': f'Project not found: {project_id}'})
                return
            data = dict(row)
            try:
                data['project'] = json.loads(data['data_json'])
            except Exception:
                data['project'] = None
            del data['data_json']

            cur_a = conn.execute("SELECT filename, file_size, mime_type FROM project_audio WHERE project_id = ?", (project_id,))
            audio_row = cur_a.fetchone()
            data['audio_meta'] = dict(audio_row) if audio_row else None

        self.send_json(200, data)

    def handle_api_save_project(self, specific_id=None):
        try:
            content_len = int(self.headers.get('Content-Length', 0))
            raw = self.rfile.read(content_len).decode('utf-8')
            payload = json.loads(raw)
        except Exception as e:
            self.send_json(400, {'error': f'Invalid JSON payload: {str(e)}'})
            return

        project_id = specific_id or payload.get('id')
        if not project_id:
            project_id = str(uuid.uuid4())

        title = payload.get('title') or ''
        artist = payload.get('artist') or ''
        audio_name = payload.get('audio_name') or ''
        duration = float(payload.get('duration') or 0)
        bpm = float(payload.get('bpm') or 0)
        lyrics = payload.get('lyrics') or ''

        # Extract project state dict
        project_data = payload.get('data') or payload.get('project') or payload
        data_json = json.dumps(project_data, ensure_ascii=False)

        # If title/artist not explicitly passed in payload top-level, try extract from project_data
        if not title and isinstance(project_data, dict):
            title = project_data.get('songTitle') or project_data.get('title') or ''
        if not artist and isinstance(project_data, dict):
            artist = project_data.get('songArtist') or project_data.get('artist') or ''
        if not audio_name and isinstance(project_data, dict):
            audio_name = project_data.get('audioName') or ''
        if not lyrics and isinstance(project_data, dict):
            lyrics = project_data.get('lyrics') or ''

        with get_db() as conn:
            conn.execute("""
                INSERT INTO projects (id, title, artist, audio_name, duration, bpm, lyrics, data_json, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now', 'localtime'))
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    artist = excluded.artist,
                    audio_name = excluded.audio_name,
                    duration = excluded.duration,
                    bpm = excluded.bpm,
                    lyrics = excluded.lyrics,
                    data_json = excluded.data_json,
                    updated_at = datetime('now', 'localtime')
            """, (project_id, title, artist, audio_name, duration, bpm, lyrics, data_json))

            cur = conn.execute("SELECT updated_at FROM projects WHERE id = ?", (project_id,))
            updated_at = cur.fetchone()['updated_at']

        self.send_json(200, {'ok': True, 'id': project_id, 'updated_at': updated_at, 'title': title})

    def handle_api_duplicate_project(self, project_id):
        new_id = str(uuid.uuid4())
        with get_db() as conn:
            cur = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
            orig = cur.fetchone()
            if not orig:
                self.send_json(404, {'error': 'Original project not found'})
                return

            new_title = (orig['title'] or 'Dự án') + ' (Bản sao)'
            orig_data = json.loads(orig['data_json'])
            if isinstance(orig_data, dict):
                orig_data['songTitle'] = new_title

            conn.execute("""
                INSERT INTO projects (id, title, artist, audio_name, duration, bpm, lyrics, data_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (new_id, new_title, orig['artist'], orig['audio_name'], orig['duration'], orig['bpm'], orig['lyrics'], json.dumps(orig_data, ensure_ascii=False)))

            # If project had an audio file, copy audio file for the duplicate
            cur_a = conn.execute("SELECT * FROM project_audio WHERE project_id = ?", (project_id,))
            orig_audio = cur_a.fetchone()
            if orig_audio:
                orig_path = os.path.join(DATA_DIR, orig_audio['file_path'])
                if os.path.exists(orig_path):
                    ext = os.path.splitext(orig_audio['filename'])[1]
                    new_rel = os.path.join('audio', f"{new_id}{ext}").replace('\\', '/')
                    new_full = os.path.join(DATA_DIR, new_rel)
                    try:
                        import shutil
                        shutil.copy2(orig_path, new_full)
                        conn.execute("""
                            INSERT INTO project_audio (project_id, filename, file_path, mime_type, file_size)
                            VALUES (?, ?, ?, ?, ?)
                        """, (new_id, orig_audio['filename'], new_rel, orig_audio['mime_type'], orig_audio['file_size']))
                    except Exception as e:
                        print(f"Error copying audio file for duplicate: {e}")

        self.send_json(200, {'ok': True, 'id': new_id, 'title': new_title})

    def handle_api_delete_project(self, project_id):
        with get_db() as conn:
            cur_a = conn.execute("SELECT file_path FROM project_audio WHERE project_id = ?", (project_id,))
            row = cur_a.fetchone()
            if row:
                full_path = os.path.join(DATA_DIR, row['file_path'])
                if os.path.exists(full_path):
                    try:
                        os.remove(full_path)
                    except Exception as e:
                        print(f"Could not remove audio file: {e}")

            conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        self.send_json(200, {'ok': True, 'id': project_id})

    def handle_api_get_audio(self, project_id):
        with get_db() as conn:
            cur = conn.execute("SELECT * FROM project_audio WHERE project_id = ?", (project_id,))
            audio_row = cur.fetchone()
            if not audio_row:
                self.send_json(404, {'error': 'No audio file associated with this project'})
                return

        file_path = os.path.join(DATA_DIR, audio_row['file_path'])
        if not os.path.exists(file_path):
            self.send_json(404, {'error': 'Audio file missing from disk'})
            return

        file_size = os.path.getsize(file_path)
        mime = audio_row['mime_type'] or mimetypes.guess_type(file_path)[0] or 'audio/mpeg'

        # Check Range header for HTTP 206 Partial Content (Audio seeking)
        range_header = self.headers.get('Range')
        if range_header:
            match = re.match(r'bytes=(\d+)-(\d*)', range_header)
            if match:
                start = int(match.group(1))
                end = int(match.group(2)) if match.group(2) else file_size - 1
                if start >= file_size or end >= file_size:
                    self.send_response(416)
                    self.send_header('Content-Range', f'bytes */{file_size}')
                    self.end_headers()
                    return
                length = end - start + 1
                self.send_response(206)
                self.send_header('Content-Type', mime)
                self.send_header('Content-Range', f'bytes {start}-{end}/{file_size}')
                self.send_header('Content-Length', str(length))
                self.send_header('Accept-Ranges', 'bytes')
                self.send_header('Cache-Control', 'public, max-age=3600')
                self.end_headers()
                with open(file_path, 'rb') as f:
                    f.seek(start)
                    self.wfile.write(f.read(length))
                return

        # Full file response
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(file_size))
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Cache-Control', 'public, max-age=3600')
        self.end_headers()
        with open(file_path, 'rb') as f:
            while chunk := f.read(65536):
                self.wfile.write(chunk)

    def handle_api_upload_audio(self, project_id):
        # Supports direct binary stream with headers: Content-Type, X-Audio-Filename
        content_len = int(self.headers.get('Content-Length', 0))
        if content_len <= 0:
            self.send_json(400, {'error': 'Empty upload payload'})
            return

        filename = self.headers.get('X-Audio-Filename', 'song.mp3')
        # Clean filename
        filename = os.path.basename(filename)
        ext = os.path.splitext(filename)[1] or '.mp3'
        mime = self.headers.get('Content-Type') or mimetypes.guess_type(filename)[0] or 'audio/mpeg'

        # Store in data/audio/<project_id><ext>
        safe_rel_path = os.path.join('audio', f"{project_id}{ext}").replace('\\', '/')
        dest_path = os.path.join(DATA_DIR, safe_rel_path)

        with open(dest_path, 'wb') as f:
            bytes_left = content_len
            while bytes_left > 0:
                chunk = self.rfile.read(min(bytes_left, 65536))
                if not chunk:
                    break
                f.write(chunk)
                bytes_left -= len(chunk)

        actual_size = os.path.getsize(dest_path)

        with get_db() as conn:
            conn.execute("""
                INSERT INTO project_audio (project_id, filename, file_path, mime_type, file_size, updated_at)
                VALUES (?, ?, ?, ?, ?, datetime('now', 'localtime'))
                ON CONFLICT(project_id) DO UPDATE SET
                    filename = excluded.filename,
                    file_path = excluded.file_path,
                    mime_type = excluded.mime_type,
                    file_size = excluded.file_size,
                    updated_at = datetime('now', 'localtime')
            """, (project_id, filename, safe_rel_path, mime, actual_size))

            conn.execute("UPDATE projects SET audio_name = ?, updated_at = datetime('now', 'localtime') WHERE id = ?", (filename, project_id))

        self.send_json(200, {
            'ok': True,
            'filename': filename,
            'file_size': actual_size,
            'mime_type': mime
        })

    def handle_api_delete_audio(self, project_id):
        with get_db() as conn:
            cur = conn.execute("SELECT file_path FROM project_audio WHERE project_id = ?", (project_id,))
            row = cur.fetchone()
            if row:
                full_path = os.path.join(DATA_DIR, row['file_path'])
                if os.path.exists(full_path):
                    try:
                        os.remove(full_path)
                    except Exception:
                        pass
            conn.execute("DELETE FROM project_audio WHERE project_id = ?", (project_id,))
            conn.execute("UPDATE projects SET audio_name = '' WHERE id = ?", (project_id,))
        self.send_json(200, {'ok': True})

    def handle_api_ai_cache_lookup(self):
        try:
            content_len = int(self.headers.get('Content-Length', 0))
            raw = self.rfile.read(content_len).decode('utf-8')
            payload = json.loads(raw)
            audio_hash = payload['audio_hash']
            lyrics_hash = payload['lyrics_hash']
        except Exception as e:
            self.send_json(400, {'error': f'Invalid lookup request: {str(e)}'})
            return

        with get_db() as conn:
            cur = conn.execute("SELECT result_json, created_at FROM ai_alignment_cache WHERE audio_hash = ? AND lyrics_hash = ?", (audio_hash, lyrics_hash))
            row = cur.fetchone()
            if not row:
                self.send_json(200, {'found': False})
                return

            try:
                res_data = json.loads(row['result_json'])
            except Exception:
                res_data = None

            self.send_json(200, {
                'found': True,
                'data': res_data,
                'cached_at': row['created_at']
            })

    def handle_api_ai_cache_store(self):
        try:
            content_len = int(self.headers.get('Content-Length', 0))
            raw = self.rfile.read(content_len).decode('utf-8')
            payload = json.loads(raw)
            audio_hash = payload['audio_hash']
            lyrics_hash = payload['lyrics_hash']
            result_data = payload['data']
        except Exception as e:
            self.send_json(400, {'error': f'Invalid store request: {str(e)}'})
            return

        res_json = json.dumps(result_data, ensure_ascii=False)
        with get_db() as conn:
            conn.execute("""
                INSERT INTO ai_alignment_cache (audio_hash, lyrics_hash, result_json, created_at)
                VALUES (?, ?, ?, datetime('now', 'localtime'))
                ON CONFLICT(audio_hash, lyrics_hash) DO UPDATE SET
                    result_json = excluded.result_json,
                    created_at = datetime('now', 'localtime')
            """, (audio_hash, lyrics_hash, res_json))

        self.send_json(200, {'ok': True})


class StudioServer(HTTPServer):
    # On Windows, keep False to prevent port shadowing by another process.
    # On Linux/POSIX, set True so systemctl restart doesn't get blocked by TIME_WAIT sockets.
    allow_reuse_address = (os.name != 'nt')


def run_server(initial_port=8765, host=None):
    if host is None:
        host = '127.0.0.1' if os.name == 'nt' else '0.0.0.0'
    port = initial_port
    max_tries = 10
    httpd = None
    for p in range(port, port + max_tries):
        try:
            httpd = StudioServer((host, p), StudioRequestHandler)
            port = p
            break
        except OSError as e:
            print(f"[NOTE] Port {p} is in use on {host} ({e}). Trying next port...")
            sys.stdout.flush()
            continue

    if not httpd:
        print(f"[ERROR] Could not bind to any port in range {initial_port}..{initial_port + max_tries - 1} on {host}")
        sys.stdout.flush()
        sys.exit(1)

    display_host = 'localhost' if host in ('127.0.0.1', '0.0.0.0') else host
    print("=" * 60)
    print(f"  JIZURA Studio Server running on http://{display_host}:{port}/ (bound to {host})")
    print(f"  Vietnamese app: http://{display_host}:{port}/vi/")
    print(f"  English app:    http://{display_host}:{port}/en/")
    print(f"  Database:       {DB_PATH}")
    print(f"  Audio storage:  {AUDIO_DIR}")
    print("=" * 60)
    sys.stdout.flush()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server...")
        httpd.server_close()


if __name__ == '__main__':
    port = 8765
    host = None
    for arg in sys.argv[1:]:
        if arg.isdigit():
            port = int(arg)
        elif '.' in arg or ':' in arg or arg in ('localhost', '0.0.0.0', '127.0.0.1'):
            host = arg
    run_server(port, host)

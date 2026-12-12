"""Automated tests for JIZURA Local Studio Server and SQLite Backend."""

import os
import sys
import time
import json
import urllib.request
import urllib.error
import threading
from http.server import HTTPServer

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT_DIR)
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from server.local_server import StudioRequestHandler, init_db, DB_PATH, get_db

TEST_PORT = 8769
BASE_URL = f"http://127.0.0.1:{TEST_PORT}"


def start_test_server():
    server = HTTPServer(('127.0.0.1', TEST_PORT), StudioRequestHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.5)
    return server


def http_req(path, method='GET', data=None, headers=None):
    url = f"{BASE_URL}{path}"
    req_headers = headers or {}
    req_data = None
    if data is not None:
        if isinstance(data, (dict, list)):
            req_data = json.dumps(data).encode('utf-8')
            if 'Content-Type' not in req_headers:
                req_headers['Content-Type'] = 'application/json'
        elif isinstance(data, bytes):
            req_data = data
        elif isinstance(data, str):
            req_data = data.encode('utf-8')

    req = urllib.request.Request(url, data=req_data, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            content = resp.read()
            code = resp.status
            resp_headers = dict(resp.headers)
            try:
                parsed = json.loads(content.decode('utf-8'))
            except Exception:
                parsed = content
            return code, parsed, resp_headers
    except urllib.error.HTTPError as e:
        content = e.read()
        try:
            parsed = json.loads(content.decode('utf-8'))
        except Exception:
            parsed = content
        return e.code, parsed, dict(e.headers)


def run_tests():
    print(f"Testing Studio Server on {BASE_URL}...")
    server = start_test_server()

    try:
        # 1. Status
        code, body, _ = http_req('/api/status')
        assert code == 200, f"Status failed: {code}"
        assert body['status'] == 'ok'
        print("✓ 1. Status API OK")

        # 2. Save Project
        sample_proj = {
            'id': 'test-song-1',
            'title': 'Em Bé Của Chị',
            'artist': 'Tester',
            'lyrics': 'Cứ đứng đó mà ngại...',
            'data': {'songTitle': 'Em Bé Của Chị', 'songArtist': 'Tester', 'timing': {'bpm': 128}}
        }
        code, body, _ = http_req('/api/projects', method='POST', data=sample_proj)
        assert code == 200 and body['ok'] is True, f"Save project failed: {body}"
        print("✓ 2. Create Project API OK")

        # 3. List Projects
        code, body, _ = http_req('/api/projects')
        assert code == 200 and isinstance(body, list), f"List projects failed: {body}"
        found = [p for p in body if p['id'] == 'test-song-1']
        assert len(found) == 1, "Project not found in list"
        assert found[0]['title'] == 'Em Bé Của Chị'
        print("✓ 3. List Projects API OK")

        # 4. Get Project
        code, body, _ = http_req('/api/projects/test-song-1')
        assert code == 200, f"Get project failed: {body}"
        assert body['id'] == 'test-song-1'
        assert body['project']['timing']['bpm'] == 128
        print("✓ 4. Get Project API OK")

        # 5. Upload Audio
        dummy_audio = b"ID3\x03\x00\x00\x00\x00\x00\x00FAKE_AUDIO_DATA_FOR_TESTING_1234567890"
        code, body, _ = http_req('/api/projects/test-song-1/audio', method='POST', data=dummy_audio, headers={
            'Content-Type': 'audio/mpeg',
            'X-Audio-Filename': 'em_be_cua_chi.mp3'
        })
        assert code == 200 and body['ok'] is True, f"Upload audio failed: {body}"
        assert body['filename'] == 'em_be_cua_chi.mp3'
        print("✓ 5. Upload Audio API OK")

        # 6. Stream Audio & Range Request
        code, body, headers = http_req('/api/projects/test-song-1/audio')
        assert code == 200, f"Download audio failed: {code}"
        assert body == dummy_audio
        print("✓ 6a. Full Audio Download OK")

        code, body, headers = http_req('/api/projects/test-song-1/audio', headers={'Range': 'bytes=0-9'})
        assert code == 206, f"Range request failed: {code}"
        assert body == dummy_audio[:10]
        print("✓ 6b. Audio Range 206 Partial Content OK")

        # 7. Duplicate Project
        code, body, _ = http_req('/api/projects/test-song-1/duplicate', method='POST', data={})
        assert code == 200 and body['ok'] is True
        dup_id = body['id']
        print(f"✓ 7. Duplicate Project API OK (new id: {dup_id})")

        # Check duplicate has audio
        code, body, _ = http_req(f'/api/projects/{dup_id}')
        assert code == 200
        assert body['title'] == 'Em Bé Của Chị (Bản sao)'
        assert body['audio_meta']['filename'] == 'em_be_cua_chi.mp3'
        print("✓ 7b. Duplicate Audio Preservation OK")

        # 8. AI Cache Store and Lookup
        code, body, _ = http_req('/api/ai_cache/store', method='POST', data={
            'audio_hash': 'sha256-dummy-audio',
            'lyrics_hash': 'sha256-dummy-lyrics',
            'data': {'lineTimes': {'0': 1.25, '1': 3.5}, 'words': []}
        })
        assert code == 200 and body['ok'] is True
        print("✓ 8a. AI Cache Store OK")

        code, body, _ = http_req('/api/ai_cache/lookup', method='POST', data={
            'audio_hash': 'sha256-dummy-audio',
            'lyrics_hash': 'sha256-dummy-lyrics'
        })
        assert code == 200 and body['found'] is True
        assert body['data']['lineTimes']['0'] == 1.25
        print("✓ 8b. AI Cache Lookup Hit OK")

        code, body, _ = http_req('/api/ai_cache/lookup', method='POST', data={
            'audio_hash': 'sha256-nonexistent',
            'lyrics_hash': 'sha256-dummy-lyrics'
        })
        assert code == 200 and body['found'] is False
        print("✓ 8c. AI Cache Lookup Miss OK")

        # 9. Clean up test projects
        code, body, _ = http_req(f'/api/projects/{dup_id}', method='DELETE')
        assert code == 200
        code, body, _ = http_req('/api/projects/test-song-1', method='DELETE')
        assert code == 200
        print("✓ 9. Delete Projects & Cleanup OK")

        print("\nALL BACKEND API TESTS PASSED SUCCESSFULLY! 🎉")

    finally:
        server.shutdown()


if __name__ == '__main__':
    run_tests()

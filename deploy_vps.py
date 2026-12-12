"""
Deploy script for JIZURA Studio to Ubuntu VPS (main-vps: 47.129.89.212).
Follows 5-step deployment architecture:
1. Read SSH config & connect via Paramiko
2. Prepare remote directories
3. SFTP sync (source, templates, builds, .env, sqlite db - excludes audio/media)
4. Configure & restart Systemd service (jizura.service)
5. Health check & verification
"""

import os
import sys
import time
import json
import stat
import argparse
from pathlib import Path

# Ensure UTF-8 output on Windows
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

try:
    import paramiko
except ImportError:
    print("[ERROR] Thư viện 'paramiko' chưa được cài đặt.", flush=True)
    print("Vui lòng chạy: py -m pip install paramiko", flush=True)
    sys.exit(1)

# Default configuration
DEFAULT_HOST_ALIAS = 'main-vps'
DEFAULT_HOST = '47.129.89.212'
DEFAULT_USER = 'ubuntu'
DEFAULT_KEY = os.path.expanduser('~/.ssh/main-vps-key.pem')
DEFAULT_PORT = 22

REMOTE_APP_DIR = '/home/ubuntu/jizura'
REMOTE_PORT = 8765
SERVICE_NAME = 'jizura.service'

# Extensions to strictly exclude from sync (Media files)
MEDIA_EXTENSIONS = {'.mp3', '.wav', '.ogg', '.flac', '.aac', '.m4a', '.mp4', '.avi', '.mov', '.mkv', '.webm', '.png', '.jpg', '.jpeg', '.gif'}

# Directories to exclude from sync
EXCLUDE_DIRS = {
    '__pycache__',
    '.git',
    '.playwright-mcp',
    '.gemini',
    '.vscode',
    '.idea',
    'dev/www',
    'audio'  # data/audio is created remotely but local audio media is not synced
}


def log(msg, symbol="•"):
    print(f"  {symbol} {msg}", flush=True)


def log_header(title):
    print("\n" + "=" * 65, flush=True)
    print(f"  {title}", flush=True)
    print("=" * 65, flush=True)


def resolve_ssh_config(host_alias=DEFAULT_HOST_ALIAS):
    """Parse local ~/.ssh/config for host alias or fall back to defaults."""
    ssh_config_file = os.path.expanduser('~/.ssh/config')
    cfg = {
        'hostname': DEFAULT_HOST,
        'user': DEFAULT_USER,
        'key_filename': DEFAULT_KEY,
        'port': DEFAULT_PORT
    }

    if os.path.exists(ssh_config_file):
        try:
            ssh_config = paramiko.SSHConfig()
            with open(ssh_config_file, 'r', encoding='utf-8') as f:
                ssh_config.parse(f)
            host_entry = ssh_config.lookup(host_alias)
            if host_entry:
                if 'hostname' in host_entry:
                    cfg['hostname'] = host_entry['hostname']
                if 'user' in host_entry:
                    cfg['user'] = host_entry['user']
                if 'port' in host_entry:
                    cfg['port'] = int(host_entry['port'])
                if 'identityfile' in host_entry:
                    id_file = host_entry['identityfile']
                    if isinstance(id_file, list):
                        id_file = id_file[0]
                    cfg['key_filename'] = os.path.expanduser(id_file)
        except Exception as e:
            log(f"Cảnh báo đọc ~/.ssh/config: {e}", symbol="⚠")

    return cfg


def connect_ssh(cfg):
    """Establish SSH connection using Paramiko."""
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    key_path = os.path.expanduser(cfg['key_filename'])
    if not os.path.exists(key_path):
        raise FileNotFoundError(f"Không tìm thấy SSH private key tại: {key_path}")

    log(f"Đang kết nối tới {cfg['user']}@{cfg['hostname']}:{cfg['port']}...")
    client.connect(
        hostname=cfg['hostname'],
        port=cfg['port'],
        username=cfg['user'],
        key_filename=key_path,
        timeout=15,
        banner_timeout=15
    )
    return client


def remote_exec(client, cmd, check=True, sudo=False):
    """Execute command on remote host and return (exit_code, stdout, stderr)."""
    full_cmd = f"sudo {cmd}" if sudo else cmd
    stdin, stdout, stderr = client.exec_command(full_cmd)
    exit_code = stdout.channel.recv_exit_status()
    out_text = stdout.read().decode('utf-8').strip()
    err_text = stderr.read().decode('utf-8').strip()

    if check and exit_code != 0:
        raise RuntimeError(f"Lệnh thất bại (code {exit_code}):\n{cmd}\nLỗi: {err_text or out_text}")

    return exit_code, out_text, err_text


def prepare_remote_dirs(client, sftp):
    """Ensure remote directory structure exists."""
    log("Tạo cấu trúc thư mục trên VPS...")
    dirs = [
        REMOTE_APP_DIR,
        f"{REMOTE_APP_DIR}/app",
        f"{REMOTE_APP_DIR}/src",
        f"{REMOTE_APP_DIR}/server",
        f"{REMOTE_APP_DIR}/vendor",
        f"{REMOTE_APP_DIR}/data",
        f"{REMOTE_APP_DIR}/data/audio",  # empty directory on VPS for audio storage
        f"{REMOTE_APP_DIR}/vi",
        f"{REMOTE_APP_DIR}/en",
        f"{REMOTE_APP_DIR}/zh-hant",
        f"{REMOTE_APP_DIR}/zh-hans",
        f"{REMOTE_APP_DIR}/ko",
        f"{REMOTE_APP_DIR}/id"
    ]
    mkdir_cmd = "mkdir -p " + " ".join(dirs)
    remote_exec(client, mkdir_cmd)
    log(f"Đã chuẩn bị xong {len(dirs)} thư mục tại {REMOTE_APP_DIR}")


def should_sync_file(rel_path):
    """Determine if a file should be synced to VPS."""
    parts = Path(rel_path).parts
    filename = parts[-1]
    ext = os.path.splitext(filename)[1].lower()

    # Allow specific root favicon / app icon PNGs
    if filename in {'favicon-96x96.png', 'apple-touch-icon.png', 'web-app-manifest-192x192.png', 'web-app-manifest-512x512.png'}:
        return True

    # Exclude media files (per user requirement)
    if ext in MEDIA_EXTENSIONS:
        return False

    # Exclude temporary / dev directories
    for part in parts:
        if part in EXCLUDE_DIRS:
            return False

    # Sync .env files
    if filename.startswith('.env'):
        return True

    # Sync database file
    if rel_path == os.path.join('data', 'jizura.db').replace('\\', '/') or rel_path.endswith('jizura.db'):
        return True

    # Exclude SQLite journals / locks
    if filename.endswith(('.db-wal', '.db-shm', '.db-journal')):
        return False

    # Standard allowed files
    allowed_dirs = {'src', 'app', 'vendor', 'server', 'vi', 'en', 'zh-hant', 'zh-hans', 'ko', 'id'}
    if parts[0] in allowed_dirs:
        return True

    allowed_root_files = {
        'build.py',
        'VERSION',
        'index.html',
        'sitemap.xml',
        'run-tool.cmd',
        'favicon.ico',
        'favicon.svg',
        'favicon-96x96.png',
        'apple-touch-icon.png',
        'web-app-manifest-192x192.png',
        'web-app-manifest-512x512.png',
        'site.webmanifest'
    }
    if len(parts) == 1 and filename in allowed_root_files:
        return True

    return False


def sftp_upload_file(sftp, local_path, remote_path):
    """Upload file via SFTP with size/mtime check to avoid redundant uploads."""
    local_stat = os.stat(local_path)
    local_size = local_stat.st_size
    local_mtime = int(local_stat.st_mtime)

    remote_dir = os.path.dirname(remote_path)
    try:
        sftp.stat(remote_dir)
    except IOError:
        # Create remote dir if not exists
        parts = remote_dir.split('/')
        cur = ""
        for p in parts:
            if not p:
                continue
            cur += "/" + p
            try:
                sftp.stat(cur)
            except IOError:
                sftp.mkdir(cur)

    # Check if remote file exists and is identical
    try:
        remote_stat = sftp.stat(remote_path)
        if remote_stat.st_size == local_size and remote_stat.st_mtime >= local_mtime:
            return False, "up-to-date"
    except IOError:
        pass  # Remote file does not exist

    # Upload
    sftp.put(local_path, remote_path)
    try:
        sftp.utime(remote_path, (local_mtime, local_mtime))
    except Exception:
        pass

    return True, f"{local_size / 1024:.1f} KB"


def sync_files(sftp, root_dir):
    """Walk local files and upload to VPS."""
    log("Đang quét tệp tin và đồng bộ qua SFTP...")
    uploaded = 0
    skipped = 0
    total_bytes = 0

    # Ensure local SQLite DB is fully checkpointed from WAL before sync
    local_db = os.path.join(root_dir, 'data', 'jizura.db')
    remote_db = f"{REMOTE_APP_DIR}/data/jizura.db"
    if os.path.exists(local_db):
        try:
            import sqlite3
            c = sqlite3.connect(local_db)
            c.execute('PRAGMA wal_checkpoint(FULL)')
            c.close()
            log("Đã checkpoint SQLite WAL cục bộ thành công.")
        except Exception as e:
            log(f"Cảnh báo checkpoint WAL: {e}", symbol="⚠")

        try:
            sftp.stat(remote_db)
            backup_db = f"{REMOTE_APP_DIR}/data/jizura.db.bak_{int(time.time())}"
            try:
                sftp.rename(remote_db, backup_db)
                log(f"Đã sao lưu SQLite trên VPS: {backup_db}")
            except Exception:
                pass
        except IOError:
            pass

    for root, dirs, files in os.walk(root_dir):
        # Exclude directories in-place for efficiency
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS and not d.startswith('.')]

        for f in files:
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, root_dir).replace('\\', '/')

            if not should_sync_file(rel_path):
                continue

            remote_path = f"{REMOTE_APP_DIR}/{rel_path}"
            is_up, info = sftp_upload_file(sftp, full_path, remote_path)
            if is_up:
                log(f"Upload: {rel_path} ({info})")
                uploaded += 1
                total_bytes += os.path.getsize(full_path)
            else:
                skipped += 1

    log(f"Đồng bộ hoàn tất: {uploaded} tệp mới/cập nhật ({total_bytes / (1024*1024):.2f} MB), {skipped} tệp không đổi.")


def configure_and_restart_service(client):
    """Create systemd service file if needed and restart service."""
    log("Cấu hình dịch vụ Systemd...")
    service_content = f"""[Unit]
Description=JIZURA Kinetic Typography & Motion Studio
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory={REMOTE_APP_DIR}
ExecStart=/usr/bin/python3 server/local_server.py {REMOTE_PORT} 0.0.0.0
Restart=always
RestartSec=3
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
"""
    service_path = f"/etc/systemd/system/{SERVICE_NAME}"

    # Write service file using sudo tee
    cmd_write = f"tee {service_path} > /dev/null"
    stdin, stdout, stderr = client.exec_command(f"sudo {cmd_write}")
    stdin.write(service_content)
    stdin.channel.shutdown_write()
    code = stdout.channel.recv_exit_status()
    if code != 0:
        raise RuntimeError("Không thể ghi file dịch vụ systemd trên VPS")

    log("Reloading systemd daemon và enabling service...")
    remote_exec(client, "systemctl daemon-reload", sudo=True)
    remote_exec(client, f"systemctl enable {SERVICE_NAME}", sudo=True)

    log(f"Khởi động lại {SERVICE_NAME}...")
    remote_exec(client, f"systemctl restart {SERVICE_NAME}", sudo=True)

    time.sleep(1.5)

    code, status, _ = remote_exec(client, f"systemctl is-active {SERVICE_NAME}", check=False, sudo=True)
    if status == 'active':
        log(f"Dịch vụ {SERVICE_NAME} đang chạy: ACTIVE (running) ✓")
    else:
        # Fetch journalctl error log
        _, journal, _ = remote_exec(client, f"journalctl -u {SERVICE_NAME} -n 20 --no-pager", check=False, sudo=True)
        raise RuntimeError(f"Dịch vụ không thể khởi động (status: {status}):\n{journal}")


def verify_deployment(client, host):
    """Perform health check on VPS via curl."""
    log("Kiểm tra sức khỏe hệ thống (Health Check)...")
    curl_cmd = f"curl -s -m 5 http://127.0.0.1:{REMOTE_PORT}/api/status"
    code, out, _ = remote_exec(client, curl_cmd, check=False)

    try:
        data = json.loads(out)
        if data.get('status') == 'ok':
            log("Health Check thành công! API phản hồi 200 OK.")
            log(f"Số dự án trong SQLite trên VPS: {data.get('projects_count', 0)}")
            log(f"Database path: {data.get('db')}")
            return True
    except Exception:
        pass

    log(f"Cảnh báo: Phản hồi API không như mong đợi: {out}", symbol="⚠")
    return False


def main():
    parser = argparse.ArgumentParser(description="Deploy JIZURA to VPS (24/7)")
    parser.add_argument('--host', default=None, help="IP hoặc domain của VPS (mặc định đọc từ ~/.ssh/config)")
    parser.add_argument('--user', default=None, help="User SSH (mặc định: ubuntu)")
    parser.add_argument('--key', default=None, help="Đường dẫn file SSH private key")
    parser.add_argument('--status-only', action='store_true', help="Chỉ kiểm tra trạng thái dịch vụ trên VPS")
    args = parser.parse_args()

    root_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(root_dir)

    log_header("JIZURA VPS 24/7 DEPLOYMENT")

    # Step 1: Resolve Config & Connect
    cfg = resolve_ssh_config(DEFAULT_HOST_ALIAS)
    if args.host:
        cfg['hostname'] = args.host
    if args.user:
        cfg['user'] = args.user
    if args.key:
        cfg['key_filename'] = os.path.expanduser(args.key)

    client = None
    try:
        client = connect_ssh(cfg)
        log("Kết nối SSH thành công!", symbol="✓")

        if args.status_only:
            log_header("TRẠNG THÁI DỊCH VỤ TRÊN VPS")
            code, status, _ = remote_exec(client, f"systemctl is-active {SERVICE_NAME}", check=False, sudo=True)
            log(f"Trạng thái {SERVICE_NAME}: {status}")
            verify_deployment(client, cfg['hostname'])
            return

        # Pre-build client single-file editions if needed
        log("Biên dịch các bản ngôn ngữ (py build.py)...")
        import subprocess
        subprocess.run([sys.executable, 'build.py'], check=True, cwd=root_dir)
        log("Biên dịch thành công!", symbol="✓")

        # Step 2: Prepare Remote Dirs
        sftp = client.open_sftp()
        prepare_remote_dirs(client, sftp)

        # Step 3: SFTP Sync
        sync_files(sftp, root_dir)
        sftp.close()

        # Step 4: Systemd Service
        configure_and_restart_service(client)

        # Step 5: Verification & Summary
        ok = verify_deployment(client, cfg['hostname'])

        log_header("TRIỂN KHAI HOÀN TẤT THÀNH CÔNG! 🎉")
        print(f"  • Địa chỉ truy cập ứng dụng:")
        print(f"    - Tiếng Việt: http://{cfg['hostname']}:{REMOTE_PORT}/vi/")
        print(f"    - English:    http://{cfg['hostname']}:{REMOTE_PORT}/en/")
        print(f"    - API Status: http://{cfg['hostname']}:{REMOTE_PORT}/api/status")
        print(f"  • Thư mục trên VPS:  {REMOTE_APP_DIR}")
        print(f"  • Tệp CSDL SQLite:    {REMOTE_APP_DIR}/data/jizura.db")
        print(f"  • Thư mục lưu audio:  {REMOTE_APP_DIR}/data/audio/")
        print(f"  • Lệnh xem log VPS:   ssh {cfg['user']}@{cfg['hostname']} 'sudo journalctl -u {SERVICE_NAME} -f'")
        print("=" * 65 + "\n")

    except Exception as e:
        log_header("LỖI TRIỂN KHAI")
        print(f"  [ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        if client:
            client.close()


if __name__ == '__main__':
    main()

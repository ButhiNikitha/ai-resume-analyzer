"""Run an isolated Windows development database. No existing service is changed."""
import os
import re
import shutil
import subprocess
from pathlib import Path
from dotenv import dotenv_values

root = Path(__file__).resolve().parent
data = root / "instance" / "mysql-dev"
init = root / "instance" / "first-start.sql"
config = dotenv_values(root / ".env")
server = shutil.which("mysqld")
if config.get("APP_ENV") != "development" or not server or os.name != "nt":
    raise SystemExit("Requires Windows, development configuration and mysqld on PATH.")
password = config["DB_PASSWORD"]
if not re.fullmatch("[0-9a-f]{80}", password):
    raise SystemExit("Use a fresh generated development password.")
args = [server, "--no-defaults", "--datadir=" + data.as_posix(),
        "--log-error=" + (root / "instance" / "mysql-dev.err").as_posix()]
if not data.exists():
    data.mkdir(parents=True)
    subprocess.run(args + ["--initialize"], check=True)
    with init.open("x") as f:
        print("CREATE DATABASE ai_resume_analyzer CHARACTER SET utf8mb4;", file=f)
        print("CREATE USER 'resume_app'@'localhost' IDENTIFIED BY '" + password + "';", file=f)
        print("GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, DROP, INDEX, REFERENCES ON ai_resume_analyzer.* TO 'resume_app'@'localhost';", file=f)
if init.exists():
    args.append("--init-file=" + init.as_posix())
args.extend(["--mysqlx=OFF", "--bind-address=127.0.0.1", "--port=3307", "--default-time-zone=+00:00"])
with subprocess.Popen(args) as proc:
    import time
    import pymysql
    for _ in range(120):
        if proc.poll() is not None:
            raise SystemExit("Isolated MySQL failed to start. Check the private instance error log.")
        try:
            with pymysql.connect(host="127.0.0.1", port=3307, user="resume_app",
                                 password=password, database="ai_resume_analyzer", connect_timeout=1):
                init.unlink(missing_ok=True)
                break
        except pymysql.MySQLError:
            time.sleep(.5)
    print("Isolated MySQL process running on port 3307.", flush=True)
    proc.wait()

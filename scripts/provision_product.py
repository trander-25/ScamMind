"""Idempotent PostgreSQL provisioning. Never print DSNs or server exception details."""

import json
import secrets
from pathlib import Path

import certifi
import psycopg
from psycopg import sql
from sqlalchemy import create_engine

from pipelines.scammind.config import Settings
from pipelines.scammind.storage import Store


def main() -> None:
    settings = Settings()
    from urllib.parse import quote, urlsplit, urlunsplit

    parsed = urlsplit(settings.database_bootstrap_url.get_secret_value())
    from urllib.parse import parse_qsl, urlencode

    query = dict(parse_qsl(parsed.query))
    query["sslrootcert"] = certifi.where()
    parsed = parsed._replace(query=urlencode(query))
    bootstrap_url = urlunsplit(parsed)
    if parsed.scheme != "postgresql":
        raise SystemExit("Bootstrap URI must use PostgreSQL dialect.")
    report = {"dialect": "postgresql", "tls": "verify-full"}
    try:
        if settings.database_url.get_secret_value().startswith("postgresql"):
            with create_engine(settings.database_url.get_secret_value()).connect() as existing:
                from sqlalchemy import text

                existing.execute(text("SELECT 1 FROM scam_sessions LIMIT 1"))
            print(json.dumps({"status": "existing_runtime_verified", "tls": "verify-full"}))
            return
        with psycopg.connect(bootstrap_url, autocommit=True, connect_timeout=15) as connection:
            server_row = connection.execute("SELECT version()").fetchone()
            assert server_row is not None
            report["server"] = server_row[0]
            exists = connection.execute(
                "SELECT 1 FROM pg_database WHERE datname='scammind'"
            ).fetchone()
            if not exists:
                connection.execute("CREATE DATABASE scammind")
            username = "scammind_runtime"
            password = secrets.token_urlsafe(40)
            role_exists = connection.execute(
                "SELECT 1 FROM pg_roles WHERE rolname=%s", (username,)
            ).fetchone()
            if role_exists:
                raise RuntimeError(
                    "Existing runtime role requires existing credentials. No password changed."
                )
            connection.execute(
                sql.SQL("CREATE ROLE {} LOGIN PASSWORD {}").format(
                    sql.Identifier(username), sql.Literal(password)
                )
            )
            connection.execute(
                sql.SQL("GRANT CONNECT ON DATABASE scammind TO {}").format(sql.Identifier(username))
            )
        admin_url = urlunsplit(parsed._replace(path="/scammind"))
        engine = create_engine(
            admin_url.replace("postgresql://", "postgresql+psycopg://", 1), hide_parameters=True
        )
        store = Store(engine)
        store.migrate()
        with psycopg.connect(admin_url, autocommit=True, connect_timeout=15) as connection:
            connection.execute(
                sql.SQL("GRANT USAGE ON SCHEMA public TO {}").format(sql.Identifier(username))
            )
            for table in ["scam_sessions", "scam_requests", "scam_counters", "llm_usage"]:
                connection.execute(
                    sql.SQL("GRANT SELECT, INSERT, UPDATE, DELETE ON {} TO {}").format(
                        sql.Identifier(table), sql.Identifier(username)
                    )
                )
        netloc = (
            quote((parsed.username or "").split(".")[0] + "." + username, safe="")
            + ":"
            + quote(password, safe="")
            + "@"
            + parsed.netloc.split("@", 1)[1]
        )
        runtime = urlunsplit(parsed._replace(netloc=netloc, path="/scammind"))
        env = Path(".env")
        with env.open("a", encoding="utf-8") as file:
            file.write(
                "\nDATABASE_URL="
                + runtime.replace("postgresql://", "postgresql+psycopg://", 1)
                + "\n"
            )
        report["status"] = "provisioned"
    except Exception as exc:
        report["status"] = "blocked"
        report["error_type"] = type(exc).__name__
    Path("local").mkdir(exist_ok=True)
    Path("local/database_provisioning.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(json.dumps(report))


if __name__ == "__main__":
    main()

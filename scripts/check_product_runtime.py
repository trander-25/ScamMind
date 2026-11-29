"""Read-only native runtime checks. No paid inference and no credential output."""

import json
from datetime import UTC, datetime
from pathlib import Path

import httpx
from sqlalchemy import text

from pipelines.scammind.config import Settings
from pipelines.scammind.storage import Store


def main() -> None:
    settings = Settings()
    database = Store.connect(settings.database_url.get_secret_value())
    report: dict[str, object] = {
        "checked_at": datetime.now(UTC).isoformat(),
        "app_env": settings.app_env,
        "model": settings.deepseek_model,
        "live_test_enabled": settings.live_test_enabled,
    }
    try:
        with database.engine.connect() as connection:
            flags = (
                connection.execute(
                    text(
                        "SELECT rolsuper, rolcreatedb, rolcreaterole FROM pg_roles "
                        "WHERE rolname = current_user"
                    )
                )
                .mappings()
                .one()
            )
            report["runtime_privileged"] = any(flags.values())
            driver = connection.connection.driver_connection
            assert driver is not None
            report["database_tls"] = bool(driver.pgconn.ssl_in_use)
            report["database"] = "reachable"
        with httpx.Client(timeout=15) as client:
            report["liveness_http"] = client.get("http://127.0.0.1:8080/health/live").status_code
            report["readiness_http"] = client.get("http://127.0.0.1:8080/health/ready").status_code
    except Exception as exc:
        report["error_type"] = type(exc).__name__
    finally:
        database.engine.dispose()
    report["passed"] = (
        report.get("database_tls") is True
        and report.get("runtime_privileged") is False
        and report.get("liveness_http") == 200
        and report.get("readiness_http") == 200
        and report.get("app_env") == "production"
    )
    Path("local").mkdir(exist_ok=True)
    Path("local/runtime_readiness.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report))
    if not report["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

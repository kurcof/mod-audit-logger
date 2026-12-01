import os
import csv
import json
import sqlite3
import argparse
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.getenv("AUDIT_DB_PATH", "audit_logs.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS mod_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            moderator_id TEXT NOT NULL,
            target_id TEXT NOT NULL,
            action TEXT NOT NULL,
            reason TEXT
        )
        """
    )
    conn.commit()
    return conn


def log_action(moderator_id: str, target_id: str, action: str, reason: str = "Sin motivo especificado"):
    conn = get_connection()
    ts = datetime.now(timezone.utc).isoformat()
    conn.execute(
        "INSERT INTO mod_actions (timestamp, moderator_id, target_id, action, reason) VALUES (?, ?, ?, ?, ?)",
        (ts, moderator_id, target_id, action.upper(), reason)
    )
    conn.commit()
    conn.close()
    print(f"[OK] Acción registrada: {action.upper()} -> Usuario {target_id}")


def query_actions(action_filter: str | None = None, limit: int = 20) -> list[dict]:
    conn = get_connection()
    if action_filter:
        rows = conn.execute(
            "SELECT * FROM mod_actions WHERE action = ? ORDER BY id DESC LIMIT ?",
            (action_filter.upper(), limit)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM mod_actions ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def export_records(output_path: str, fmt: str = "csv", action_filter: str | None = None):
    records = query_actions(action_filter=action_filter, limit=10000)
    if not records:
        print("No hay registros para exportar.")
        return

    if fmt == "json":
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2, ensure_ascii=False)
    else:
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=records[0].keys())
            writer.writeheader()
            writer.writerows(records)

    print(f"[OK] {len(records)} registro(s) exportado(s) en {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gestor CLI de registros de moderación y auditoría.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_p = subparsers.add_parser("add", help="Registrar una nueva acción")
    add_p.add_argument("--mod", required=True, help="ID del moderador")
    add_p.add_argument("--target", required=True, help="ID del usuario afectado")
    add_p.add_argument("--action", required=True, help="Tipo de sanción (WARN, TIMEOUT, KICK, BAN)")
    add_p.add_argument("--reason", default="Sin motivo especificado", help="Motivo de la acción")

    exp_p = subparsers.add_parser("export", help="Exportar historial a CSV o JSON")
    exp_p.add_argument("--out", default="export_audit.csv", help="Archivo de salida")
    exp_p.add_argument("--format", choices=["csv", "json"], default="csv", help="Formato de exportación")
    exp_p.add_argument("--action", default=None, help="Filtrar por tipo de acción")

    args = parser.parse_args()
    if args.command == "add":
        log_action(args.mod, args.target, args.action, args.reason)
    elif args.command == "export":
        export_records(args.out, args.format, args.action)

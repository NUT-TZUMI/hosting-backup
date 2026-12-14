"""SQLite access, migrations and demo data (T-105). Python standard library only."""
from __future__ import annotations

import sqlite3
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

CLINIC_TZ = timezone(timedelta(hours=7), "Asia/Bangkok")  # Thailand has no daylight saving
MIGRATIONS = Path(__file__).resolve().parents[1] / "db" / "migrations"


def now() -> datetime:
    return datetime.now(CLINIC_TZ).replace(microsecond=0)


def iso(dt: datetime) -> str:
    return dt.astimezone(CLINIC_TZ).isoformat(timespec="seconds")


def connect(path: str) -> sqlite3.Connection:
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10, isolation_level=None, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 10000")
    if path != ":memory:":
        conn.execute("PRAGMA journal_mode = WAL")
    return conn


def migrate(conn: sqlite3.Connection) -> list[str]:
    """Apply db/migrations/*.sql in name order, each once. Returns the names applied now."""
    conn.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY, applied_at TEXT NOT NULL)")
    done = {r[0] for r in conn.execute("SELECT name FROM schema_migrations")}
    applied = []
    for file in sorted(MIGRATIONS.glob("*.sql")):
        if file.name in done:
            continue
        conn.execute("BEGIN IMMEDIATE")
        try:
            for statement in _statements(file.read_text(encoding="utf-8")):
                conn.execute(statement)
            conn.execute("INSERT INTO schema_migrations VALUES (?, ?)", (file.name, iso(now())))
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
        applied.append(file.name)
    return applied


def _statements(sql: str):
    buf = []
    for line in sql.splitlines():
        if line.strip().startswith("--"):
            continue
        buf.append(line)
        joined = "\n".join(buf)
        if joined.rstrip().endswith(";") and sqlite3.complete_statement(joined):
            yield joined
            buf = []
    if "".join(buf).strip():
        raise ValueError("migration ends without ';'")


# ---------- staff / setup helpers (used by the command line, never by the public API) ----------

def add_service(conn, service_id: str, duration: int, bookable: bool, texts: dict, visit_modes=(), sort_order=0):
    conn.execute(
        "INSERT INTO services (id, duration_minutes, bookable_online, visit_modes, sort_order) VALUES (?,?,?,?,?)",
        (service_id, duration, int(bookable), ",".join(visit_modes), sort_order))
    for locale, (name, description) in texts.items():
        conn.execute("INSERT INTO service_texts VALUES (?,?,?,?)", (service_id, locale, name, description))


def open_slots(conn, service_id: str, day: date, start: time, end: time, capacity: int = 1) -> int:
    """Open back-to-back slots of the service's length between start and end on one day."""
    row = conn.execute("SELECT duration_minutes FROM services WHERE id = ?", (service_id,)).fetchone()
    if row is None:
        raise KeyError(service_id)
    step = timedelta(minutes=row["duration_minutes"])
    t = datetime.combine(day, start, CLINIC_TZ)
    stop = datetime.combine(day, end, CLINIC_TZ)
    count = 0
    while t + step <= stop:
        cur = conn.execute(
            "INSERT OR IGNORE INTO slots (service_id, start_at, end_at, capacity) VALUES (?,?,?,?)",
            (service_id, iso(t), iso(t + step), capacity))
        count += cur.rowcount
        t += step
    return count


DEMO_SERVICES = [
    # Sample services for local API tests only (the website does not use the API). Real services are owner question Q-04.
    ("mock-general", 15, True, (), {
        "th": ("[ตัวอย่าง] ตรวจรักษาโรคทั่วไป", "ข้อมูลทดสอบ รอรายการบริการจริงจากคลินิก"),
        "en": ("[Sample] General consultation", "Test data. Waiting for the clinic's real list of services."),
        "lo": ("[ຕົວຢ່າງ] ກວດປິ່ນປົວພະຍາດທົ່ວໄປ", "ຂໍ້ມູນທົດສອບ ລໍຖ້າລາຍການບໍລິການແທ້ຈາກຄລີນິກ"),
    }),
    ("mock-referral", 30, True, ("clinic_telemedicine", "hospital_in_person"), {
        "th": ("[ตัวอย่าง] ส่งต่อโรงพยาบาลกรุงเทพขอนแก่น", "ข้อมูลทดสอบ เลือกได้ว่าจะไปโรงพยาบาลหรือพบแพทย์ผ่านวิดีโอที่คลินิก"),
        "en": ("[Sample] Referral to Bangkok Hospital Khon Kaen", "Test data. Go to the hospital, or see the doctor by video at the clinic."),
        "lo": ("[ຕົວຢ່າງ] ສົ່ງຕໍ່ໂຮງໝໍກຸງເທບຂອນແກ່ນ", "ຂໍ້ມູນທົດສອບ ເລືອກໄປໂຮງໝໍ ຫຼື ພົບທ່ານໝໍຜ່ານວິດີໂອທີ່ຄລີນິກ"),
    }),
    ("mock-phone-only", 60, False, (), {
        "th": ("[ตัวอย่าง] บริการที่นัดทางโทรศัพท์", "ข้อมูลทดสอบ บริการนี้ไม่เปิดจองออนไลน์"),
        "en": ("[Sample] Booked by phone", "Test data. This service is not booked online."),
        "lo": ("[ຕົວຢ່າງ] ບໍລິການທີ່ນັດທາງໂທລະສັບ", "ຂໍ້ມູນທົດສອບ ບໍລິການນີ້ບໍ່ເປີດຈອງອອນລາຍ"),
    }),
]


def seed_demo(conn, days: int = 14, today: date | None = None) -> None:
    """Fake services and slots for local testing only. Never real clinic data."""
    today = today or now().date()
    conn.execute("BEGIN IMMEDIATE")
    try:
        for i, (sid, duration, bookable, modes, texts) in enumerate(DEMO_SERVICES):
            if conn.execute("SELECT 1 FROM services WHERE id = ?", (sid,)).fetchone() is None:
                add_service(conn, sid, duration, bookable, texts, modes, i)
        for n in range(days):
            day = today + timedelta(days=n)
            if day.weekday() == 6:  # sample: closed on Sunday
                continue
            for sid in ("mock-general", "mock-referral"):
                open_slots(conn, sid, day, time(9, 0), time(12, 0))
                open_slots(conn, sid, day, time(13, 0), time(16, 0))
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise


def set_booking_status(conn, reference: str, status: str) -> str:
    """Staff change a booking's status (T-219 round 9). Returns "updated", "missing" or "full".
    A booking that becomes or stays active (pending / confirmed) must still fit its slot: the other active bookings
    on that slot are counted inside one write transaction, so the slot is never overbooked."""
    if status not in ("pending", "confirmed", "cancelled"):
        raise ValueError("status must be pending, confirmed or cancelled")
    conn.execute("BEGIN IMMEDIATE")
    try:
        row = conn.execute("SELECT id, slot_id FROM bookings WHERE reference = ?", (reference,)).fetchone()
        if row is None:
            conn.execute("ROLLBACK")
            return "missing"
        if status != "cancelled":
            slot = conn.execute(
                "SELECT s.capacity, (SELECT COUNT(*) FROM bookings b WHERE b.slot_id = s.id AND b.status != 'cancelled' "
                "AND b.id != ?) AS taken FROM slots s WHERE s.id = ?", (row["id"], row["slot_id"])).fetchone()
            if slot is None or slot["taken"] >= slot["capacity"]:
                conn.execute("ROLLBACK")
                return "full"
        conn.execute("UPDATE bookings SET status = ?, updated_at = ? WHERE id = ?", (status, iso(now()), row["id"]))
        conn.execute("COMMIT")
        return "updated"
    except Exception:
        conn.execute("ROLLBACK")
        raise


def purge_older_than(conn, days: int) -> tuple[int, int]:
    """Delete bookings and leads created more than `days` ago (retention, owner question Q-06)."""
    if days < 1:
        raise ValueError("days must be at least 1")
    cutoff = iso(now() - timedelta(days=days))
    conn.execute("BEGIN IMMEDIATE")
    b = conn.execute("DELETE FROM bookings WHERE created_at < ?", (cutoff,)).rowcount
    l = conn.execute("DELETE FROM leads WHERE created_at < ?", (cutoff,)).rowcount
    conn.execute("COMMIT")
    return b, l

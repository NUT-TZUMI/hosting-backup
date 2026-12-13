//! Read-only suggestion worker. Input and output are one JSON value over local pipes.
//! No network listener, patient fields or reservation writes.
use rusqlite::{params, Connection, OpenFlags, OptionalExtension};
use serde_json::{json, Value};
use std::io::{self, Read};
use std::time::Duration;

#[derive(Debug, PartialEq)]
enum Failure {
    Invalid(&'static str),
    Unknown,
    Storage,
}

impl From<rusqlite::Error> for Failure {
    fn from(_: rusqlite::Error) -> Self {
        Self::Storage
    }
}

fn search(db: &Connection, q: &Value, now: &str) -> Result<Vec<Value>, Failure> {
    let service = q["service_id"].as_str().unwrap_or("").trim();
    if service.is_empty() || service.chars().count() > 100 {
        return Err(Failure::Invalid("service_id"));
    }
    let date = q["date"].as_str().unwrap_or("");
    let valid: bool = db.query_row(
        "SELECT coalesce(?1 GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
          AND ?1 >= '0001-01-01' AND date(?1, '+0 days') = ?1, 0)",
        [date],
        |row| row.get(0),
    )?;
    if !valid {
        return Err(Failure::Invalid("date"));
    }
    let (online, modes): (bool, String) = db
        .query_row(
            "SELECT bookable_online, visit_modes FROM services WHERE id=?1 AND active=1",
            [service],
            |row| Ok((row.get(0)?, row.get(1)?)),
        )
        .optional()?
        .ok_or(Failure::Unknown)?;
    if !online {
        return Ok(Vec::new());
    }
    let supported = match q.get("visit_mode") {
        None => modes.is_empty(),
        Some(Value::String(mode)) => {
            matches!(mode.as_str(), "hospital_in_person" | "clinic_telemedicine")
                && modes.split(',').any(|item| item == mode)
        }
        _ => false,
    };
    if !supported {
        return Err(Failure::Invalid("visit_mode"));
    }

    // Stored times are canonical +07:00. The bound range uses the (service_id,start_at) index.
    // One earliest time per day keeps a single busy morning from filling all suggestions.
    let lower = date.max(&now[..10]);
    let mut stmt = db.prepare(
        "WITH first_times AS (
            SELECT MIN(s.start_at) AS first_at
            FROM slots s
            WHERE s.service_id=?1 AND s.start_at >= ?2
              AND s.start_at < coalesce(date(?2, '+14 days'), '9999-12-31T23:59:59.999')
              AND s.start_at > ?3
              AND s.capacity > (SELECT count(*) FROM bookings b
                                WHERE b.slot_id = s.id AND b.status != 'cancelled')
            GROUP BY substr(s.start_at, 1, 10)
            ORDER BY first_at LIMIT 3
         )
         SELECT s.start_at, s.end_at FROM first_times f
         JOIN slots s ON s.service_id=?1 AND s.start_at=f.first_at ORDER BY s.start_at",
    )?;
    let rows = stmt.query_map(params![service, lower, now], |row| {
        let start: String = row.get(0)?;
        let end: String = row.get(1)?;
        Ok(json!({"service_id": service, "start": start, "end": end, "available": true}))
    })?;
    rows.collect::<Result<_, _>>().map_err(Failure::from)
}

fn execute() -> Result<Vec<Value>, Failure> {
    let input: Value =
        serde_json::from_reader(io::stdin().lock().take(8192)).map_err(|_| Failure::Storage)?;
    let path = input["database"].as_str().ok_or(Failure::Storage)?;
    let mut db = Connection::open_with_flags(path, OpenFlags::SQLITE_OPEN_READ_ONLY)?;
    db.busy_timeout(Duration::from_millis(400))?;
    let snapshot = db.transaction()?;
    let now: String = snapshot.query_row(
        "SELECT strftime('%Y-%m-%dT%H:%M:%S+07:00', 'now', '+7 hours')",
        [],
        |row| row.get(0),
    )?;
    search(&snapshot, &input["query"], &now)
}

fn main() {
    let output = match execute() {
        Ok(rows) => Value::Array(rows),
        Err(Failure::Invalid(field)) => json!({"code":"validation_error","field":field}),
        Err(Failure::Unknown) => json!({"code":"not_found","field":"service_id"}),
        Err(Failure::Storage) => json!({"code":"server_error"}),
    };
    println!("{output}");
}

#[cfg(test)]
mod tests {
    use super::*;

    const NOW: &str = "2030-01-01T09:00:00+07:00";

    fn fixture() -> Connection {
        let db = Connection::open_in_memory().unwrap();
        db.execute_batch(include_str!("../../../db/migrations/001_init.sql"))
            .unwrap();
        db.execute_batch(
            "INSERT INTO services (id,duration_minutes,bookable_online,visit_modes) VALUES
             ('sample',30,1,''), ('specialist',30,1,'hospital_in_person,clinic_telemedicine');
             INSERT INTO services (id,duration_minutes,bookable_online) VALUES ('call',30,0);
             INSERT INTO services (id,duration_minutes,active) VALUES ('inactive',30,0);",
        )
        .unwrap();
        for date in ["01", "03", "05", "14", "15"] {
            for hour in ["08", "09", "10", "11"] {
                let ts = format!("2030-01-{date}T{hour}");
                db.execute(
                    "INSERT INTO slots(service_id,start_at,end_at) VALUES ('sample',?1,?2)",
                    params![format!("{ts}:00:00+07:00"), format!("{ts}:30:00+07:00")],
                )
                .unwrap();
            }
        }
        db
    }

    fn find(db: &Connection, date: &str) -> Vec<Value> {
        search(db, &json!({"service_id":"sample","date":date}), NOW).unwrap()
    }

    #[test]
    fn distinct_days_future_only_and_in_order() {
        let db = fixture();
        let rows = find(&db, "2028-02-29");
        assert_eq!(rows.len(), 3);
        assert_eq!(rows[0]["start"], "2030-01-01T10:00:00+07:00");
        assert_eq!(rows[1]["start"], "2030-01-03T08:00:00+07:00");
        assert_eq!(rows[2]["start"], "2030-01-05T08:00:00+07:00");
        assert_eq!(find(&db, "2030-01-02")[0]["start"], rows[1]["start"]);
    }

    #[test]
    fn exactly_fourteen_calendar_days() {
        let db = fixture();
        db.execute("DELETE FROM slots WHERE start_at < '2030-01-14'", [])
            .unwrap();
        assert_eq!(find(&db, "2030-01-01").len(), 1);
        assert_eq!(find(&db, "2030-01-02").len(), 2);
        assert!(find(&db, "2030-01-16").is_empty());
    }

    #[test]
    fn only_active_online_services_and_supported_routes() {
        let db = fixture();
        for service in ["inactive", "missing"] {
            assert_eq!(
                search(&db, &json!({"service_id":service,"date":"2030-01-01"}), NOW),
                Err(Failure::Unknown)
            );
        }
        let mut q = json!({"service_id":"call","date":"2030-01-01"});
        assert!(search(&db, &q, NOW).unwrap().is_empty());
        q["service_id"] = json!("specialist");
        assert_eq!(search(&db, &q, NOW), Err(Failure::Invalid("visit_mode")));
        for mode in ["hospital_in_person", "clinic_telemedicine"] {
            q["visit_mode"] = json!(mode);
            assert!(search(&db, &q, NOW).is_ok());
        }
        q["service_id"] = json!("sample");
        assert_eq!(search(&db, &q, NOW), Err(Failure::Invalid("visit_mode")));
    }

    #[test]
    fn reject_non_calendar_dates() {
        let db = fixture();
        for date in [
            "2030-02-29",
            "2029-04-31",
            "2030-1-02",
            "0000-01-01",
            "today",
            "",
        ] {
            assert_eq!(
                search(&db, &json!({"service_id":"sample","date":date}), NOW),
                Err(Failure::Invalid("date"))
            );
        }
    }
}

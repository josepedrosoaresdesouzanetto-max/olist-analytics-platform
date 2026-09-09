"""Small IBGE reference collection with bounded retries and validated cache."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ENDPOINT = "https://servicodados.ibge.gov.br/api/v1/localidades/estados"


def validate_states(payload: object) -> list[dict]:
    if not isinstance(payload, list) or len(payload) != 27:
        raise ValueError("IBGE states must be a 27-row JSON array")
    rows = []
    for obj in payload:
        try:
            row = {
                "state_code": obj["sigla"],
                "state_name": obj["nome"],
                "ibge_id": int(obj["id"]),
                "region": obj["regiao"]["nome"],
            }
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("Unexpected IBGE JSON schema") from exc
        if (
            not isinstance(row["state_code"], str)
            or len(row["state_code"]) != 2
            or row["region"] not in {"Norte", "Nordeste", "Sudeste", "Sul", "Centro-Oeste"}
            or not row["state_name"]
        ):
            raise ValueError("Invalid IBGE state fields")
        rows.append(row)
    if len({r["state_code"] for r in rows}) != 27 or len({r["ibge_id"] for r in rows}) != 27:
        raise ValueError("Duplicate IBGE state keys")
    return sorted(rows, key=lambda r: r["state_code"])


def get_states(root: Path, cache_days: int = 30, offline: bool = False) -> list[dict]:
    cache = root / "data/external/ibge_states_response.json"
    now = datetime.now(timezone.utc)
    stored = None
    if cache.exists():
        stored = json.loads(cache.read_text(encoding="utf-8"))
        validate_states(stored["response"])
        age = (now - datetime.fromisoformat(stored["retrieved_at"])).total_seconds() / 86400
        if offline or age < cache_days:
            logging.info("IBGE validated cache used (age %.1f days)", age)
            return validate_states(stored["response"])
    if offline:
        raise RuntimeError("Offline execution requires a validated IBGE cache")
    session = requests.Session()
    retry = Retry(
        total=2,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=False,
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))
    try:
        with session.get(ENDPOINT, timeout=(10, 30)) as response:
            response.raise_for_status()
            payload = response.json()
        rows = validate_states(payload)
    except (requests.RequestException, ValueError) as exc:
        logging.warning("IBGE refresh failed (%s)", type(exc).__name__)
        if stored is None:
            raise RuntimeError("IBGE unavailable and no validated fallback cache") from exc
        logging.warning("Using stale validated IBGE cache retrieved %s", stored["retrieved_at"])
        return validate_states(stored["response"])
    finally:
        session.close()
    cache.parent.mkdir(parents=True, exist_ok=True)
    temp = cache.with_suffix(".tmp")
    temp.write_text(
        json.dumps(
            {"endpoint": ENDPOINT, "retrieved_at": now.isoformat(), "response": payload},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    temp.replace(cache)
    (cache.parent / "ibge_states.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return rows

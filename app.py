from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel


APP_NAME = "AGELESS ROBOTICS"
APP_VERSION = "1.0.0-showcase"

BASE_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = BASE_DIR / "public"


class DemonstrationState(BaseModel):
    phase: Literal["HEALTHY", "FAULT", "RECOVERING", "RECOVERED"]
    primary_path: Literal["ACTIVE", "FAILED", "ISOLATED"]
    backup_path: Literal["STANDBY", "ACTIVE"]
    compute: bool
    sensing: bool
    communications: bool
    event: str
    timestamp: str


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


state = DemonstrationState(
    phase="HEALTHY",
    primary_path="ACTIVE",
    backup_path="STANDBY",
    compute=True,
    sensing=True,
    communications=True,
    event="System operating normally.",
    timestamp=utc_now(),
)


app = FastAPI(
    title="AGELESS ROBOTICS Public Showcase API",
    version=APP_VERSION,
    description=(
        "Public demonstration interface for the AGELESS ROBOTICS "
        "Autonomous Electronic Survivability research project. "
        "This showcase intentionally excludes proprietary recovery, "
        "topology-selection and hardware-control logic."
    ),
)


app.mount(
    "/static",
    StaticFiles(directory=str(PUBLIC_DIR)),
    name="static",
)


@app.get("/")
def frontend():
    return FileResponse(PUBLIC_DIR / "index.html")


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "system": APP_NAME,
        "version": APP_VERSION,
        "mode": "PUBLIC_SHOWCASE",
        "proprietary_core_exposed": False,
    }


@app.get("/api/status", response_model=DemonstrationState)
def get_status():
    return state


@app.get("/api/telemetry")
def telemetry():
    """
    Deliberately simplified synthetic demonstration telemetry.

    These values are generated for the public showcase and are not
    the proprietary fault-analysis or physical hardware implementation.
    """

    if state.phase == "HEALTHY":
        return {
            "mode": "SIMULATED_SHOWCASE_TELEMETRY",
            "bus_voltage_v": 5.02,
            "primary_temperature_c": 37.4,
            "primary_current_a": 0.68,
            "critical_service_availability": "3/3",
        }

    if state.phase == "FAULT":
        return {
            "mode": "SIMULATED_SHOWCASE_TELEMETRY",
            "bus_voltage_v": 0.42,
            "primary_temperature_c": 103.8,
            "primary_current_a": 0.01,
            "critical_service_availability": "0/3",
        }

    if state.phase == "RECOVERING":
        return {
            "mode": "SIMULATED_SHOWCASE_TELEMETRY",
            "bus_voltage_v": 4.61,
            "primary_temperature_c": 96.2,
            "primary_current_a": 0.00,
            "critical_service_availability": "RESTORING",
        }

    return {
        "mode": "SIMULATED_SHOWCASE_TELEMETRY",
        "bus_voltage_v": 5.00,
        "primary_temperature_c": 91.5,
        "primary_current_a": 0.00,
        "critical_service_availability": "3/3",
    }


@app.post("/api/demo/reset", response_model=DemonstrationState)
def reset_demo():
    global state

    state = DemonstrationState(
        phase="HEALTHY",
        primary_path="ACTIVE",
        backup_path="STANDBY",
        compute=True,
        sensing=True,
        communications=True,
        event="Demonstration reset. Primary route operational.",
        timestamp=utc_now(),
    )

    return state


@app.post("/api/demo/fault", response_model=DemonstrationState)
def inject_demo_fault():
    global state

    state = DemonstrationState(
        phase="FAULT",
        primary_path="FAILED",
        backup_path="STANDBY",
        compute=False,
        sensing=False,
        communications=False,
        event=(
            "Demonstration fault introduced into the primary "
            "electrical distribution pathway."
        ),
        timestamp=utc_now(),
    )

    return state


@app.post("/api/demo/heal", response_model=DemonstrationState)
def demonstrate_recovery():
    global state

    if state.phase == "HEALTHY":
        state.event = "No active demonstration fault requires recovery."
        state.timestamp = utc_now()
        return state

    state = DemonstrationState(
        phase="RECOVERED",
        primary_path="ISOLATED",
        backup_path="ACTIVE",
        compute=True,
        sensing=True,
        communications=True,
        event=(
            "Public demonstration recovery completed. "
            "Compromised primary pathway remains isolated while "
            "critical services are shown as restored through redundancy."
        ),
        timestamp=utc_now(),
    )

    return state


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8010,
        reload=True,
    )
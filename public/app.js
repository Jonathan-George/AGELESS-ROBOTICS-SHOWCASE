const $ = (id) => document.getElementById(id);


async function request(url, options = {}) {
    const response = await fetch(url, {
        headers: {
            "Content-Type": "application/json",
        },
        ...options,
    });

    if (!response.ok) {
        throw new Error(
            `Request failed with status ${response.status}`
        );
    }

    return response.json();
}


function updateService(name, isOnline) {
    const dot = $(`${name}Dot`);
    const status = $(`${name}Status`);

    dot.classList.remove(
        "online",
        "offline"
    );

    if (isOnline) {
        dot.classList.add("online");
        status.textContent = "Operational";
    } else {
        dot.classList.add("offline");
        status.textContent = "Unavailable";
    }
}


function updatePhaseBadge(phase) {
    const badge = $("phaseBadge");

    badge.textContent = phase;

    badge.className =
        "phase-badge " +
        phase.toLowerCase();
}


function renderState(state) {
    updatePhaseBadge(state.phase);

    $("primaryPath").textContent =
        state.primary_path;

    $("backupPath").textContent =
        state.backup_path;

    const services = [
        state.compute,
        state.sensing,
        state.communications,
    ];

    const online =
        services.filter(Boolean).length;

    $("serviceCount").textContent =
        `${online}/3`;

    updateService(
        "compute",
        state.compute
    );

    updateService(
        "sensing",
        state.sensing
    );

    updateService(
        "communications",
        state.communications
    );

    $("eventMessage").textContent =
        state.event;

    $("eventTime").textContent =
        state.timestamp;
}


function renderTelemetry(data) {
    $("voltage").textContent =
        `${data.bus_voltage_v.toFixed(2)} V`;

    $("temperature").textContent =
        `${data.primary_temperature_c.toFixed(1)} °C`;

    $("current").textContent =
        `${data.primary_current_a.toFixed(2)} A`;

    $("availability").textContent =
        data.critical_service_availability;
}


async function refresh() {
    try {
        const [state, telemetry] =
            await Promise.all([
                request("/api/status"),
                request("/api/telemetry"),
            ]);

        renderState(state);
        renderTelemetry(telemetry);

    } catch (error) {

        $("eventMessage").textContent =
            "Unable to communicate with the showcase API.";

        console.error(error);
    }
}


async function performAction(endpoint) {
    try {
        const state = await request(
            endpoint,
            {
                method: "POST",
            }
        );

        renderState(state);

        const telemetry =
            await request(
                "/api/telemetry"
            );

        renderTelemetry(telemetry);

    } catch (error) {

        $("eventMessage").textContent =
            "Demonstration action failed.";

        console.error(error);
    }
}


$("resetButton").addEventListener(
    "click",
    () =>
        performAction(
            "/api/demo/reset"
        )
);


$("faultButton").addEventListener(
    "click",
    () =>
        performAction(
            "/api/demo/fault"
        )
);


$("healButton").addEventListener(
    "click",
    () =>
        performAction(
            "/api/demo/heal"
        )
);


refresh();


setInterval(
    refresh,
    5000
);
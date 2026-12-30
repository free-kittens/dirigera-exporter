"""Unit tests for app/main.py.

The devices here are shaped like what the hub's /devices endpoint returns, but
every name, id and value is made up (see CONTRIBUTING.md's privacy rules).
"""

import datetime
from types import SimpleNamespace

import pytest
from prometheus_client import REGISTRY

import main


def hub_device(dev_id, name, dtype, device_type=None, **attributes):
    """A device in the shape the hub's /devices endpoint returns."""
    return {
        "id": dev_id,
        "type": dtype,
        "deviceType": device_type or dtype,
        "attributes": {"customName": name, **attributes},
    }


class FakeHub:
    """Stands in for the dirigera Hub: answers GET /devices with a fixed list."""

    def __init__(self, devices):
        self.devices = devices

    def get(self, path):
        assert path == "/devices"
        return self.devices


def value(metric, **labels):
    return REGISTRY.get_sample_value(metric, labels)


@pytest.fixture(autouse=True)
def clear_metrics():
    """Metrics live in the global registry, so start every test empty."""
    for gauge in vars(main).values():
        if isinstance(gauge, main.Gauge):
            gauge.clear()


# Plug detection


@pytest.mark.parametrize(
    "dtype, name",
    [
        ("outlet", "Desk lamp"),
        ("smartPlug", "Kettle"),
        ("PLUG", "Fan"),
        ("light", "Hallway outlet"),
        ("light", "OUTLET by the door"),
    ],
)
def test_counts_as_a_plug(dtype, name):
    device = hub_device("dev-1", name, dtype)
    assert main.find_outlets([device]) == [(device, name)]


@pytest.mark.parametrize(
    "dtype, name",
    [
        ("sensor", "Spare room"),
        ("light", "Reading lamp"),
        (None, "No type at all"),
        (42, "Type that is not text"),
    ],
)
def test_does_not_count_as_a_plug(dtype, name):
    assert main.find_outlets([hub_device("dev-1", name, dtype)]) == []


def test_plug_detection_works_for_device_objects():
    plug = SimpleNamespace(id="dev-1", name="Coffee maker", type="outlet")
    lamp = SimpleNamespace(id="dev-2", name="Ceiling", type="light")
    assert main.find_outlets([plug, lamp]) == [(plug, "Coffee maker")]


def test_device_without_a_name_is_unknown():
    assert main.get_device_name({"id": "dev-1", "attributes": {}}) == "unknown"


# Reading values


def test_reads_on_and_power_from_attributes():
    device = hub_device("dev-1", "Heater", "outlet", isOn=True, currentActivePower=12.5)
    assert main.read_state(device) == (True, 12.5)


def test_power_given_as_text_is_a_number():
    device = hub_device("dev-1", "Heater", "outlet", isOn=True, currentActivePower="7")
    assert main.read_state(device) == (True, 7.0)


@pytest.mark.parametrize("power", [None, "n/a", {"unexpected": "shape"}])
def test_missing_or_bad_power_is_zero(power):
    attributes = {} if power is None else {"currentActivePower": power}
    device = hub_device("dev-1", "Heater", "outlet", **attributes)
    assert main.read_state(device) == (False, 0.0)


# Metrics


def test_plug_gets_device_and_plug_metrics():
    plug = hub_device(
        "plug-1",
        "Dehumidifier",
        "outlet",
        isOn=True,
        currentActivePower=180.5,
        currentAmps=0.8,
        currentVoltage=231.0,
        totalEnergyConsumed=42.25,
        lastSeen="2026-01-02T03:04:05+00:00",
    )
    main.collect_and_update_metrics(FakeHub([plug]))

    device = {"device_id": "plug-1", "name": "Dehumidifier", "type": "outlet"}
    assert value("dirigera_device_present", **device) == 1
    assert value("dirigera_device_on", **device) == 1
    assert value("dirigera_device_power_watts", **device) == 180.5
    expected_ts = datetime.datetime(2026, 1, 2, 3, 4, 5, tzinfo=datetime.timezone.utc).timestamp()
    assert value("dirigera_device_last_seen_timestamp", **device) == expected_ts

    outlet = {"device_id": "plug-1", "name": "Dehumidifier"}
    assert value("dirigera_outlet_on", **outlet) == 1
    assert value("dirigera_outlet_power_watts", **outlet) == 180.5
    assert value("dirigera_outlet_current_active_power_watts", **outlet) == 180.5
    assert value("dirigera_outlet_current_amps", **outlet) == 0.8
    assert value("dirigera_outlet_current_voltage_volts", **outlet) == 231.0
    assert value("dirigera_outlet_total_energy_consumed", **outlet) == 42.25


def test_sensor_gets_environment_and_battery_metrics():
    sensor = hub_device(
        "sensor-1",
        "Spare room",
        "sensor",
        "environmentSensor",
        currentTemperature=19.5,
        currentRH=61,
        batteryPercentage=87,
    )
    main.collect_and_update_metrics(FakeHub([sensor]))

    labels = {"device_id": "sensor-1", "name": "Spare room", "type": "sensor"}
    assert value("dirigera_device_temperature_celsius", **labels) == 19.5
    assert value("dirigera_device_humidity_percent", **labels) == 61
    assert value("dirigera_device_battery_percent", **labels) == 87
    # Not a plug, so no plug metrics.
    assert value("dirigera_outlet_on", device_id="sensor-1", name="Spare room") is None


def test_missing_values_become_zero_or_are_left_out():
    # A plug that reports nothing but its name, as the README's "Known limits"
    # describes: power and on/off become 0, everything else is left out.
    plug = hub_device("plug-2", "Spare plug", "outlet")
    main.collect_and_update_metrics(FakeHub([plug]))

    device = {"device_id": "plug-2", "name": "Spare plug", "type": "outlet"}
    assert value("dirigera_device_present", **device) == 1
    assert value("dirigera_device_on", **device) == 0
    assert value("dirigera_device_power_watts", **device) == 0
    for metric in (
        "dirigera_device_battery_percent",
        "dirigera_device_temperature_celsius",
        "dirigera_device_humidity_percent",
        "dirigera_device_last_seen_timestamp",
    ):
        assert value(metric, **device) is None, metric

    outlet = {"device_id": "plug-2", "name": "Spare plug"}
    assert value("dirigera_outlet_on", **outlet) == 0
    assert value("dirigera_outlet_power_watts", **outlet) == 0
    for metric in (
        "dirigera_outlet_current_active_power_watts",
        "dirigera_outlet_current_amps",
        "dirigera_outlet_current_voltage_volts",
        "dirigera_outlet_total_energy_consumed",
    ):
        assert value(metric, **outlet) is None, metric


def test_values_that_are_not_numbers_are_left_out():
    sensor = hub_device(
        "sensor-2",
        "Attic",
        "sensor",
        currentTemperature="warm",
        currentRH="damp",
        batteryPercentage="full",
        lastSeen="yesterday",
    )
    main.collect_and_update_metrics(FakeHub([sensor]))

    labels = {"device_id": "sensor-2", "name": "Attic", "type": "sensor"}
    assert value("dirigera_device_present", **labels) == 1
    for metric in (
        "dirigera_device_battery_percent",
        "dirigera_device_temperature_celsius",
        "dirigera_device_humidity_percent",
        "dirigera_device_last_seen_timestamp",
    ):
        assert value(metric, **labels) is None, metric


def test_falls_back_to_the_client_listing_when_get_fails():
    class OtherClient:
        def get(self, path):
            raise ConnectionError("no route to hub")

        def get_devices(self):
            return [hub_device("lamp-1", "Window lamp", "light", isOn=True)]

    main.collect_and_update_metrics(OtherClient())
    assert value("dirigera_device_on", device_id="lamp-1", name="Window lamp", type="light") == 1


def test_a_removed_device_loses_its_metrics():
    plug = hub_device("plug-1", "Heater", "outlet", isOn=True, currentActivePower=10)
    main.collect_and_update_metrics(FakeHub([plug]))
    device = {"device_id": "plug-1", "name": "Heater", "type": "outlet"}
    assert value("dirigera_device_present", **device) == 1

    # Unpaired: the hub now reports no devices at all. The old series must
    # go, not keep reporting present=1 and on=1 forever.
    main.collect_and_update_metrics(FakeHub([]))
    assert value("dirigera_device_present", **device) is None
    assert value("dirigera_device_on", **device) is None
    assert value("dirigera_outlet_on", device_id="plug-1", name="Heater") is None


def test_a_renamed_device_loses_its_old_series():
    main.collect_and_update_metrics(FakeHub([hub_device("plug-1", "Heater", "outlet", isOn=True)]))
    main.collect_and_update_metrics(
        FakeHub([hub_device("plug-1", "Studio heater", "outlet", isOn=True)])
    )
    assert value("dirigera_device_present", device_id="plug-1", name="Heater", type="outlet") is None
    assert (
        value("dirigera_device_present", device_id="plug-1", name="Studio heater", type="outlet")
        == 1
    )


def test_a_failed_listing_keeps_the_last_known_metrics():
    main.collect_and_update_metrics(FakeHub([hub_device("plug-1", "Heater", "outlet", isOn=True)]))

    class Broken:
        pass

    main.collect_and_update_metrics(Broken())
    device = {"device_id": "plug-1", "name": "Heater", "type": "outlet"}
    assert value("dirigera_device_present", **device) == 1
    assert value("dirigera_device_on", **device) == 1


def test_a_hub_that_cannot_list_devices_sets_nothing():
    class Broken:
        pass

    main.collect_and_update_metrics(Broken())
    assert value("dirigera_device_present", device_id="any", name="any", type="any") is None

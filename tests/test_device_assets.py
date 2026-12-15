import json
from pathlib import Path

import pytest

from idruide_modules.device_assets import IdruideDeviceAssetConnector, short_hostname

FEED = "https://sa.example.test/v1/events"
PUSH = "https://api.sekoia.test/api/v2/asset-management/asset-connector/conf-1"


def event(device_id, serial=None, hostname=None, os_type=200, **device):
    hw_info = {"hw_info": {"serial_number": serial}} if serial else {}
    return {
        "class_uid": 5001,
        "time": 1797344313705,
        "device": {"uid": serial, "hostname": hostname, "os": {"name": "OS", "type_id": os_type}, **hw_info, **device},
        "unmapped": {"deviceId": device_id},
    }


@pytest.fixture
def connector(tmp_path, monkeypatch):
    c = IdruideDeviceAssetConnector(data_path=tmp_path)
    c.module.configuration = {"base_url": "https://sa.example.test", "api_key": "a", "siem_api_key": "tok-siem"}
    c.module._connector_configuration_uuid = "conf-1"
    c.configuration = {"sekoia_base_url": "https://api.sekoia.test", "sekoia_api_key": "k", "frequency": 0}
    monkeypatch.setattr(c, "log", lambda *_, **__: None)
    return c


def page(events, cursor="c1"):
    return {"events": events, "nextCursor": cursor, "gap": False}


def test_the_serial_number_is_on_the_asset(connector, requests_mock):
    feed = requests_mock.get(FEED, json=page([event("D1", "SN1", "pc-ann.acme.fr", model="XPS"), {"class_uid": 5003}]))
    [asset] = connector.get_assets()
    assert feed.last_request.headers["Authorization"] == "Bearer tok-siem"
    assert (asset.device.uid, asset.device.hostname, asset.device.model) == ("SN1", "pc-ann", "XPS")
    assert asset.device.desc == "Serial number: SN1"
    assert [(e.name, e.value) for e in asset.enrichments] == [("serial_number", "SN1")]


def test_no_hostname_or_a_shared_one_goes_by_the_serial(connector, requests_mock):
    events = [
        event("D1", "SN1", "fedora"),
        event("D2", "SN2", "Fedora"),
        event("D3", "SN3", os_type=201, name="akita", imei_list=["1", "2"]),
        event("D4", "12345"),
        event("D5"),
        event("D1", "SN1", "fedora", model="latest"),
    ]
    requests_mock.get(FEED, json=page(events))
    assets = list(connector.get_assets())
    assert [a.device.hostname for a in assets] == ["SN1", "SN2", "SN3"]
    assert assets[0].device.model == "latest"
    phone = assets[2].device
    assert (phone.type, phone.os.type, phone.imei_list) == ("Mobile", "android", ["1", "2"])


def test_the_cursor_moves_only_once_sekoia_took_the_devices(connector, requests_mock):
    feed = requests_mock.get(FEED, json=page([event("D1", "SN1")]))
    requests_mock.post(PUSH, status_code=400)
    connector.asset_fetch_cycle()
    connector.asset_fetch_cycle()
    assert "cursor" not in feed.last_request.qs
    push = requests_mock.post(PUSH, json={})
    connector.asset_fetch_cycle()
    assert push.last_request.json()["items"][0]["device"]["uid"] == "SN1"
    connector.asset_fetch_cycle()
    assert feed.last_request.qs["cursor"] == ["c1"]
    connector.reset_checkpoint()
    assert len(list(connector.get_assets())) == 1
    assert "cursor" not in feed.last_request.qs


def test_short_hostname():
    assert short_hostname("a_b-1.x.y") == "a_b-1"
    assert not any(short_hostname(v) for v in (None, "", "localhost", "10.0.0.1", "Ann's iPad"))


def test_the_connector_json_is_registered():
    root = Path(__file__).parent.parent
    spec = json.loads((root / "connector_idruide_device_assets.json").read_text())
    assert f'"{spec["docker_parameters"]}"' in (root / "main.py").read_text()

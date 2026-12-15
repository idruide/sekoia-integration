import re
from collections import Counter
from collections.abc import Generator
from typing import Any

from sekoia_automation.asset_connector import AssetConnector
from sekoia_automation.asset_connector.models.connector import AssetList
from sekoia_automation.asset_connector.models.ocsf.base import Metadata, Product
from sekoia_automation.asset_connector.models.ocsf.device import (
    Device,
    DeviceEnrichmentObject,
    DeviceOCSFModel,
    DeviceTypeId,
    DeviceTypeStr,
    OperatingSystem,
    OSTypeId,
    OSTypeStr,
)
from sekoia_automation.storage import PersistentJSON

from idruide_modules import call

DEVICE_INVENTORY = 5001
PAGE = 1000
MOBILE_OS = (OSTypeId.ANDROID, OSTypeId.IOS, OSTypeId.IPADOS)


def short_hostname(value: str | None) -> str | None:
    """What Sekoia.io takes as a hostname: letters, digits, - and _, at least one letter, no domain."""
    short = (value or "").split(".")[0]
    valid = re.fullmatch(r"[\w-]+", short, re.ASCII) and re.search(r"[A-Za-z]", short)
    return short if valid and short.lower() not in ("localhost", "unknown", "null") else None


class IdruideDeviceAssetConnector(AssetConnector):
    """The managed devices, with their serial number, from the device inventory of the hub's OCSF feed."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.context = PersistentJSON("context.json", self._data_path)
        self._next: str | None = None
        self._push_failed = False

    # ponytail: the whole backlog (a daily snapshot, 14 days at most) is held in memory.
    def read_devices(self) -> list[dict]:
        """The latest inventory event of each device since the saved cursor."""
        with self.context as context:
            cursor = context.get("cursor")
        devices: dict[str, dict] = {}
        while True:
            query = f"?limit={PAGE}" + (f"&cursor={cursor}" if cursor else "")
            page = call(self.module.configuration, "siem_api_key", "GET", f"/v1/events{query}")
            for event in page["events"]:
                if event["class_uid"] == DEVICE_INVENTORY:
                    devices[event["unmapped"]["deviceId"]] = event
            cursor = page["nextCursor"]
            if len(page["events"]) < PAGE:
                self._next = cursor
                return list(devices.values())

    def get_assets(self) -> Generator[DeviceOCSFModel]:
        events = self.read_devices()
        # Sekoia.io merges the devices of one hostname: those that share one go by their serial number
        names = Counter((short_hostname(e["device"].get("hostname")) or "").lower() for e in events)
        for event in events:
            device = event["device"]
            hostname = short_hostname(device.get("hostname"))
            if hostname is None or names[hostname.lower()] > 1:
                hostname = short_hostname(device.get("hw_info", {}).get("serial_number"))
            if hostname is None:
                device_id = event["unmapped"]["deviceId"]
                self.log(f"Device {device_id} skipped: no usable hostname or serial number", level="warning")
                continue
            yield self.to_asset(event, hostname)

    def to_asset(self, event: dict, hostname: str) -> DeviceOCSFModel:
        device = event["device"]
        serial = device.get("hw_info", {}).get("serial_number")
        os = device.get("os", {})
        os_type = OSTypeId(os["type_id"]) if os.get("type_id") in list(OSTypeId) else OSTypeId.OTHER
        kind = "MOBILE" if os_type in MOBILE_OS else "UNKNOWN"
        return DeviceOCSFModel(
            activity_id=2,
            activity_name="Collect",
            category_name="Discovery",
            category_uid=5,
            class_name="Device Inventory Info",
            class_uid=DEVICE_INVENTORY,
            type_name="Device Inventory Info: Collect",
            type_uid=500102,
            time=event["time"] / 1000,
            metadata=Metadata(product=Product(name="Secure Access", vendor_name="idruide"), version="1.5.0"),
            device=Device(
                type=DeviceTypeStr[kind],
                type_id=DeviceTypeId[kind],
                uid=serial or device.get("uid") or event["unmapped"]["deviceId"],
                hostname=hostname,
                name=device.get("name"),
                desc=f"Serial number: {serial}" if serial else None,
                os=OperatingSystem(name=os.get("name"), type=OSTypeStr[os_type.name], type_id=os_type),
                vendor_name=device.get("vendor_name"),
                model=device.get("model"),
                imei_list=device.get("imei_list"),
                is_managed=True,
            ),
            enrichments=[DeviceEnrichmentObject(name="serial_number", value=serial)] if serial else None,
        )

    def post_assets_to_api(self, assets: AssetList, asset_connector_api_url: str) -> dict[str, str] | None:
        response = super().post_assets_to_api(assets, asset_connector_api_url)
        self._push_failed = self._push_failed or response is None
        return response

    def asset_fetch_cycle(self) -> None:
        """Moves the cursor once every batch of the cycle was taken; otherwise the next cycle sends them again."""
        self._next = None
        self._push_failed = False
        super().asset_fetch_cycle()
        if self._next and not self._push_failed:
            with self.context as context:
                context["cursor"] = self._next

    def update_checkpoint(self) -> None:
        """Called by the SDK after each batch: too early, see asset_fetch_cycle."""

    def reset_checkpoint(self) -> None:
        with self.context as context:
            context.pop("cursor", None)

    def get_mapped_fields(self) -> dict[str, str]:
        return {
            "device.hostname": "device.hostname",
            "device.hw_info.serial_number": "device.uid, device.desc, enrichments.serial_number",
            "device.imei_list": "device.imei_list",
            "device.model": "device.model",
            "device.name": "device.name",
            "device.os": "device.os",
            "device.vendor_name": "device.vendor_name",
        }

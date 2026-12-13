"""A child device (Home Assistant 2026.12) has no maker nor model: they are read on its parent (Énergie issue 60)."""
import unittest

from custom_components.hestia_comfort.discovery import maker_model


class Device:
    def __init__(self, id, manufacturer=None, model=None):
        self.id, self.manufacturer, self.model, self.parent_device_id = id, manufacturer, model, None


class Child:
    """Like ChildDeviceEntry: asking it for its maker or model is what Home Assistant warns about."""
    def __init__(self, id, parent):
        self.id, self.parent_device_id = id, parent

    @property
    def manufacturer(self):
        raise AssertionError("manufacturer asked of a child device")

    @property
    def model(self):
        raise AssertionError("model asked of a child device")


class Devices:
    def __init__(self, *items):
        self.items = {d.id: d for d in items}

    def async_get(self, device_id):
        return self.items.get(device_id)


class ChildDeviceTest(unittest.TestCase):
    def test_plain_device_keeps_its_own(self):
        device = Device("a", "IKEA", "E2112")
        self.assertEqual(maker_model(Devices(device), device), ("IKEA", "E2112"))

    def test_child_reads_its_parent_and_is_never_asked(self):
        parent, child = Device("p", "IKEA", "VINDSTYRKA"), Child("c", "p")
        self.assertEqual(maker_model(Devices(parent, child), child), ("IKEA", "VINDSTYRKA"))

    def test_child_without_parent_or_no_device(self):
        child = Child("c", "gone")
        self.assertEqual(maker_model(Devices(child), child), (None, None))
        self.assertEqual(maker_model(Devices(), None), (None, None))

    def test_grandchild_is_not_followed_further(self):
        child, grandchild = Child("c", "p"), Child("g", "c")
        self.assertEqual(maker_model(Devices(Device("p", "IKEA"), child, grandchild), grandchild), (None, None))


if __name__ == "__main__":
    unittest.main()

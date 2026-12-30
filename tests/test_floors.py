"""A room's floor: its area's in Home Assistant, else the one chosen in Confort."""
from test_ha_adapter import AdapterFixture
from homeassistant.helpers import area_registry as ar, floor_registry as fr
from custom_components.hestia_comfort.floors import room_floor, floor_catalog
from custom_components.hestia_comfort.configuration import Configuration


class FloorRegistryTests(AdapterFixture):
    async def test_area_is_authoritative_and_changes_are_live(self):
        registry=fr.async_get(self.hass)
        low=registry.async_create('Bas',level=0); high=registry.async_create('Haut',level=1)
        ar.async_get(self.hass).async_update('salon',floor_id=low.floor_id)
        config={'area_id':'salon','floor_id':high.floor_id}
        self.assertEqual(room_floor(self.hass,config)['floor_id'],low.floor_id)
        ar.async_get(self.hass).async_update('salon',floor_id=high.floor_id)
        registry.async_update(high.floor_id,name='Premier')
        self.assertEqual(room_floor(self.hass,config)['name'],'Premier')
        registry.async_delete(high.floor_id)
        self.assertIsNone(room_floor(self.hass,config))

    async def test_free_room_optional_floor_validation(self):
        f=fr.async_get(self.hass).async_create('RDC',level=0)
        service=Configuration(self.hass)
        from unittest.mock import patch
        config={'name':'Libre','sources':{'indoor_temperature':'sensor.inside'},'floor_id':f.floor_id}
        with patch('custom_components.hestia_comfort.configuration.candidate',return_value={'warnings':[]}):
            clean,_=service.validate(config);self.assertEqual(clean['floor_id'],f.floor_id)
            clean,_=service.validate({**config,'floor_id':None});self.assertIsNone(clean['floor_id'])
            with self.assertRaises(ValueError):service.validate({**config,'floor_id':'removed'})
        self.assertEqual(floor_catalog(self.hass)[0]['level'],0)

    async def test_free_floor_is_saved_and_can_be_cleared(self):
        from unittest.mock import patch
        floor = fr.async_get(self.hass).async_create('Premier', level=1)
        self.hass.config_entries._entries[self.entry.entry_id] = self.entry
        service = Configuration(self.hass)
        payload = {'name': 'Libre', 'area_id': None, 'floor_id': floor.floor_id,
                   'sources': {'indoor_temperature': 'sensor.inside'}}
        with patch('custom_components.hestia_comfort.configuration.candidate', return_value={'warnings': []}):
            saved = await service.save(payload, service.revision(), self.entry.entry_id)
            self.assertEqual(self.entry.options['floor_id'], floor.floor_id)
            self.assertEqual(saved['rooms'][0]['floor']['name'], 'Premier')
            await service.save({**payload, 'floor_id': None}, service.revision(), self.entry.entry_id)
            self.assertIsNone(self.entry.options['floor_id'])
            self.assertIsNone(room_floor(self.hass, dict(self.entry.options)))


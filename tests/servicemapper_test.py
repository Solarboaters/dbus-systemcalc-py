import context
import patches
from base import TestSystemCalcBase


class ServiceMapperReplacementTest(TestSystemCalcBase):
	path = '/ServiceMapping/com_victronenergy_temperature_7'

	def add_sensor(self, name, instance=7):
		service = 'com.victronenergy.temperature.' + name
		self._add_device(service, {'/DeviceInstance': instance, '/Temperature': 20})
		return service

	def test_removing_old_service_preserves_replacement(self):
		old = self.add_sensor('old')
		new = self.add_sensor('new')
		self.assertEqual(self._service[self.path], new)
		self._remove_device(old)
		self.assertEqual(self._service[self.path], new)
		self._remove_device(new)
		self.assertNotIn(self.path, self._service)

	def test_removing_replacement_first_allows_instance_reuse(self):
		other = self.add_sensor('other', 8)
		old = self.add_sensor('old')
		new = self.add_sensor('new')
		self._remove_device(new)
		self._remove_device(old)
		self.assertNotIn(self.path, self._service)

		returning = self.add_sensor('returning')
		self._check_values({
			self.path: returning,
			'/ServiceMapping/com_victronenergy_temperature_8': other})

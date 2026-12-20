import context
import patches
from base import TestSystemCalcBase

class PvProductIdTest(TestSystemCalcBase):
	def test_late_and_changed_product_ids_are_published(self):
		service = 'com.victronenergy.pvinverter.test'
		self._add_device(service, {'/ProductId': None, '/Position': 1})
		self._check_values({'/PvInvertersProductIds': []})
		for product_id in (123, 0, 456):
			self._monitor.set_value(service, '/ProductId', product_id)
			self._update_values()
			self._check_values({'/PvInvertersProductIds': [product_id]})
		self._remove_device(service)
		self._check_values({'/PvInvertersProductIds': []})

	def test_product_ids_with_two_inverters_and_a_reconnect(self):
		first = 'com.victronenergy.pvinverter.first'
		second = 'com.victronenergy.pvinverter.second'
		for instance, service in enumerate((first, second), 1):
			self._add_device(service, {'/DeviceInstance': instance, '/ProductId': 123, '/Position': 1})
		self._check_values({'/PvInvertersProductIds': [123]})

		self._monitor.set_value(first, '/ProductId', None)
		self._check_values({'/PvInvertersProductIds': [123]})
		self._monitor.set_value(first, '/ProductId', 0)
		self.assertCountEqual(self._service['/PvInvertersProductIds'], [0, 123])

		self._remove_device(second)
		self._check_values({'/PvInvertersProductIds': [0]})
		self._add_device(second, {'/DeviceInstance': 2, '/ProductId': None, '/Position': 1})
		self._check_values({'/PvInvertersProductIds': [0]})
		self._monitor.set_value(second, '/ProductId', 456)
		self.assertCountEqual(self._service['/PvInvertersProductIds'], [0, 456])

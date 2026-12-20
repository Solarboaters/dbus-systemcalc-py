import context
import patches
from base import TestSystemCalcBase


class InverterCurrentFallbackTest(TestSystemCalcBase):
	def test_current_without_power(self):
		self._add_device('com.victronenergy.inverter.test', {
			'/Dc/0/Voltage': 48, '/Dc/0/Current': -5})
		self._update_values()
		self._check_values({'/Dc/InverterCharger/Current': -5,
			'/Dc/InverterCharger/Power': -240})

	def test_current_without_voltage_or_power(self):
		self._add_device('com.victronenergy.inverter.test', {
			'/Dc/0/Voltage': None, '/Dc/0/Current': -5})
		self._update_values()
		self._check_values({'/Dc/InverterCharger/Current': -5,
			'/Dc/InverterCharger/Power': None})

	def test_current_is_summed_across_devices(self):
		for i in range(2):
			self._add_device('com.victronenergy.inverter.test%d' % i, {
				'/DeviceInstance': i, '/Dc/0/Voltage': 48,
				'/Dc/0/Current': -5})
		self._update_values()
		self._check_values({'/Dc/InverterCharger/Current': -10,
			'/Dc/InverterCharger/Power': -480})

	def test_measured_zero_current_takes_precedence_over_ac_power(self):
		service = 'com.victronenergy.inverter.test'
		self._add_device(service, {
			'/Dc/0/Voltage': 48, '/Dc/0/Current': None, '/Ac/Out/L1/P': 96})
		self._update_values()
		self._check_values({'/Dc/InverterCharger/Current': -2,
			'/Dc/InverterCharger/Power': -96})

		self._monitor.set_value(service, '/Dc/0/Current', 0)
		self._update_values()
		self._check_values({'/Dc/InverterCharger/Current': 0,
			'/Dc/InverterCharger/Power': 0})

	def test_mixed_devices_during_voltage_loss_and_recovery(self):
		self._add_device('com.victronenergy.inverter.test', {
			'/DeviceInstance': 0, '/Dc/0/Voltage': 48,
			'/Dc/0/Current': -2, '/Dc/0/Power': -100})
		multi = 'com.victronenergy.multi.test'
		self._add_device(multi, {
			'/DeviceInstance': 1, '/Dc/0/Voltage': 50, '/Dc/0/Current': 2})
		self._update_values()
		self._check_values({'/Dc/InverterCharger/Current': 0,
			'/Dc/InverterCharger/Power': 0})

		self._monitor.set_value(multi, '/Dc/0/Voltage', None)
		self._monitor.set_value(multi, '/Dc/0/Current', 3)
		self._update_values()
		self._check_values({'/Dc/InverterCharger/Current': 1,
			'/Dc/InverterCharger/Power': -100})

		self._monitor.set_value(multi, '/Dc/0/Voltage', 48)
		self._update_values()
		self._check_values({'/Dc/InverterCharger/Current': 1,
			'/Dc/InverterCharger/Power': 44})

import context
import patches
from base import TestSystemCalcBase

class GeneratorStartTimeTest(TestSystemCalcBase):
	def test_running_generator_preserves_its_reported_start_time(self):
		service = 'com.victronenergy.generator.test'
		self._add_device(service, {'/RunningByConditionCode': 1,
			'/Runtime': 120, '/LastStartTime': 1700000000})
		self._update_values()
		self._check_values({'/Ac/Genset/LastStartTime': 1700000000})
		self._monitor.set_value(service, '/LastStartTime', 1700000100)
		self._update_values()
		self._check_values({'/Ac/Genset/LastStartTime': 1700000100})

	def test_late_report_replaces_local_start_time_until_the_next_start(self):
		from unittest.mock import patch

		service = 'com.victronenergy.generator.test'
		self._add_device(service, {'/RunningByConditionCode': 0,
			'/Runtime': 0, '/LastStartTime': None})
		self._update_values()

		self._monitor.set_value(service, '/RunningByConditionCode', 1)
		with patch('delegates.genset.time', return_value=1700000010):
			self._update_values()
		self._check_values({'/Ac/Genset/LastStartTime': 1700000010})

		self._monitor.set_value(service, '/LastStartTime', 1700000000)
		self._update_values()
		self._check_values({'/Ac/Genset/LastStartTime': 1700000000})
		self._monitor.set_value(service, '/LastStartTime', None)
		self._update_values()
		self._check_values({'/Ac/Genset/LastStartTime': 1700000000})

		self._monitor.set_value(service, '/RunningByConditionCode', 0)
		self._update_values()
		self._check_values({'/Ac/Genset/LastStartTime': 1700000000})
		self._monitor.set_value(service, '/RunningByConditionCode', 1)
		with patch('delegates.genset.time', return_value=1700000300):
			self._update_values()
		self._check_values({'/Ac/Genset/LastStartTime': 1700000300})

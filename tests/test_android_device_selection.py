from importlib import import_module
from subprocess import CalledProcessError
from unittest import TestCase
from unittest.mock import patch


android = import_module('doku2d.android.run_android')
DEVICE_LIST = 'List of devices attached\nusb-phone\tdevice\n'


class AndroidDeviceSelectionTests(TestCase):
    def test_a_working_adb_survives_a_failed_listing_in_either_order(self):
        working = (['native-adb'], [])
        broken = (['other-adb'], [])
        error = CalledProcessError(1, ['other-adb', 'devices'], stderr='daemon failed')
        cases = (
            ((working, broken), (DEVICE_LIST, error)),
            ((broken, working), (error, DEVICE_LIST)),
        )
        for commands, results in cases:
            with self.subTest(commands=commands):
                with patch.object(android, '_adb_commands', return_value=iter(commands)):
                    with patch.object(android.subprocess, 'check_output', side_effect=results):
                        self.assertEqual(android._select_device(None), ('usb-phone', *working))

    def test_unavailable_wsl_does_not_discard_the_native_device(self):
        def commands():
            yield ['native-adb'], []
            raise RuntimeError('WSL unavailable')

        with patch.object(android, '_adb_commands', commands):
            with patch.object(android.subprocess, 'check_output', return_value=DEVICE_LIST):
                self.assertEqual(android._select_device(None), ('usb-phone', ['native-adb'], []))

    def test_adb_reports_a_listing_error_when_no_backend_can_query_devices(self):
        command = ['broken-adb']
        error = CalledProcessError(1, command + ['devices'], stderr='daemon failed')
        with patch.object(android, '_adb_commands', return_value=iter([(command, [])])):
            with patch.object(android.subprocess, 'check_output', side_effect=error):
                with self.assertRaisesRegex(RuntimeError, 'Could not query Android devices: daemon failed'):
                    android._select_device(None)

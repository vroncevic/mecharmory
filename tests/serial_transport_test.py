# -*- coding: UTF-8 -*-

'''
Module
    serial_transport_test.py
Copyright
    Copyright (C) 2027 Vladimir Roncevic <elektron.ronca@gmail.com>
    mecharmory is free software: you can redistribute it and/or modify it
    under the terms of the GNU General Public License as published by the
    Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.
    mecharmory is distributed in the hope that it will be useful, but
    WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
    See the GNU General Public License for more details.
    You should have received a copy of the GNU General Public License along
    with this program. If not, see <http://www.gnu.org/licenses/>.
Info
    Unit tests for SerialTransport, SerialService, SerialRxWorker, and SerialListenerHub.
'''

from __future__ import annotations

from time import sleep
from unittest import TestCase, main
from unittest.mock import MagicMock, patch

from serial import SerialException

from mecharmory.core.service.serial.serial_listener_hub import SerialListenerHub
from mecharmory.core.service.serial.serial_rx_worker import SerialRxWorker
from mecharmory.core.service.serial.serial_service import SerialService
from mecharmory.infrastructure.communication.serial_transport import SerialTransport

__author__ = 'Vladimir Roncevic'
__copyright__ = '(C) 2027, https://github.com/vroncevic/mecharmory'
__credits__ = ['Vladimir Roncevic', 'Python Software Foundation']
__license__ = 'https://github.com/vroncevic/mecharmory/blob/dev/LICENSE'
__version__ = '1.0.1'
__maintainer__ = 'Vladimir Roncevic'
__email__ = 'elektron.ronca@gmail.com'
__status__ = 'Updated'


class TestSerialTransportAndService(TestCase):
    '''
        Test cases for SerialTransport, SerialListenerHub, SerialRxWorker, and SerialService.

        It defines:

            :methods:
                | test_serial_transport_lifecycle - Tests open, write, read, close, and error paths.
                | test_serial_listener_hub_exceptions - Tests callback error isolation in hub.
                | test_serial_rx_worker_running_and_errors - Tests worker status and read errors.
                | test_serial_service_branches - Tests virtual mode switching and failure paths.
    '''

    def test_serial_transport_lifecycle(self) -> None:
        '''
            Tests SerialTransport open, write_line, read_line, close, and exception handling.

            :exceptions: None.
        '''
        transport = SerialTransport()
        self.assertFalse(transport.is_open())
        self.assertFalse(transport.write_line('PING'))
        self.assertIsNone(transport.read_line())

        mock_serial = MagicMock()
        mock_serial.is_open = True
        mock_serial.in_waiting = 5
        mock_serial.readline.return_value = b'PONG\n'

        with patch('mecharmory.infrastructure.communication.serial_transport.Serial', return_value=mock_serial):
            self.assertTrue(transport.open('/dev/ttyACM0', 115200))
            self.assertTrue(transport.is_open())
            self.assertTrue(transport.write_line('PING'))
            self.assertEqual(transport.read_line(), 'PONG')

            mock_serial.in_waiting = 0
            self.assertIsNone(transport.read_line())

            mock_serial.in_waiting = 5
            mock_serial.readline.side_effect = SerialException('read err')
            self.assertIsNone(transport.read_line())

            mock_serial.write.side_effect = SerialException('write err')
            self.assertFalse(transport.write_line('PING'))

            mock_serial.close.side_effect = SerialException('close err')
            transport.close()
            self.assertFalse(transport.is_open())

        with patch(
            'mecharmory.infrastructure.communication.serial_transport.Serial',
            side_effect=SerialException('open err')
        ):
            self.assertFalse(transport.open('/dev/ttyBad', 115200))

    def test_serial_listener_hub_exceptions(self) -> None:
        '''
            Tests SerialListenerHub isolates exceptions raised by registered callbacks.

            :exceptions: None.
        '''
        hub = SerialListenerHub()
        received: list[str] = []
        statuses: list[tuple[bool, str]] = []

        def bad_rx(_line: str) -> None:
            raise RuntimeError('rx err')

        def bad_status(_conn: bool, _msg: str) -> None:
            raise RuntimeError('status err')

        hub.register_rx_callback(bad_rx)
        hub.register_rx_callback(received.append)
        hub.register_status_callback(bad_status)
        hub.register_status_callback(lambda c, m: statuses.append((c, m)))

        hub.notify_rx('PONG')
        hub.notify_status(True, 'Connected')
        self.assertEqual(received, ['PONG'])
        self.assertEqual(statuses, [(True, 'Connected')])

    def test_serial_rx_worker_running_and_errors(self) -> None:
        '''
            Tests SerialRxWorker is_running and exception resilience inside polling loop.

            :exceptions: None.
        '''
        worker = SerialRxWorker()
        self.assertFalse(worker.is_running())

        mock_transport = MagicMock()
        mock_transport.is_open.return_value = True
        calls = {'count': 0}

        def flaky_read() -> str | None:
            calls['count'] += 1
            if calls['count'] == 1:
                raise RuntimeError('transient read failure')
            worker.stop()
            return None

        mock_transport.read_line.side_effect = flaky_read
        worker.start(mock_transport, lambda _line: None)
        self.assertTrue(worker.is_running() or calls['count'] >= 1)
        sleep(0.08)
        worker.stop()
        self.assertFalse(worker.is_running())

    def test_serial_service_branches(self) -> None:
        '''
            Tests SerialService virtual mode toggle while connected, failed connect, and closed send.

            :exceptions: None.
        '''
        hw = MagicMock()
        hw.is_open.return_value = False
        hw.open.return_value = False
        virt = MagicMock()
        virt.is_open.return_value = True
        virt.open.return_value = True

        service = SerialService(hw_transport=hw, virt_transport=virt)
        self.assertFalse(service.is_virtual_mode())
        self.assertFalse(service.send_line('PING'))
        self.assertFalse(service.connect('/dev/bad', 115200))

        service.set_virtual_mode(True)
        self.assertTrue(service.is_virtual_mode())
        # Switching mode while connected triggers disconnect()
        service.set_virtual_mode(False)
        self.assertTrue(virt.close.called)


if __name__ == '__main__':
    main()

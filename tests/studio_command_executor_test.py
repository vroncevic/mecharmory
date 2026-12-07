# -*- coding: UTF-8 -*-

'''
Module
    studio_command_executor_test.py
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
    Unit tests for StudioCommandExecutor command dispatching and options handling.
'''

from __future__ import annotations

from unittest import TestCase, main
from unittest.mock import MagicMock

from mecharmory.infrastructure.command.studio_command_definition import (
    StudioCommandDefinition,
)
from mecharmory.infrastructure.command.studio_command_executor import (
    StudioCommandExecutor,
)

__author__ = 'Vladimir Roncevic'
__copyright__ = '(C) 2027, https://github.com/vroncevic/mecharmory'
__credits__ = ['Vladimir Roncevic', 'Python Software Foundation']
__license__ = 'https://github.com/vroncevic/mecharmory/blob/dev/LICENSE'
__version__ = '1.0.1'
__maintainer__ = 'Vladimir Roncevic'
__email__ = 'elektron.ronca@gmail.com'
__status__ = 'Updated'


class TestStudioCommandExecutor(TestCase):
    '''
        Test cases for StudioCommandExecutor.

        It defines:

            :methods:
                | test_execute_not_initialized - Tests failure when gui or service uninitialized.
                | test_execute_full_options - Tests virtual mode, port connect, script file, and start.
                | test_execute_exception - Tests exception catching during execution.
                | test_definition_and_str - Tests get_definition and string representation.
    '''

    def test_execute_not_initialized(self) -> None:
        '''
            Tests execute returning error when GUI or service is not initialized.

            :exceptions: None.
        '''
        defn = StudioCommandDefinition()
        gui = MagicMock()
        gui.is_initialized.return_value = False
        service = MagicMock()
        service.is_initialized.return_value = True

        executor = StudioCommandExecutor(defn, gui)
        res = executor.execute(params={}, service=service)
        self.assertEqual(res.get('returncode'), 1)

    def test_execute_full_options(self) -> None:
        '''
            Tests execute with virtual mode, port/baudrate, and script file options.

            :exceptions: None.
        '''
        defn = StudioCommandDefinition()
        gui = MagicMock()
        gui.is_initialized.return_value = True
        service = MagicMock()
        service.is_initialized.return_value = True
        service.get_storage.return_value.load_text_file.return_value = '# comment\nHOME\n\nPING\n'

        executor = StudioCommandExecutor(defn, gui)
        res = executor.execute(
            params={
                'virtual': 'enable',
                'port': '/dev/ttyACM0',
                'baudrate': '115200',
                'file': 'script.mecha'
            },
            service=service
        )
        self.assertEqual(res.get('returncode'), 0)
        service.get_serial_service.return_value.set_virtual_mode.assert_called_once_with(True)
        service.get_serial_service.return_value.connect.assert_called_once_with('/dev/ttyACM0', 115200)
        self.assertEqual(service.get_serial_service.return_value.send_line.call_count, 2)
        gui.start.assert_called_once()

    def test_execute_exception(self) -> None:
        '''
            Tests execute gracefully catching runtime exceptions.

            :exceptions: None.
        '''
        defn = StudioCommandDefinition()
        gui = MagicMock()
        gui.is_initialized.return_value = True
        gui.start.side_effect = RuntimeError('gui crash')
        service = MagicMock()
        service.is_initialized.return_value = True

        executor = StudioCommandExecutor(defn, gui)
        res = executor.execute(params={}, service=service)
        self.assertEqual(res.get('returncode'), 1)
        self.assertIn('gui crash', str(res.get('stderr')))

    def test_definition_and_str(self) -> None:
        '''
            Tests get_definition and string representation.

            :exceptions: None.
        '''
        defn = StudioCommandDefinition()
        gui = MagicMock()
        executor = StudioCommandExecutor(defn, gui)
        self.assertIs(executor.get_definition(), defn)
        self.assertIsInstance(str(executor), str)


if __name__ == '__main__':
    main()

# -*- coding: UTF-8 -*-

'''
Module
    engine_test.py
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
    Unit tests for Mecharmory engine initialization and command processing.
'''

from __future__ import annotations

from unittest import TestCase, main
from unittest.mock import MagicMock, patch

from ats_utilities.exceptions.ats_value_error import ATSValueError

from mecharmory.engine import Mecharmory
from mecharmory.setup.factory import MecharmoryBundleFactory

__author__ = 'Vladimir Roncevic'
__copyright__ = '(C) 2027, https://github.com/vroncevic/mecharmory'
__credits__ = ['Vladimir Roncevic', 'Python Software Foundation']
__license__ = 'https://github.com/vroncevic/mecharmory/blob/dev/LICENSE'
__version__ = '1.0.1'
__maintainer__ = 'Vladimir Roncevic'
__email__ = 'elektron.ronca@gmail.com'
__status__ = 'Updated'


class TestMecharmoryEngine(TestCase):
    '''
        Test cases for Mecharmory main engine.

        It defines:

            :methods:
                | test_init_and_process_success - Tests successful engine init and process.
                | test_process_cli_failure - Tests process returning False on non-zero returncode.
                | test_init_validation_error - Tests init handling ATSValueError.
                | test_init_unexpected_error - Tests init handling unexpected Exception.
                | test_process_not_initialized - Tests process when engine is not initialized.
                | test_process_ats_error - Tests process handling ATSValueError.
                | test_process_unexpected_error - Tests process handling unexpected Exception.
    '''

    def test_init_and_process_success(self) -> None:
        '''
            Tests successful engine initialization and command processing.

            :exceptions: None.
        '''
        bundle = MecharmoryBundleFactory.create_bundle()
        try:
            engine = Mecharmory(bundle)
            self.assertTrue(engine.is_initialized())
            with patch.object(bundle.cli, 'run', return_value={'returncode': 0, 'stdout': '', 'stderr': ''}):
                self.assertTrue(engine.process(verbose=True))
        finally:
            bundle.gui.stop()

    def test_process_cli_failure(self) -> None:
        '''
            Tests process returning False when CLI returns non-zero returncode.

            :exceptions: None.
        '''
        bundle = MecharmoryBundleFactory.create_bundle()
        try:
            engine = Mecharmory(bundle)
            with patch.object(bundle.cli, 'run', return_value={'returncode': 1, 'stdout': '', 'stderr': 'err'}):
                self.assertFalse(engine.process())
        finally:
            bundle.gui.stop()

    def test_init_validation_error(self) -> None:
        '''
            Tests init gracefully catching ATSValueError on invalid bundle.

            :exceptions: None.
        '''
        with patch('mecharmory.engine.stdout') as mock_out:
            engine = Mecharmory(None)  # type: ignore[arg-type]
            self.assertFalse(engine.is_initialized())
            self.assertTrue(mock_out.write.called)

    def test_init_unexpected_error(self) -> None:
        '''
            Tests init gracefully catching unexpected Exception.

            :exceptions: None.
        '''
        with patch('mecharmory.engine.MecharmoryBundleValidator.validate', side_effect=RuntimeError('boom')), \
                patch('mecharmory.engine.stdout') as mock_out:
            engine = Mecharmory(MagicMock())
            self.assertFalse(engine.is_initialized())
            self.assertTrue(mock_out.write.called)

    def test_process_not_initialized(self) -> None:
        '''
            Tests process when engine is not initialized.

            :exceptions: None.
        '''
        with patch('mecharmory.engine.stdout') as mock_out:
            engine = Mecharmory(None)  # type: ignore[arg-type]
            self.assertFalse(engine.process())
            self.assertTrue(mock_out.write.called)

    def test_process_ats_error(self) -> None:
        '''
            Tests process catching ATSValueError raised during CLI run.

            :exceptions: None.
        '''
        bundle = MecharmoryBundleFactory.create_bundle()
        try:
            engine = Mecharmory(bundle)
            with patch.object(bundle.cli, 'run', side_effect=ATSValueError('bad value')), \
                    patch('mecharmory.engine.stdout') as mock_out:
                self.assertFalse(engine.process())
                self.assertTrue(mock_out.write.called)
        finally:
            bundle.gui.stop()

    def test_process_unexpected_error(self) -> None:
        '''
            Tests process catching unexpected Exception raised during CLI run.

            :exceptions: None.
        '''
        bundle = MecharmoryBundleFactory.create_bundle()
        try:
            engine = Mecharmory(bundle)
            with patch.object(bundle.cli, 'run', side_effect=RuntimeError('crash')), \
                    patch('mecharmory.engine.stdout') as mock_out:
                self.assertFalse(engine.process())
                self.assertTrue(mock_out.write.called)
        finally:
            bundle.gui.stop()


if __name__ == '__main__':
    main()

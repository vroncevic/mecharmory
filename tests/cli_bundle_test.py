# -*- coding: UTF-8 -*-

'''
Module
    cli_bundle_test.py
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
    Unit tests for CLI bundle setup components.
'''

from __future__ import annotations

from unittest import TestCase, main
from unittest.mock import MagicMock, patch

from ats_utilities.exceptions.ats_runtime_error import ATSRuntimeError

from mecharmory.infrastructure.cli.engine import CLI
from mecharmory.infrastructure.cli.setup.bundle import CLIBundle
from mecharmory.infrastructure.cli.setup.dep_validator import CLIBundleDependenciesValidator
from mecharmory.infrastructure.cli.setup.keys import CLIBundleKeys
from mecharmory.infrastructure.cli.setup.opt_validator import CLIBundleOptionsValidator
from mecharmory.infrastructure.cli.setup.options import CLIBundleOptions
from mecharmory.infrastructure.cli.setup.registry import CLIBundleRegistry
from mecharmory.infrastructure.cli.setup.factory import CLIBundleFactory
from mecharmory.infrastructure.cli.setup.validator import CLIBundleValidator
from mecharmory.infrastructure.command.studio_command_definition import StudioCommandDefinition
from mecharmory.setup.factory import MecharmoryBundleFactory

__author__ = 'Vladimir Roncevic'
__copyright__ = '(C) 2027, https://github.com/vroncevic/mecharmory'
__credits__ = ['Vladimir Roncevic', 'Python Software Foundation']
__license__ = 'https://github.com/vroncevic/mecharmory/blob/dev/LICENSE'
__version__ = '1.0.1'
__maintainer__ = 'Vladimir Roncevic'
__email__ = 'elektron.ronca@gmail.com'
__status__ = 'Updated'


class TestCLIBundle(TestCase):
    '''
        Test cases for CLI bundle setup.

        It defines:

            :methods:
                | test_keys_mapping - Tests dependency and option key mappings.
                | test_versions - Tests registry and factory version retrieval.
                | test_studio_command_definition - Tests CLI studio command definition.
    '''

    def test_keys_mapping(self) -> None:
        '''Tests dependency and option key mappings.'''
        dep_map = CLIBundleKeys.get_dependency_to_type()
        self.assertIn(CLIBundleKeys.DEPENDENCY_SERVICE, dep_map)
        self.assertIn(CLIBundleKeys.DEPENDENCY_PARSER, dep_map)
        self.assertIn(CLIBundleKeys.DEPENDENCY_COMMANDS, dep_map)

        opt_map = CLIBundleKeys.get_option_to_type()
        self.assertIn(CLIBundleKeys.OPTION_SERVICE, opt_map)
        self.assertIn(CLIBundleKeys.OPTION_PARSER, opt_map)
        self.assertIn(CLIBundleKeys.OPTION_GUI, opt_map)

    def test_versions(self) -> None:
        '''Tests registry and factory version retrieval.'''
        self.assertEqual(CLIBundleRegistry.get_version(), '1.0.1')
        self.assertEqual(CLIBundleFactory.get_version(), '1.0.1')

    def test_studio_command_definition(self) -> None:
        '''Tests CLI studio command definition.'''
        cmd = StudioCommandDefinition()
        self.assertEqual(cmd.name, 'studio')
        self.assertIn('Robotic Arm Studio', cmd.help_text)
        options = cmd.options
        option_names = [opt.name for opt in options]
        self.assertIn('--config', option_names)
        self.assertIn('--file', option_names)
        self.assertIn('--port', option_names)
        self.assertIn('--baudrate', option_names)
        self.assertIn('--virtual', option_names)
        self.assertIn('--verbose', option_names)
        self.assertIsInstance(str(cmd), str)

    def test_cli_validators_and_bundle_to_dict(self) -> None:
        '''
            Tests CLI bundle, options, and dependencies validators and to_dict.

            :exceptions: None.
        '''
        root_bundle = MecharmoryBundleFactory.create_bundle()
        try:
            opts = CLIBundleOptions(
                service=root_bundle.service,
                parser=root_bundle.base.option_manager,
                gui=root_bundle.gui
            )
            self.assertTrue(CLIBundleOptionsValidator.is_valid(opts))
            self.assertFalse(CLIBundleOptionsValidator.is_valid(None))  # type: ignore[arg-type]

            cli_bundle: CLIBundle = CLIBundleFactory.create_bundle(options=opts)
            self.assertTrue(CLIBundleValidator.is_valid(cli_bundle))
            self.assertFalse(CLIBundleValidator.is_valid(None))  # type: ignore[arg-type]
            self.assertTrue(
                CLIBundleDependenciesValidator.is_valid({
                    'service': cli_bundle.service,
                    'parser': cli_bundle.parser,
                    'commands': cli_bundle.commands
                })
            )
            self.assertFalse(CLIBundleDependenciesValidator.is_valid(None))  # type: ignore[arg-type]
            self.assertIsInstance(cli_bundle.to_dict(), dict)

            cli = root_bundle.cli
            self.assertIsInstance(str(cli), str)

            # Test CLI.run executing a known command
            with patch.object(
                root_bundle.base.option_manager.strategy,
                'parse_command',
                return_value=('studio', {'verbose': 'disable'})
            ), patch(
                'mecharmory.infrastructure.command.studio_command_executor.StudioCommandExecutor.execute',
                return_value={'returncode': 0, 'stdout': 'ok', 'stderr': ''}
            ):
                res = cli.run()
                self.assertEqual(res.get('returncode'), 0)

            # Test CLI.run with unknown command
            with patch.object(
                root_bundle.base.option_manager.strategy,
                'parse_command',
                return_value=('unknown', {})
            ):
                res_unknown = cli.run()
                self.assertEqual(res_unknown.get('returncode'), 1)

            # Test CLI.run catching ATSRuntimeError
            with patch.object(
                root_bundle.base.option_manager.strategy,
                'parse_command',
                side_effect=ATSRuntimeError('parse fail')
            ):
                res_err = cli.run()
                self.assertEqual(res_err.get('returncode'), 1)
        finally:
            root_bundle.gui.stop()


if __name__ == '__main__':
    main()

# -*- coding: UTF-8 -*-

'''
Module
    mecharmory_bundle_test.py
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
    Unit tests for Mecharmory bundle setup components and factory.
'''

from __future__ import annotations

from unittest import TestCase, main
from unittest.mock import patch

from ats_utilities.context.factory import ContextBundleFactory
from ats_utilities.exceptions.ats_type_error import ATSTypeError
from ats_utilities.exceptions.ats_value_error import ATSValueError

from mecharmory.setup.keys import MecharmoryBundleKeys
from mecharmory.setup.registry import MecharmoryBundleRegistry
from mecharmory.setup.factory import MecharmoryBundleFactory
from mecharmory.setup.bundle import MecharmoryBundle
from mecharmory.setup.options import MecharmoryBundleOptions
from mecharmory.setup.opt_validator import MecharmoryBundleOptionsValidator
from mecharmory.setup.dep_validator import MecharmoryBundleDependenciesValidator
from mecharmory.setup.validator import MecharmoryBundleValidator
from mecharmory.setup.config_resolver import MecharmoryConfigResolver
from mecharmory.setup.model_resolver import MecharmoryModelResolver

__author__ = 'Vladimir Roncevic'
__copyright__ = '(C) 2027, https://github.com/vroncevic/mecharmory'
__credits__ = ['Vladimir Roncevic', 'Python Software Foundation']
__license__ = 'https://github.com/vroncevic/mecharmory/blob/dev/LICENSE'
__version__ = '1.0.1'
__maintainer__ = 'Vladimir Roncevic'
__email__ = 'elektron.ronca@gmail.com'
__status__ = 'Updated'


class TestMecharmoryBundle(TestCase):
    '''
        Test cases for Mecharmory bundle setup and factory.

        It defines:

            :methods:
                | test_keys_mapping - Tests dependency and option key mappings.
                | test_versions - Tests registry and factory version retrieval.
                | test_factory_bundle_creation - Tests complete system bundle assembly.
    '''

    def test_keys_mapping(self) -> None:
        '''Tests dependency and option key mappings.'''
        dep_map = MecharmoryBundleKeys.get_dependency_to_type()
        self.assertIn(MecharmoryBundleKeys.DEPENDENCY_BASE, dep_map)
        self.assertIn(MecharmoryBundleKeys.DEPENDENCY_SERVICE, dep_map)
        self.assertIn(MecharmoryBundleKeys.DEPENDENCY_GUI, dep_map)
        self.assertIn(MecharmoryBundleKeys.DEPENDENCY_CLI, dep_map)

        opt_map = MecharmoryBundleKeys.get_option_to_type()
        self.assertIn(MecharmoryBundleKeys.OPTION_CONFIG_FILE, opt_map)
        self.assertIn(MecharmoryBundleKeys.OPTION_LEN1, opt_map)

    def test_versions(self) -> None:
        '''Tests registry and factory version retrieval.'''
        self.assertEqual(MecharmoryBundleRegistry.get_version(), '1.0.1')
        self.assertEqual(MecharmoryBundleFactory.get_version(), '1.0.1')

    def test_factory_bundle_creation(self) -> None:
        '''Tests complete system bundle assembly.'''
        bundle: MecharmoryBundle = MecharmoryBundleFactory.create_bundle()
        try:
            self.assertIsNotNone(bundle.base)
            self.assertIsNotNone(bundle.service)
            self.assertIsNotNone(bundle.gui)
            self.assertIsNotNone(bundle.cli)
            self.assertTrue(bundle.service.is_initialized())
            self.assertTrue(bundle.gui.is_initialized())
            self.assertTrue(bundle.cli.is_initialized())

            bundle_dict = bundle.to_dict()
            self.assertIsInstance(bundle_dict, dict)
            self.assertIn('service', bundle_dict)
            self.assertTrue(MecharmoryBundleValidator.is_valid(bundle))
            self.assertTrue(
                MecharmoryBundleDependenciesValidator.is_valid({
                    'base': bundle.base,
                    'service': bundle.service,
                    'gui': bundle.gui,
                    'cli': bundle.cli
                })
            )
        finally:
            bundle.gui.stop()

    def test_factory_with_options(self) -> None:
        '''
            Tests factory bundle creation when options are supplied.

            :exceptions: None.
        '''
        opts: MecharmoryBundleOptions = {'len1': 120.0}
        bundle: MecharmoryBundle = MecharmoryBundleFactory.create_bundle(options=opts)
        try:
            self.assertIsNotNone(bundle.base)
        finally:
            bundle.gui.stop()

    def test_validators_is_valid(self) -> None:
        '''
            Tests options, dependencies, and bundle validators for valid and invalid inputs.

            :exceptions: None.
        '''
        self.assertTrue(MecharmoryBundleOptionsValidator.is_valid({'len1': 100.0}))
        self.assertFalse(MecharmoryBundleOptionsValidator.is_valid(None))  # type: ignore[arg-type]
        self.assertFalse(MecharmoryBundleOptionsValidator.is_valid({'len1': 'bad'}))  # type: ignore[typeddict-item]
        with self.assertRaises(ATSValueError):
            MecharmoryBundleOptionsValidator.validate(None)  # type: ignore[arg-type]
        with self.assertRaises(ATSTypeError):
            MecharmoryBundleOptionsValidator.validate({'len1': 'bad'})  # type: ignore[typeddict-item]

        self.assertFalse(MecharmoryBundleDependenciesValidator.is_valid(None))  # type: ignore[arg-type]
        self.assertFalse(MecharmoryBundleValidator.is_valid(None))  # type: ignore[arg-type]

    def test_config_and_model_resolvers_fallbacks(self) -> None:
        '''
            Tests config resolver exception/missing fallback and empty model resolver.

            :exceptions: None.
        '''
        context_bundle = ContextBundleFactory.create_bundle()
        missing = MecharmoryConfigResolver.resolve_config_data(
            context_bundle=context_bundle,
            options={'config_file': '/nonexistent/config.json'}
        )
        self.assertEqual(missing, {})

        with patch('mecharmory.setup.config_resolver.Loader', side_effect=RuntimeError('load fail')):
            errored = MecharmoryConfigResolver.resolve_config_data(context_bundle=context_bundle)
            self.assertEqual(errored, {})

        model = MecharmoryModelResolver.resolve_model({})
        self.assertIsNotNone(model)


if __name__ == '__main__':
    main()

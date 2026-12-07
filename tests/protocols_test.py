# -*- coding: UTF-8 -*-

'''
Module
    protocols_test.py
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
    Unit tests verifying runtime-checkable structural Protocol contracts.
'''

from __future__ import annotations

from unittest import TestCase, main

from mecharmory.core.service.dsl.compiler.imecha_compiler import IMechaCompiler
from mecharmory.core.service.dsl.compiler.mecha_compiler import MechaCompiler
from mecharmory.core.service.dsl.lexer.imecha_lexer import IMechaLexer
from mecharmory.core.service.dsl.lexer.mecha_lexer import MechaLexer
from mecharmory.core.service.dsl.linter.imecha_linter import IMechaLinter
from mecharmory.core.service.dsl.linter.mecha_linter import MechaLinter
from mecharmory.core.service.dsl.parser.imecha_parser import IMechaParser
from mecharmory.core.service.dsl.parser.mecha_parser import MechaParser
from mecharmory.core.service.firmware.ivirtual_arm_firmware import IVirtualArmFirmware
from mecharmory.core.service.firmware.virtual_arm_firmware import VirtualArmFirmware
from mecharmory.infrastructure.communication.itransport import ITransport
from mecharmory.infrastructure.communication.serial_transport import SerialTransport
from mecharmory.infrastructure.communication.virtual_serial_transport import VirtualSerialTransport
from mecharmory.infrastructure.gui.dsl.imecha_editor_tab import IMechaEditorTab

__author__ = 'Vladimir Roncevic'
__copyright__ = '(C) 2027, https://github.com/vroncevic/mecharmory'
__credits__ = ['Vladimir Roncevic', 'Python Software Foundation']
__license__ = 'https://github.com/vroncevic/mecharmory/blob/dev/LICENSE'
__version__ = '1.0.1'
__maintainer__ = 'Vladimir Roncevic'
__email__ = 'elektron.ronca@gmail.com'
__status__ = 'Updated'


class TestProtocols(TestCase):
    '''
        Test cases for runtime-checkable structural Protocol interfaces.

        It defines:

            :methods:
                | test_dsl_protocols - Verifies DSL concrete classes satisfy protocols.
                | test_firmware_and_transport_protocols - Verifies firmware and transport protocols.
                | test_editor_tab_protocol - Verifies IMechaEditorTab protocol is runtime-checkable.
    '''

    def test_dsl_protocols(self) -> None:
        '''
            Verifies DSL concrete implementations satisfy structural protocols.

            :exceptions: None.
        '''
        self.assertIsInstance(MechaLexer(), IMechaLexer)
        self.assertIsInstance(MechaParser(), IMechaParser)
        self.assertIsInstance(MechaLinter(), IMechaLinter)
        self.assertIsInstance(MechaCompiler(), IMechaCompiler)

    def test_firmware_and_transport_protocols(self) -> None:
        '''
            Verifies firmware and transport concrete implementations satisfy protocols.

            :exceptions: None.
        '''
        self.assertIsInstance(VirtualArmFirmware(), IVirtualArmFirmware)
        self.assertIsInstance(SerialTransport(), ITransport)
        self.assertIsInstance(VirtualSerialTransport(), ITransport)

    def test_editor_tab_protocol(self) -> None:
        '''
            Verifies IMechaEditorTab protocol is runtime-checkable.

            :exceptions: None.
        '''
        self.assertFalse(isinstance(object(), IMechaEditorTab))


if __name__ == '__main__':
    main()

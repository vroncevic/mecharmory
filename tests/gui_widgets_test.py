# -*- coding: UTF-8 -*-

'''
Module
    gui_widgets_test.py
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
    Unit tests for GUI console, joint, serial bar, and arm joint list widgets.
'''

from __future__ import annotations

from tkinter import Tk
from unittest import TestCase, main
from unittest.mock import MagicMock

from mecharmory.core.model.arm.arm_model import ArmModel
from mecharmory.core.model.communication.serial_message import SerialMessage
from mecharmory.core.model.kinematics.joint_id import JointId
from mecharmory.infrastructure.gui.arm.arm_joint_list import ArmJointList
from mecharmory.infrastructure.gui.console.console_panel import ConsolePanel
from mecharmory.infrastructure.gui.serial.serial_bar import SerialBar

__author__ = 'Vladimir Roncevic'
__copyright__ = '(C) 2027, https://github.com/vroncevic/mecharmory'
__credits__ = ['Vladimir Roncevic', 'Python Software Foundation']
__license__ = 'https://github.com/vroncevic/mecharmory/blob/dev/LICENSE'
__version__ = '1.0.1'
__maintainer__ = 'Vladimir Roncevic'
__email__ = 'elektron.ronca@gmail.com'
__status__ = 'Updated'


class TestGuiWidgets(TestCase):
    '''
        Test cases for console, joint control, and serial bar GUI widgets.

        It defines:

            :methods:
                | setUp - Prepares withdrawn Tkinter root window.
                | tearDown - Destroys Tkinter root window.
                | test_console_panel_and_subwidgets - Tests ConsolePanel, viewer, and entry.
                | test_joint_list_and_control_widgets - Tests ArmJointList and JointControlWidget.
                | test_serial_bar_and_subwidgets - Tests SerialBar, selector, and status badge.
    '''

    _root: Tk

    def setUp(self) -> None:
        '''
            Prepares withdrawn Tkinter root window.

            :exceptions: None.
        '''
        self._root = Tk()
        self._root.withdraw()

    def tearDown(self) -> None:
        '''
            Destroys Tkinter root window.

            :exceptions: None.
        '''
        self._root.destroy()

    def test_console_panel_and_subwidgets(self) -> None:
        '''
            Tests ConsolePanel, ConsoleLogViewer, and ConsoleCommandEntry interactions.

            :exceptions: None.
        '''
        sent: list[str] = []
        panel = ConsolePanel(self._root, on_send=sent.append)
        try:
            panel.append_message(SerialMessage('TX', 'PING', '12:00:00'))
            panel.append_message(SerialMessage('RX', 'PONG', '12:00:01'))
            panel.append_message(SerialMessage('RX', 'ERR: bad', '12:00:02'))

            # Copy without selection (falls back to entire log)
            self.assertEqual(panel.copy_to_clipboard(), 'break')
            # Select all then copy with selection
            self.assertEqual(panel.select_all(), 'break')
            self.assertEqual(panel.copy_to_clipboard(), 'break')

            # Command entry send and clear
            panel._cmd_entry._entry_var.set('  STATUS  ')
            self.assertEqual(panel._cmd_entry.get_command(), 'STATUS')
            panel._cmd_entry._handle_send()
            self.assertEqual(sent, ['STATUS'])
            self.assertEqual(panel._cmd_entry.get_command(), '')

            panel.clear_log()
        finally:
            panel.destroy()

    def test_joint_list_and_control_widgets(self) -> None:
        '''
            Tests ArmJointList, JointControlWidget, and JointEntryControl interactions.

            :exceptions: None.
        '''
        model = ArmModel()
        changes: list[tuple[JointId, float]] = []
        joint_list = ArmJointList(
            self._root,
            model=model,
            on_joint_command=lambda jid, val: changes.append((jid, val))
        )
        try:
            widget = joint_list.get_widget(JointId.LIFT_1)
            self.assertIsNotNone(widget)
            if widget is not None:
                # Sync update when target angle differs from slider
                model.get_state(JointId.LIFT_1).target_angle = 120.0
                widget.update_display()

                # Slider movement (valid and invalid)
                widget._on_slider_moved('110.5')
                widget._on_slider_moved('not_a_float')

                # Step angle clamping low and high
                widget._step_angle(-500.0)
                widget._step_angle(500.0)

                # Direct entry apply clamping low, high, valid, and invalid
                widget._on_entry_apply(-10.0)
                widget._on_entry_apply(500.0)
                widget._on_entry_apply(95.0)

                # Entry control get_value and _apply (valid & ValueError)
                widget._entry_ctrl.set_value(88.0)
                self.assertEqual(widget._entry_ctrl.get_value(), '88.0')
                widget._entry_ctrl._apply()
                widget._entry_ctrl._entry_var.set('bad')
                widget._entry_ctrl._apply()

            self.assertTrue(len(changes) > 0)
        finally:
            joint_list.destroy()

    def test_serial_bar_and_subwidgets(self) -> None:
        '''
            Tests SerialBar, SerialPortSelector, and SerialStatusBadge interactions.

            :exceptions: None.
        '''
        prefs = MagicMock()
        prefs.load_preference.return_value = ('/dev/ttyACM0', 115200)
        scanner = MagicMock()
        scanner.get_available_ports.return_value = []

        toggles: list[tuple[str, int]] = []
        virtuals: list[bool] = []
        pings: list[bool] = []

        bar = SerialBar(
            self._root,
            on_connect_toggle=lambda p, b: toggles.append((p, b)),
            on_virtual_toggle=virtuals.append,
            on_ping=lambda: pings.append(True),
            preferences=prefs,
            scanner=scanner
        )
        try:
            bar.refresh_ports()
            bar.set_connected_state(True, 'Connected')
            bar.set_connected_state(False, 'Disconnected')

            bar._handle_connect_click()
            bar._virtual_var.set(True)
            bar._handle_virtual_toggle()
            bar._handle_ping_click()

            self.assertEqual(len(toggles), 1)
            self.assertEqual(virtuals, [True])
            self.assertEqual(pings, [True])

            # Invalid baudrate fallback in selector
            bar._selector._baud_combo.set('not_an_int')
            self.assertEqual(bar._selector.get_selected_baudrate(), 115200)
        finally:
            bar.destroy()


if __name__ == '__main__':
    main()

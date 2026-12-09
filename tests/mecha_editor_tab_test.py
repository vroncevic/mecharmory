# -*- coding: UTF-8 -*-

'''
Module
    mecha_editor_tab_test.py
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
    Unit tests for MechaEditorTab GUI component.
'''

from __future__ import annotations

from os import remove
from os.path import exists
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import sleep
from unittest import TestCase, main
from unittest.mock import MagicMock, patch
from tkinter import Tk

from mecharmory.core.model.arm.arm_model import ArmModel
from mecharmory.infrastructure.gui.dsl.mecha_document_manager import MechaDocumentManager
from mecharmory.infrastructure.gui.dsl.mecha_editor_tab import MechaEditorTab
from mecharmory.infrastructure.gui.dsl.mecha_stream_runner import MechaStreamRunner

__author__ = 'Vladimir Roncevic'
__copyright__ = '(C) 2027, https://github.com/vroncevic/mecharmory'
__credits__ = ['Vladimir Roncevic', 'Python Software Foundation']
__license__ = 'https://github.com/vroncevic/mecharmory/blob/dev/LICENSE'
__version__ = '1.0.1'
__maintainer__ = 'Vladimir Roncevic'
__email__ = 'elektron.ronca@gmail.com'
__status__ = 'Updated'


class TestMechaEditorTab(TestCase):
    '''
        Test cases for MechaEditorTab GUI subcomponents.

        It defines:

            :methods:
                | setUp - Prepares Tkinter root and tab instance.
                | tearDown - Cleans up Tkinter resources.
                | test_initial_state - Tests default demo script loaded.
                | test_load_and_get_script - Tests setting and reading editor text.
                | test_validate_and_compile - Tests GUI validation and compilation triggers.
    '''

    _root: Tk
    _tab: MechaEditorTab
    _sent_commands: list[str]

    def setUp(self) -> None:
        '''Prepares Tkinter root and tab instance.'''
        self._root = Tk()
        self._root.withdraw()
        self._sent_commands = []
        model = ArmModel()
        self._tab = MechaEditorTab(
            self._root,
            on_send_command=self._sent_commands.append,
            model=model
        )

    def tearDown(self) -> None:
        '''Cleans up Tkinter resources.'''
        self._tab.destroy()
        self._root.destroy()

    def test_initial_state(self) -> None:
        '''Tests default demo script loaded.'''
        text = self._tab.get_script()
        self.assertIn('Mecharmo 6-DOF', text)

    def test_load_and_get_script(self) -> None:
        '''Tests setting and reading editor text.'''
        test_script = 'HOME\nWAIT_MS 100\n'
        self._tab.load_script(test_script)
        self.assertEqual(self._tab.get_script(), test_script.strip())

    def test_validate_and_compile(self) -> None:
        '''Tests GUI validation and compilation triggers.'''
        self._tab.load_script('HOME\nMOVE_J BASE 90.0\n')
        self.assertTrue(self._tab.validate_code())
        cmds = self._tab.compile_code()
        self.assertEqual(cmds, ('HOME', 'SET 0 90.00'))

        # Trigger diagnostics display in console
        self._tab.load_script('MOVE_J LIFT_1 5.0\n')
        self.assertFalse(self._tab.validate_code())

    def test_editor_actions_and_run_stop(self) -> None:
        '''
            Tests editor run/stop, new/open/save/example actions, and code editor helpers.

            :exceptions: None.
        '''
        # Empty script run
        self._tab.load_script('')
        self._tab.run_script()

        # Run without serial callback
        tab_no_cb = MechaEditorTab(self._root, on_send_command=None, model=ArmModel())
        try:
            tab_no_cb.load_script('HOME\n')
            tab_no_cb.run_script()
        finally:
            tab_no_cb.destroy()

        # Run with serial callback and stop (invoke on_finish synchronously on main thread)
        self._tab.load_script('HOME\nWAIT_MS 10\nPING\n')
        with patch.object(
            self._tab._stream_runner,
            'start',
            side_effect=lambda commands, send_fn, on_finish=None: (
                [send_fn(c) for c in commands],
                on_finish() if on_finish else None
            )
        ):
            self._tab.run_script()
        self._tab.stop_script()
        self.assertIn('STOP', self._sent_commands)

        # Toolbar state, editor helpers, new/open/save/example
        self._tab._editor._on_key_release(MagicMock())
        self._tab._editor.highlight()
        self._tab._on_new()
        self.assertEqual(self._tab.get_script(), '')

        with patch.object(self._tab._doc_manager, 'open_file', return_value=('HOME\n', Path('demo.mecha'))):
            self._tab._on_open()
            self.assertEqual(self._tab.get_script(), 'HOME')

        with patch.object(self._tab._doc_manager, 'save_file', return_value=Path('demo.mecha')):
            self._tab._on_save()

        self._tab._on_example_selected('Pick & Place Routine')
        self.assertTrue(len(self._tab.get_script()) > 0)

    def test_document_manager_all_paths(self) -> None:
        '''
            Tests MechaDocumentManager open, save, save_as, cancel, and OSError paths.

            :exceptions: None.
        '''
        mgr = MechaDocumentManager()
        self.assertIsNone(mgr.get_current_path())

        with patch('mecharmory.infrastructure.gui.dsl.mecha_document_manager.askopenfilename', return_value=''):
            self.assertIsNone(mgr.open_file())

        with patch('mecharmory.infrastructure.gui.dsl.mecha_document_manager.askopenfilename', return_value='/nonexistent/x.mecha'):
            self.assertIsNone(mgr.open_file())

        with patch('mecharmory.infrastructure.gui.dsl.mecha_document_manager.asksaveasfilename', return_value=''):
            self.assertIsNone(mgr.save_file_as('HOME\n'))

        with NamedTemporaryFile(delete=False, suffix='.mecha') as tmp:
            tmp_path = tmp.name

        try:
            with patch('mecharmory.infrastructure.gui.dsl.mecha_document_manager.asksaveasfilename', return_value=tmp_path):
                saved = mgr.save_file('HOME\n')
                self.assertEqual(saved, Path(tmp_path))
                self.assertEqual(mgr.get_current_path(), Path(tmp_path))

            # Save directly to existing current_path
            self.assertEqual(mgr.save_file('PING\n'), Path(tmp_path))

            # Open existing file
            with patch('mecharmory.infrastructure.gui.dsl.mecha_document_manager.askopenfilename', return_value=tmp_path):
                opened = mgr.open_file()
                self.assertIsNotNone(opened)
                if opened is not None:
                    self.assertEqual(opened[0], 'PING\n')

            # OSError during save_file and save_file_as
            with patch.object(Path, 'write_text', side_effect=OSError('disk full')):
                self.assertIsNone(mgr.save_file('FAIL'))
                with patch('mecharmory.infrastructure.gui.dsl.mecha_document_manager.asksaveasfilename', return_value=tmp_path):
                    self.assertIsNone(mgr.save_file_as('FAIL'))
        finally:
            if exists(tmp_path):
                remove(tmp_path)

    def test_stream_runner_branches(self) -> None:
        '''
            Tests MechaStreamRunner start, double-start guard, WAIT, stop, and completion.

            :exceptions: None.
        '''
        runner = MechaStreamRunner()
        sent: list[str] = []
        finished: list[bool] = []

        runner.start(('WAIT 10', 'HOME', 'PING'), sent.append, lambda: finished.append(True))
        self.assertTrue(runner.is_running() or bool(finished))
        # Double start while running is a no-op
        runner.start(('STOP',), sent.append)
        sleep(0.15)
        self.assertIn('HOME', sent)
        self.assertTrue(finished)

        # Mid-run stop branch
        runner.start(('WAIT 20', 'HOME', 'PING'), lambda _cmd: runner.stop())
        sleep(0.08)
        runner.stop()
        self.assertFalse(runner.is_running())


if __name__ == '__main__':
    main()

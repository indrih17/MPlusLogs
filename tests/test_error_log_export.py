"""Explicit in-game export command reads only diagnostics, without WCL access."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock,patch
import test_batch
import test_ready_notifications as ready
import clipboard_protocol as protocol
import request_diagnostics as diagnostics

gui=ready.gui


class ErrorLogExportTests(unittest.TestCase):
    def test_retired_results_command_prints_guidance_instead_of_searching_character(self):
        case=test_batch.BatchTests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        profile=Mock()
        messages=[]
        case.mpl.ShowProfile=profile
        case.lua.globals().print=messages.append
        case.lua.globals().SlashCmdList.MPLUSLOGS('results')
        profile.assert_not_called()
        self.assertEqual(len(messages),1)
        self.assertIn('/mpl results',messages[0])
        self.assertIn('/mpl errors',messages[0])

    def test_game_command_selects_export_request_without_replacing_pending_profile(self):
        case=test_batch.BatchTests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        case.mpl.ShowDownload('Alice','Гордунни',None)
        request=case.mpl.downloadWindow.request
        case.lua.globals().SlashCmdList.MPLUSLOGS('errors')
        frame=case.mpl.errorLogWindow
        self.assertTrue(frame.shown)
        self.assertEqual(frame.edit.text,'MPLUI1 EXPORT_ERRORS')
        self.assertTrue(frame.edit.focused)
        self.assertTrue(frame.edit.highlighted)
        self.assertEqual(case.mpl.downloadWindow.request,request)
        self.assertIsNotNone(case.mpl.pendingReply)

    def test_only_explicit_exact_command_is_accepted(self):
        for text in ('MPLUI1 EXPORT_ERRORS','MPLUI1 EXPORT_ERRORS\n','MPLUI1 EXPORT_ERRORS\r\n'):
            self.assertTrue(protocol.is_error_export_command(text))
            self.assertEqual(protocol.describe_clipboard(text)['kind'],'export_errors')
        for text in ('MPLUI1 EXPORT_ERRORS C:/settings.json',' MPLUI1 EXPORT_ERRORS','private MPLUI1 EXPORT_ERRORS'):
            self.assertFalse(protocol.is_error_export_command(text))

    def test_export_combines_rotations_in_order_and_limits_to_recent_complete_entries(self):
        with tempfile.TemporaryDirectory(prefix='.test-export-',dir=test_batch.ROOT) as directory:
            path=Path(directory)/'wcl-errors.jsonl'
            def line(index):return json.dumps(dict(format=1,id=index,errors=[dict(category='graphql')]))+'\n'
            path.with_name(path.name+'.1').write_text(''.join(line(i) for i in range(12)),encoding='utf-8')
            path.write_text(''.join(line(i) for i in range(12,25))+'incomplete',encoding='utf-8')
            exported=diagnostics.export_recent(path)
            records=[json.loads(x) for x in exported.splitlines()[1:]]
            self.assertEqual([row['id'] for row in records],list(range(5,25)))
            small=diagnostics.export_recent(path,max_bytes=250)
            self.assertLessEqual(len(small.encode('utf-8')),250)
            for row in small.splitlines()[1:]:json.loads(row)
            self.assertIsNone(diagnostics.export_recent(path.parent/'missing.jsonl'))


class ExportWorkerTests(unittest.TestCase):
    setUp=ready.ReadyNotificationTests.setUp

    def watch_export(self,exported,copied=True,busy=False):
        app=self.app
        app.clipboard_events=[]
        stop=Mock()
        stop.wait.side_effect=[False,True]
        stop.is_set.return_value=False
        app.stop=stop
        clipboard=Mock()
        clipboard.sequence.return_value=1
        clipboard.read.return_value='MPLUI1 EXPORT_ERRORS'
        clipboard.reply_if_unchanged.return_value=copied
        if busy:clipboard.reply_if_unchanged.side_effect=OSError('Clipboard is busy')
        with patch.object(gui.bridge,'WindowsClipboard',return_value=clipboard), \
             patch.object(gui.realm_resolver,'load_mappings',return_value={}), \
             patch.object(gui.cache_maintenance,'maintain'), \
             patch.object(gui.request_diagnostics,'export_recent',return_value=exported) as export, \
             patch.object(protocol,'reply') as profile_reply, \
             patch.object(gui.build_database,'atomic_write') as write:
            app.watch(stop,None,False,0)
        profile_reply.assert_not_called()
        write.assert_not_called()
        export.assert_called_once_with(gui.DATA_ROOT/'logs'/'wcl-errors.jsonl')
        app.poll()
        return clipboard

    def test_signed_out_worker_exports_and_notifies_without_wcl_or_profile_import(self):
        content='# MPlusLogs WCL request diagnostics\n{}\n'
        clipboard=self.watch_export(content)
        clipboard.reply_if_unchanged.assert_called_once_with('MPLUI1 EXPORT_ERRORS',content)
        self.assertEqual(self.app.result,content)
        self.assertEqual(self.app.result_kind,'diagnostics')
        self.app.popup.show_reply.assert_called_once()

    def test_changed_clipboard_retains_export_for_manual_copy(self):
        content='diagnostic export'
        self.watch_export(content,copied=False)
        self.assertEqual(self.app.result,content)
        self.app.status.set.assert_called_with('Error log ready. Use Copy last reply in Companion.')
        with patch.object(gui.bridge,'WindowsClipboard') as clipboard:
            self.app.copy()
        clipboard.return_value.write_private.assert_called_once_with(content)
        self.app.status.set.assert_called_with('The latest error log entries are on the clipboard. Paste them into your message.')

    def test_empty_journal_leaves_clipboard_and_last_reply_unchanged(self):
        self.app.result='previous profile'
        clipboard=self.watch_export(None)
        clipboard.reply_if_unchanged.assert_not_called()
        self.assertEqual(self.app.result,'previous profile')
        self.app.status.set.assert_called_with('No request errors have been recorded yet.')

    def test_busy_clipboard_keeps_export_available_for_manual_copy(self):
        self.watch_export('diagnostic export',busy=True)
        self.assertEqual(self.app.result,'diagnostic export')
        self.assertEqual(self.app.result_kind,'diagnostics')
        self.app.status.set.assert_called_with('Error log ready. Use Copy last reply in Companion.')


if __name__=='__main__':unittest.main()

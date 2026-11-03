"""Production download windows collect native paste events without growing text."""
import unittest
import test_batch
import clipboard_protocol
import realm_resolver


class PasteCaptureTests(unittest.TestCase):
    def setUp(self):
        self.case=test_batch.BatchTests()
        self.case.setUp()
        self.addCleanup(self.case.doCleanups)
        self.lua,self.mpl=self.case.lua,self.case.mpl
        self.lua.execute('IsControlKeyDown=function() return true end')

    def paste(self,reply):
        f=self.mpl.downloadWindow
        f.edit.scripts.OnKeyDown(f.edit,'V')
        self.assertTrue(f.capturePaste)
        f.edit.SetText(f.edit,reply[:1])
        f.edit.scripts.OnTextChanged(f.edit,True)
        self.lua.eval('function(edit,body) for i=1,#body do edit.scripts.OnChar(edit,body:sub(i,i)) end end')(f.edit,reply)
        self.case.flush();self.case.flush()

    def test_regular_batch_preserves_copy_and_imports_captured_reply(self):
        self.mpl.ShowBatchDownload()
        f=self.mpl.downloadWindow
        request=f.request
        f.edit.scripts.OnKeyDown(f.edit,'C')
        self.assertEqual(f.edit.GetText(f.edit),request)
        reply=clipboard_protocol.reply(request,realm_resolver.load_mappings(),self.case.cache,self.case.fetch)
        self.paste(reply)
        self.assertIsNone(self.mpl.pendingReply)
        self.assertEqual(self.mpl.lastBatchResult.count,1)
        self.assertFalse(f.shown)

    def test_ready_signal_guidance_is_visible_before_and_after_copy(self):
        self.mpl.ShowDownload('Alice','Гордунни',None)
        f=self.mpl.downloadWindow
        for copied in (False, True):
            if copied:
                f.edit.scripts.OnKeyDown(f.edit,'C')
            self.assertIn('Ctrl+V', f.status.text)
            self.assertIn('звукового сигнала', f.status.text)
            self.assertIn('всплывающего уведомления', f.status.text)

    def test_copy_after_failure_resets_error_and_highlights_sending_step(self):
        from urllib.parse import quote
        self.mpl.ShowDownload('Alice','Гордунни',None)
        f=self.mpl.downloadWindow
        request=f.request
        f.edit.scripts.OnKeyDown(f.edit,'C')
        reply='MPLE1\n'+request.splitlines()[1]+'\n'+quote('WCL could not load this character; retry later',safe='')
        self.paste(reply)
        self.assertTrue(f.statusIsError)
        self.assertTrue(f.errorIcon.shown)
        self.assertIn('|cffffd1002.',f.steps.text)
        f.edit.scripts.OnKeyDown(f.edit,'C')
        self.case.flush()
        self.assertFalse(f.statusIsError)
        self.assertFalse(f.errorIcon.shown)
        self.assertIn('|cffffd1001.',f.steps.text)
        self.assertEqual(f.request,request)
        self.assertEqual(f.edit.GetText(f.edit),request)
        self.assertEqual(f.phase,'waiting')
        response=clipboard_protocol.reply(request,realm_resolver.load_mappings(),self.case.cache,self.case.fetch)
        self.paste(response)
        self.assertIsNone(self.mpl.pendingReply)
        self.assertFalse(f.shown)

    def test_regular_single_player_recovers_after_invalid_paste(self):
        self.mpl.ShowDownload('Alice','Гордунни',None)
        f=self.mpl.downloadWindow
        request=f.request
        # A pasted reply must not depend on observing the earlier Ctrl+C key.
        self.paste('unrelated text')
        self.assertIsNotNone(self.mpl.pendingReply)
        self.assertEqual(f.edit.GetText(f.edit),request)
        reply=clipboard_protocol.reply(request,realm_resolver.load_mappings(),self.case.cache,self.case.fetch)
        self.paste(reply)
        self.assertIsNone(self.mpl.pendingReply)
        self.assertIsNotNone(self.mpl.GetProfile('Alice','Гордунни'))

    def test_closing_window_cancels_deferred_capture(self):
        self.mpl.ShowDownload('Alice','Гордунни',None)
        f=self.mpl.downloadWindow
        f.edit.scripts.OnKeyDown(f.edit,'V')
        f.edit.scripts.OnChar(f.edit,'M')
        f.Hide(f);f.scripts.OnHide(f)
        self.case.flush();self.case.flush()
        self.assertIsNone(self.mpl.lastBatchResult)
        self.assertFalse(f.charBuffer)


if __name__=='__main__':unittest.main()

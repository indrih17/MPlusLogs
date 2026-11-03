"""Personal setup, transactional migration and quota provenance; no live login."""
import importlib.machinery
import gc
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
import tkinter as tk
from tkinter import ttk
import unittest
from unittest.mock import Mock, patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import personal_api
import local_settings
import clipboard_companion as bridge
import realm_resolver
from api_budget import Budget, BudgetError


class PersonalBudgetTests(unittest.TestCase):
    def test_shared_cooldown_does_not_block_personal_client_and_survives_restart(self):
        with tempfile.TemporaryDirectory(dir=ROOT,prefix='.test-work-') as temp:
            root=Path(temp)
            shared_path=personal_api.budget_path(root,'shared','bundled')
            shared=Budget(shared_path,clock=lambda:10000)
            shared.observe({'limitPerHour':700,'pointsSpentThisHour':650,'pointsResetIn':500})
            shared.close()
            shared=Budget(shared_path,clock=lambda:10000)
            own=Budget(personal_api.budget_path(root,'personal','own-client'),clock=lambda:10000)
            try:
                with self.assertRaises(BudgetError): shared.reserve('character')
                self.assertEqual(own.reserve('character'),0)
                self.assertNotEqual(personal_api.budget_path(root,'personal','another-client'),personal_api.budget_path(root,'personal','own-client'))
            finally:
                shared.close(); own.close()

    def test_quota_observation_preserves_actual_reset_and_rejects_invalid_values(self):
        self.assertEqual(personal_api.quota_record({'limitPerHour':700,'pointsSpentThisHour':5,'pointsResetIn':321},10000),
                         {'remaining':695,'limit':700,'reset_at':10321})
        for value in (None, {}, {'limitPerHour':float('nan'),'pointsSpentThisHour':0,'pointsResetIn':60}):
            self.assertIsNone(personal_api.quota_record(value,10000))

    def test_candidate_must_be_own_id_not_example_shared_id_or_url(self):
        self.assertEqual(personal_api.validate_client_id(' own-client-123 ', 'shared'), 'own-client-123')
        for value in ('', personal_api.EXAMPLE_ID, 'shared', 'https://wcl.example/client', 'a b'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                personal_api.validate_client_id(value, 'shared')

    def test_reply_carries_the_selected_clients_actual_reset(self):
        with tempfile.TemporaryDirectory(dir=ROOT,prefix='.test-work-') as temp:
            for mode, reset in [('shared',610),('personal',123)]:
                client=bridge.Client(token_provider=lambda:'unused')
                client.api_mode=mode
                client.budget.clock=lambda:10000
                client.budget.observe({'limitPerHour':700,'pointsSpentThisHour':650,'pointsResetIn':reset})
                try:
                    request='MPLQ2\nQ\teu\tГордунни\tКиндрих\tdps\tGuardian\n'
                    with patch.object(bridge.wcl,'fetch') as fetch:
                        reply,report=bridge.process_request(request,realm_resolver.load_mappings(),Path(temp)/mode,client)
                    fetch.assert_not_called()
                    self.assertIn('API reset at '+str(10000+reset),report['errors'][0]['error'])
                    self.assertIn(mode.title()+' API; ',report['errors'][0]['error'])
                    self.assertIn('F\t',reply)
                finally:
                    client.budget.close()


@unittest.skipUnless(sys.platform=='win32','Windows UI and DPAPI')
class PersonalSetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        loader=importlib.machinery.SourceFileLoader('personal_api_gui_test',str(ROOT/'tools/companion_gui.pyw'))
        cls.gui=importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name,loader))
        loader.exec_module(cls.gui)

    def setUp(self):
        # Registered first so patches retaining App methods are stopped first.
        self.addCleanup(self.release_tk_references)
        self.temp=tempfile.TemporaryDirectory(dir=ROOT,prefix='.test-work-')
        self.addCleanup(self.temp.cleanup)
        self.shared=json.loads((ROOT/'tools/oauth_client.json').read_text())['client_id']
        self.old={'oauth_client_id':self.shared, 'language':'enUS',
                  'oauth':{'access_token':'old-test-token','expires_at':time.time()+3600}}
        for target,name,kwargs in (
            (local_settings,'load',{'return_value':dict(self.old)}),
            (local_settings,'PATH',{'new':Path(self.temp.name)/'settings.json'}),
            (self.gui.windows,'Tray',{'return_value':None}),
            (self.gui.windows,'retail_autostart_enabled',{'return_value':False}),
            (self.gui.windows,'autostart_enabled',{'return_value':False}),
            (sys,'argv',{'new':['test']}),
        ):
            p=patch.object(target,name,**kwargs); p.start(); self.addCleanup(p.stop)
        self.root=tk.Tk(); self.root.withdraw()
        self.app=self.gui.App(self.root)
        self.app.last_heartbeat=time.time()
        p=patch.object(self.app,'start'); p.start(); self.addCleanup(p.stop)
        self.addCleanup(self.app.exit)

    def release_tk_references(self):
        self.app = self.root = None
        gc.collect()

    def test_removed_service_settings_cannot_redirect_wcl_login_or_restore_service_tokens(self):
        for old_service_session in (False,True):
            with self.subTest(old_service_session=old_service_session):
                config=dict(self.old,service_url='https://retired.example',api_mode='service' if old_service_session else 'shared')
                config['oauth']=dict(self.old['oauth'])
                if old_service_session: config['oauth']['_service_url']='https://retired.example'
                with patch.object(local_settings,'load',return_value=config), \
                     patch.dict(os.environ,{'MPLUSLOGS_SERVICE_URL':'https://retired.example'}), \
                     patch.object(sys,'argv',['test','--service-url','https://retired.example']):
                    window=tk.Toplevel(self.root)
                    app=self.gui.App(window)
                    try:
                        self.assertEqual(app.api_mode,'shared')
                        self.assertEqual(app.client_id,self.shared)
                        self.assertNotIn('service_url',app.config)
                        self.assertFalse(hasattr(app,'service_url'))
                        if old_service_session:
                            self.assertIsNone(app.session)
                            self.assertNotIn('oauth',app.config)
                        else:
                            self.assertEqual(app.session.client_id,self.shared)
                    finally:
                        app.exit()

    def test_settings_update_button_resets_current_result_and_preserves_install_action(self):
        self.app.settings()
        button=self.app.settings_update_button
        self.app.messages.put(('update_current',None))
        self.app.poll()
        self.assertEqual(button.cget('textvariable'),str(self.app.settings_update_text))
        self.assertEqual(self.app.settings_update_text.get(),'No updates found')
        self.app.close_settings()
        self.app.settings()
        self.assertEqual(self.app.settings_update_text.get(),'Check Companion updates')
        self.app.available_update={'version':'9.9.9'}
        self.app.update_installer='fixture.exe'
        self.app.set_update_check_state('ready')
        self.app.close_settings()
        self.app.settings()
        self.assertEqual(self.app.settings_update_text.get(),'Update available — install and restart')
        with patch.object(self.app,'install_update') as install:
            self.app.settings_update_button.invoke()
        install.assert_called_once()

    def test_guide_fields_remain_readable_and_canvas_matches_both_themes(self):
        self.app.show_personal_setup()
        wizard=self.app.personal_setup
        def luminance(color):
            values=[int(color[i:i+2],16)/255 for i in (1,3,5)]
            values=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in values]
            return sum(a*b for a,b in zip(values,(.2126,.7152,.0722)))
        for mode in ('dark','light'):
            self.app.theme.set(mode); self.app.refresh_theme()
            self.assertEqual(wizard.canvas.cget('background'),self.root.cget('background'))
            style=ttk.Style(self.root)
            fg=style.lookup('TEntry','foreground',('readonly',))
            bg=style.lookup('TEntry','fieldbackground',('readonly',))
            a,b=sorted((luminance(fg),luminance(bg)))
            self.assertGreaterEqual((b+.05)/(a+.05),4.5)
        self.root.deiconify()
        wizard.window.update()
        for language in ('enUS', 'ruRU'):
            with patch.object(self.app, 'save_preferences'):
                self.app.language.set(language); self.app.change_language()
            for step in range(3):
                wizard.show(step)
                wizard.window.update()
                with self.subTest(language=language, step=step):
                    self.assertGreaterEqual(wizard.canvas.winfo_height(), wizard.content.winfo_reqheight())
                    self.assertFalse(any(isinstance(child, ttk.Scrollbar) for child in wizard.canvas.master.winfo_children()))

    def test_existing_shared_login_can_open_all_steps_and_copy_exact_callback(self):
        self.assertEqual(self.app.api_title.get(),'Shared API connected')
        self.assertEqual(self.app.personal_button_text.get(),'Set up personal API')
        self.assertIn('No personal API setup is needed.',self.app.api_description.get())
        self.app.show_personal_setup()
        wizard=self.app.personal_setup
        self.assertEqual(wizard.progress.get(),'Step 1 of 3')
        wizard.advance()
        self.assertEqual(wizard.progress.get(),'Step 2 of 3')
        self.assertEqual(wizard.images['personal-api-form.png'].width(),680)
        wizard.copy(self.gui.wcl_oauth.REDIRECT_URI)
        self.assertEqual(self.root.clipboard_get(),'http://127.0.0.1:43827/callback')
        wizard.advance()
        wizard.paste()
        self.assertEqual(wizard.client_id.get(),self.gui.wcl_oauth.REDIRECT_URI)
        wizard.client_id.set(personal_api.EXAMPLE_ID)
        wizard.advance()
        self.assertFalse(wizard.pending)
        self.assertIsNone(self.app.auth_worker)
        with patch.object(self.app,'save_preferences'):
            self.app.language.set('ruRU'); self.app.change_language()
        self.assertEqual(wizard.progress.get(),'Шаг 3 из 3')

    def test_shared_sign_in_is_first_and_uses_bundled_client_without_setup(self):
        self.app.sign_out()
        self.assertEqual(self.app.api_mode,'shared')
        self.assertEqual(self.app.api_title.get(),'Connect Warcraft Logs')
        self.assertEqual(self.app.login_text.get(),'Use shared API')
        self.assertEqual(self.app.login_button.master.pack_slaves()[0],self.app.login_button)
        self.assertIsNone(self.app.personal_setup)
        tokens={'access_token':'shared-test-token','expires_at':time.time()+3600}
        with patch.object(self.gui.wcl_oauth,'login',return_value=tokens) as login, \
             patch.object(self.gui.wcl_oauth,'validate_access',return_value={
                 'limitPerHour':9000,'pointsSpentThisHour':50,'pointsResetIn':555}):
            self.app.login_button.invoke()
            self.app.auth_worker.join(3)
            self.app.poll()
        self.assertEqual(login.call_args.args[0],self.shared)
        self.assertEqual(self.app.session.client_id,self.shared)
        self.assertEqual(self.app.api_mode,'shared')
        self.assertIn('9000',self.app.api_quota.get())
        self.assertIsNone(self.app.personal_setup)

    def test_each_mode_uses_its_local_guard_and_observed_wcl_allowance(self):
        real_client=bridge.Client
        for mode,cap,local_limit in [('shared',9000,1000),('personal',3600,3600)]:
            with self.subTest(mode=mode):
                self.app.api_mode=mode
                self.app.client_id=self.shared if mode=='shared' else 'own-client-123'
                self.app.session=self.app.make_session(dict(self.old['oauth'],_account_id=17,_api_budget={
                    'remaining':cap-50,'limit':cap,'reset_at':time.time()+500}))
                created=[]
                def make_client(*args,**kwargs):
                    client=real_client(*args,**kwargs);created.append(client);return client
                stop=Mock();stop.wait.return_value=True
                try:
                    with patch.object(self.gui,'DATA_ROOT',Path(self.temp.name)), \
                         patch.object(bridge,'WindowsClipboard'), \
                         patch.object(realm_resolver,'load_mappings',return_value={}), \
                         patch.object(bridge,'Client',side_effect=make_client):
                        self.app.watch(stop,self.app.session,False,0)
                    self.assertEqual(len(created),1)
                    self.assertEqual(created[0].limit,local_limit)
                    self.assertEqual(created[0].budget.hourly,local_limit)
                    self.assertEqual(created[0].budget.snapshot()['limitPerHour'],cap)
                    self.assertEqual(created[0].budget.snapshot()['pointsSpentThisHour'],50)
                finally:
                    for client in created:client.budget.close()

    def test_successful_personal_login_persists_own_client_and_protected_tokens(self):
        tokens={'access_token':'new-test-token','expires_at':time.time()+3600}
        with patch.object(self.gui.wcl_oauth,'login',return_value=tokens) as login, \
             patch.object(self.gui.wcl_oauth,'validate_access',return_value={'limitPerHour':700,'pointsSpentThisHour':50,'pointsResetIn':555}):
            self.app.show_personal_setup(); wizard=self.app.personal_setup
            wizard.show(2); wizard.client_id.set('own-client-123'); wizard.advance()
            self.app.auth_worker.join(3)
            self.app.poll()
        self.assertEqual(login.call_args.args[0],'own-client-123')
        self.assertEqual(self.app.api_mode,'personal')
        self.assertEqual(self.app.session.client_id,'own-client-123')
        self.assertIsNone(self.app.personal_setup)
        self.assertIn('650',self.app.api_quota.get())
        disk=json.loads(local_settings.PATH.read_text())
        self.assertEqual(disk['personal_client_id'],'own-client-123')
        self.assertEqual(disk['api_mode'],'personal')
        self.assertIn('oauth_dpapi',disk)
        self.assertNotIn('new-test-token',local_settings.PATH.read_text())

    def test_failure_cancel_and_save_failure_preserve_previous_connection(self):
        old_session=self.app.session
        for failure in ('auth','save','cancel'):
            with self.subTest(failure=failure):
                self.app.show_personal_setup(); wizard=self.app.personal_setup
                wizard.show(2); wizard.client_id.set('own-client-123')
                if failure=='cancel':
                    wizard.pending=True; self.app.want_running=False
                    wizard.close()
                elif failure=='auth':
                    with patch.object(self.gui.wcl_oauth,'login',side_effect=ValueError('test denied')):
                        wizard.advance(); self.app.auth_worker.join(3); self.app.poll()
                    self.assertFalse(wizard.pending); wizard.close()
                else:
                    wizard.pending=True
                    self.app.auth_cancel=threading.Event()
                    self.app.messages.put(('configured_auth',({'access_token':'fake'},self.app.auth_cancel,'own-client-123','personal')))
                    with patch.object(local_settings,'save_config',side_effect=OSError('test save failed')):
                        self.app.poll()
                    self.assertFalse(wizard.pending); wizard.close()
                self.assertIs(self.app.session,old_session)
                self.assertEqual(self.app.client_id,self.shared)
                self.assertEqual(self.app.api_mode,'shared')
                self.assertTrue(self.app.want_running)


if __name__=='__main__': unittest.main()

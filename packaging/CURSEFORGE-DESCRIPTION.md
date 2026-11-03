# MPlusLogs

MPlusLogs displays Mythic+ Warcraft Logs for applicants, party members and players in listed groups in WoW Retail.

The addon adds a **Logs** column to your Group Finder applications. Left-click a player's number in that column to open their dungeon table: DPS/HPS, Best % and Median %, key levels and logged-run counts. You can switch between specializations and copy their Warcraft Logs link from the same window.

## Getting started

WoW addons cannot fetch data from websites directly. **MPlusLogs Companion** is a Windows app that gets the requested data from Warcraft Logs and passes it back to the addon through your clipboard.

Companion must be installed and running to load new log data.

1. Install the addon with CurseForge and [download the recommended Companion installer for Windows 10/11 x64](https://github.com/indrih17/MPlusLogs/releases/download/companion-channel/MPlusLogs-Companion-Setup.exe). Run **MPlusLogs-Companion-Setup.exe**.

    Alternatively, download the [portable version in ZIP](https://github.com/indrih17/MPlusLogs/releases/download/companion-channel/MPlusLogs-Companion-Portable.zip), extract the entire folder and run **MPlusLogs-Companion.exe**. Keep the **_internal** folder beside the EXE. Both links always provide the current release.

    Do not put Companion inside an individual addon folder such as **AddOns\\MPlusLogs**: updating that addon can remove Companion's files. The **AddOns** folder itself or a separate Companion folder is fine. The installer recommends **%LOCALAPPDATA%\\Programs\\MPlusLogs Companion** and lets you choose a folder again when reinstalling.
2. Start Companion and sign in to Warcraft Logs using the built-in shared API. Authorize access in your browser; no personal API client is required.

    The shared allowance is 9000 WCL points per hour for everyone using this client. A personal API remains optional if you prefer a separate allowance; Companion includes a setup guide.
    Companion also applies a separate local limit: 1000 requests per rolling hour for shared API, or 3600 for personal API. These counts are not WCL points.

3. In WoW, when forming a Mythic+ group, a **Load all logs** button will appear above the application list.
4. Press **Ctrl+C** in the addon window and wait for Companion's sound: it means the reply is ready. Sound is on by default; Companion can stay in the tray.
    - **Without sound:** before pressing **Ctrl+V**, check that Companion says **“The reply is on the clipboard. Return to WoW and press Ctrl+V.”**
5. Once the reply is ready, press **Ctrl+V** in the same addon window. The loaded results will appear in the **Logs** column.

If Companion says the clipboard changed, click **Copy last reply** there, then paste it into WoW with **Ctrl+V**.

You can also use `/mpl`: in a party it opens your group's logs; outside a party it opens your target's logs, or your own if no player is targeted.

## A few things to know

- When a realm is unknown, a candidate with public season logs and a matching main WCL role takes precedence over candidates without logs. If several candidates remain, the addon offers a realm choice.
- `/mpl errors` copies up to 20 recent local WCL request error records through Companion. Press Ctrl+C in its command window, wait for the notification, then paste into your message. No WCL sign-in is needed. Network failures, quota exhaustion and hidden or missing profiles are excluded from this journal.
- Both Companion versions support updates from the app: the installed version uses Setup; the portable version downloads a ZIP and replaces its files automatically, restoring the previous version if replacement or the new version's self-test fails. Keep Companion updated so it supports new addon requests.
- Both versions keep login and settings in AppData and support optional startup with Windows or WoW Retail. After manually moving the portable folder, enable startup again from its new location.
- **Update M+ logs** requests fresh Warcraft Logs data once five minutes have passed since the last successful fetch for that character and specialization. Reading cached data or loading other players does not restart this timer.
- Saved data stays between sessions. **Last loaded** is the date the data was fetched, not the date a key was completed. Stale data is shown in grey.
- Only runs available to Warcraft Logs are included. Missing logs are shown as unavailable; percentiles do not measure survival, interrupts or mechanics.
- Companion processes only MPlusLogs clipboard requests. Other clipboard text is not sent to Warcraft Logs.

Addon settings are in WoW under **Options → AddOns → MPlusLogs**. The addon follows your WoW client language. Companion's language can be changed in **Settings → Language**.

Questions or ideas? Join us on [Discord](https://discord.gg/URUukHCUW).

[Source and issue tracker](https://github.com/indrih17/MPlusLogs).

***

## MPlusLogs

MPlusLogs показывает логи Mythic+ из Warcraft Logs для заявителей, участников вашей группы и игроков из найденных групп в WoW Retail.

В списке заявок появится колонка **«Логи»**. Нажмите левой кнопкой по числу рядом с игроком в этой колонке — откроется таблица по подземельям: DPS/HPS, Best % и Median %, уровни ключей и число записанных прохождений. Там же можно переключать специализации и скопировать ссылку на Warcraft Logs.

### Как начать

Аддоны WoW не могут сами запрашивать данные с сайтов. Для этого нужен **MPlusLogs Companion** — программа для Windows. Он получает нужные логи из Warcraft Logs и передаёт их аддону через буфер обмена.

БЕЗ УСТАНОВЛЕННОГО И ЗАПУЩЕННОГО COMPANION АДДОН НЕ СМОЖЕТ ЗАГРУЗИТЬ НОВЫЕ ЛОГИ.

1. Установите аддон через CurseForge и [скачайте рекомендуемый установщик Companion для Windows 10/11 x64](https://github.com/indrih17/MPlusLogs/releases/download/companion-channel/MPlusLogs-Companion-Setup.exe). Запустите **MPlusLogs-Companion-Setup.exe**.

    Также доступна [portable версия в ZIP](https://github.com/indrih17/MPlusLogs/releases/download/companion-channel/MPlusLogs-Companion-Portable.zip): распакуйте папку целиком и запустите **MPlusLogs-Companion.exe**, оставив папку **_internal** рядом с EXE. Обе ссылки всегда ведут на текущую версию.

    Не размещайте Companion внутри папки отдельного аддона, например **AddOns\\MPlusLogs**: обновление этого аддона может удалить файлы Companion. Сама папка **AddOns** или отдельная папка Companion подходят. Установщик рекомендует **%LOCALAPPDATA%\\Programs\\MPlusLogs Companion** и позволяет заново выбрать папку при переустановке.
2. Запустите Companion и войдите в Warcraft Logs через встроенный общий API. Подтвердите доступ в браузере; создавать личный API-клиент не требуется.

    Общий лимит — 9000 баллов WCL в час на всех пользователей этого клиента. Личный API можно подключить по желанию для отдельного лимита; в Companion есть инструкция.

3. В WoW при формировании группы для М+ над списком заявок появится кнопка **«Загрузить логи всех»**.
4. В окне аддона нажмите **Ctrl+C** и дождитесь звукового сигнала Companion — он означает, что ответ готов. Звук включён по умолчанию; MPlusLogs Companion может оставаться в трее.
    - **Без звука:** перед нажатием **Ctrl+V** дождитесь в окне Companion сообщения **«Ответ в буфере. Вернитесь в WoW и нажмите Ctrl+V»**.
5. Когда ответ готов, нажмите **Ctrl+V** в том же окне аддона. Загруженные результаты появятся в колонке **«Логи»**.

Если Companion сообщает, что буфер изменился, нажмите в нём **«Скопировать последний ответ»**, затем вставьте его в WoW через **Ctrl+V**.

Можно также воспользоваться `/mpl`: в пати команда открывает логи участников группы, а вне пати — выбранного игрока или ваши, если игрок не выбран.

### Полезно знать

- Если сервер неизвестен, кандидат с публичными сезонными логами и совпадающей основной ролью WCL получает приоритет перед кандидатами без логов. Если остаются несколько кандидатов, аддон предлагает выбрать сервер.
- `/mpl errors` копирует через Companion до 20 последних записей локального журнала ошибок WCL. Нажмите Ctrl+C в окне команды, дождитесь уведомления и вставьте текст в сообщение. Вход в WCL не нужен. Сетевые сбои, исчерпание квоты, скрытые и отсутствующие профили в этот журнал не записываются.
- Локальный предел Companion составляет 1000 запросов за скользящий час для общего API и 3600 для личного. Это количество запросов локальной копии программы, а не квота WCL в баллах.
- Оба варианта Companion поддерживают обновление из программы: установленная версия обновляется через Setup; portable версия скачивает ZIP и автоматически заменяет свои файлы. При ошибке замены или самопроверки новой версии восстанавливается предыдущая. Обновляйте Companion, чтобы он поддерживал новые запросы аддона.
- Оба варианта сохраняют вход и настройки в AppData и поддерживают автозапуск с Windows или WoW Retail. После ручного переноса папки portable включите автозапуск заново из нового расположения.
- Кнопка **«Обновить М+ логи»** запрашивает свежие данные Warcraft Logs, если с последней успешной загрузки для этого персонажа и специализации прошло пять минут. Чтение кэша и загрузка других игроков не запускают этот таймер заново.
- Загруженные данные сохраняются между сессиями. **«Последняя загрузка»** — дата получения данных, а не прохождения ключа. Устаревшие данные показаны серым.
- В статистику попадают только прохождения, доступные Warcraft Logs. Если логов нет, это видно в окне. Проценты не оценивают выживание, прерывания и выполнение механик.
- Companion обрабатывает только запросы MPlusLogs из буфера обмена. Другой текст не отправляется в Warcraft Logs.

Настройки аддона находятся в WoW: **«Параметры → Модификации → MPlusLogs»**. Аддон использует язык вашего клиента WoW. Язык Companion можно поменять в **«Настройки → Язык»**.

Есть вопрос или идея? Заходите в [Discord](https://discord.gg/URUukHCUW).

[Исходный код и сообщения об ошибках](https://github.com/indrih17/MPlusLogs).

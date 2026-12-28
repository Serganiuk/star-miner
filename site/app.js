'use strict';
const T = {
  uk: { rocks:'Камені', places:'Місця', calc:'Розрахунок', gear:'Техніка', live:'Гра', refinery:'Refinery', rSes:'Намайнене за сесію', rHold:'Зараз у трюмі', rTry:'Приклад: 32 SCU', rNone:'У цій сесії ще нічого не намайнено, тому показую приклад. Щойно в CARGO з’явиться руда, тут буде вона.', rMethod:'Метод переробки', rWhere:'Де переробити: найвигідніші станції', rThen:'Куди везти після переробки', rNote:'Відсоток виходу, час і ціна методів приблизні (scminer.rocks для 5.0); інші джерела дають інші числа. Точні покаже термінал у грі. Бонуси станцій і ціни: UEX. Програма показує можливий виторг: сам продаж вона не бачить.', rOut:'Після переробки', rRev:'Виторг після продажу', rTime:'Час переробки', rFee:'Ціна переробки', rRaw:'Якщо продати сирою', fuseT:'до вибуху', fuseE:'приблизно, звір із таймером гри', fuseG:'за таймером гри', fuse0:'Час вийшов! Здай або скинь вантаж', dy:'д', history:'Історія', nowSes:'Ця сесія', pastSes:'Попередні сесії', allSes:'За весь час', mined:'Намайнив', worthRaw:'Приблизна вартість', perH:'За годину', playT:'Час у грі', noMined:'Поки порожньо. У вкладці «Гра» введи дані каменю й натисни «Руда зібрана».', sesNote:'Сесія починається із запуском гри. Закрив гру: наступного разу буде нова. Продаж чи скидання вантажу нічого не віднімає. Вартість приблизна: найкраща ціна сирої руди, а де сиру не купують, то після переробки.', needPC:'Історію веде програма на ПК. Відкрий сторінку з неї або через QR-код.', hr:'год', mnt:'хв', search:'Назва руди або сигнатура', all:'Усі', ship:'Корабель', ground:'ROC / техніка', hand:'Ручний',
    back:'← Назад', refined:'перероблена', raw:'сира', noprice:'немає ціни', perscu:'за 1 SCU', gMined:'Руда зібрана', gSaved:'Записано в історію', gNeed:'Спершу впиши SCU каменю і скільки відсотків якої руди.', gSes:'За цю сесію', gUndo:'Скасувати останнє', gFail:'Не записалося. Перевір, чи працює програма на ПК, і натисни ще раз.', hAll:'Уся історія', hBy:'За сесіями', hCount:'Сесій', gHas:'У камені є', gRes:'Ресурс', gAdd:'Додати ресурс', gWhere:'Де ти зараз?', gPick:'Який камінь бачиш', gEff:'Біля resistance гра показує #%', gMix:'Що всередині, % (для ціни)', gClear:'Очистити числа', gOver:'Відсотків разом більше ніж 100.', gHint:'Введи масу й resistance з панелі SCAN RESULTS.', sigNone:'No ore has this signature. Most often it is debris or another object.', sigfound:'Сигнатура', stones:'каменів у групі', nosig:'Такої сигнатури немає. Перевір число або введи назву руди.', none:'Нічого не знайдено.',
    res:'Resistance', inst:'Instability', sig:'Сигнатура 1 каменю', dens:'Щільність, г/см³', tier:'Рідкість', how:'Чим копати', sellref:'Де продати перероблену', sellraw:'Де продати сиру', sellgem:'Де продати', where:'Де шукати', yield:'Де краще переробляти', inside:'Що всередині', share:'трапляється', quality:'Quality', more:'Показати ще', best:'Чим краще ламати', openCalc:'Порахувати цей камінь', volatile:'Нестабільна руда: може вибухнути під час перевезення.', old:'стара ціна', days:'дн. тому', today:'сьогодні', cluster:'каменів разом',
    system:'Система', find:'Назва місця', orefilter:'Руда', any:'Будь-яка', mbase:'майнінгових баз',
    build:'Збірка', bare:'Лише лазер', passiveOn:'З пасивними', allOn:'Активні увімкнено', breakP:'Потужність зламу', extP:'Витягування', heavy:'Найважчий камінь, кг', atres:'якщо resistance', costb:'Ціна збірки', cheapest:'найдешевше', partprice:'без частин, які не продаються', addcmp:'Додати до порівняння', cmp:'Порівняння збірок', del:'Прибрати', buildnote:'Бонуси перемножуються, як у калькуляторах гравців. Найважчий камінь є оцінкою за формулою гравців. На MOLE потужність вказана для всіх увімкнених лазерів разом.', effectsL:'Ефекти', cmphint:'Додай дві або більше збірок, щоб порівняти їх поруч.', crack:'Чи зламаю', worth:'Ціна каменю', refine:'Сира чи переробка', trip:'Рейс і команда', mass:'Маса, кг', vol:'SCU каменю або вантажу', instS:'Instability зі сканера', resS:'Resistance, %', shipL:'Корабель', heads:'Активних лазерів', laser:'Лазер', module:'Модуль', gadget:'Гаджет', no:'Немає',
    yes:'Зламаєш', edge:'На межі', nope:'Не зламаєш', power:'Твоя потужність', need:'Потрібно', effres:'Resistance з обладнанням', effinst:'Instability з обладнанням', recs:'Найкраще для цього каменю', apply:'Поставити', model:'Приблизний розрахунок за формулою гравців. Числа вводь зі сканера без впливу лазера.', enter:'Введи масу, resistance та instability зі сканера.', norec:'Жодна комбінація на цьому кораблі не зламає камінь. Клич другий корабель або шукай менший.',
    ore:'Руда', pct:'Частка, %', scuk:'SCU, якщо знаєш', addore:'Додати руду', total:'Разом', est:'Введи загальні SCU і частку кожної руди, або одразу SCU руди. З маси в кг точно порахувати SCU не можна.',
    scu:'SCU сирої руди', yieldp:'Базовий вихід, %', station:'Станція переробки', bonus:'бонус', cost:'Вартість переробки', rawp:'Продати сирою', refp:'Після переробки', better:'Вигідніше', byraw:'продати сирою', byref:'переробити', gets:'Отримаєш SCU', yieldnote:'50 % є лише стартовим числом. Впиши вихід і вартість, які показує термінал переробки у грі.', methods:'Методи переробки (3 = найбільше)', my:'вихід', mc:'вартість', ms:'швидкість', rawnone:'сиру ніхто не купує',
    income:'Дохід', costs:'Витрати', hours:'Години', people:'Гравців', net:'Чистий прибуток', perhour:'За годину', each:'Кожному',
    lasers:'Лазери', modules:'Модулі', gadgets:'Гаджети', ships:'Кораблі й техніка', sizeL:'розмір', slots:'слотів', range:'Дальність', extract:'Видобуток', buy:'Де купити', nobuy:'Немає даних про продаж.', active:'активний', passive:'пасивний', uses:'використань', sec:'с', crew:'Екіпаж', orecap:'Руда, SCU', lasersN:'Лазери', fixed:'лазер не міняється', unk:'не підтверджено',
    modsSeen:'Прочитано з гри.', modsNone:'Модулі прочитаю, щойно увімкнеш майнінг.', gearNone:'Лазер і модулі прочитаю, щойно увімкнеш майнінг.', upto:'Твоє обладнання зламає приблизно до', withact:'з активними модулями до', withact2:'З активними модулями', noact:'Без них', kg:'кг', connect:'Підключити гру', liveintro:'Потрібен Windows-помічник, запущений на ПК з грою. Далі все саме: летиш, програма бачить сигнатуру й показує руду, скануєш камінь і бачиш склад, ціну та лазер.', get:'Завантажити помічника', waiting:'Помічник працює, чекаю на гру.', off:'Помічника не знайдено. Запусти його на цьому ПК і дозволь браузеру доступ до локальної мережі.', minon:'Режим майнінгу увімкнено', minoff:'Режим майнінгу вимкнено', loc:'Ти тут', noloc:'Для цієї локації немає даних про камені.', seekH:'Шукаю каміння', nolive:'Наведи корабель на камінь: щойно на екрані гри з’явиться назва руди або сигнатура, вона засвітиться тут сама. Навколо кружляють руди, які бувають у цьому місці.', stop:'Відключити', autolock:'Щоб iPad точно не засинав: Settings → Display & Brightness → Auto-Lock → Never.', tapWake:'Торкнись тут, щоб екран не засинав', unit:'aUEC за SCU', empty:'Порожній камінь: лише inert materials, руди немає. Лети далі.', noRes:'Resistance ще не прочитано, тому поки не рахую, чи зламаєш.', rOwn:'Вибрати самому', sentOk:'Надіслано у твій приватний GitHub. Тепер скажи Claude: «глянь знімок».', sending:'Надсилаю…', sentNo:'Не надіслалося', spare:'Запас потужності', lack:'Бракує потужності', addGad:'Додай гаджет', addMod:'Додай модуль', helpH:'Що поміняти у твоєму спорядженні', helpNo:'Одної заміни не досить: потрібен інший лазер, ще один гравець або легший камінь.', noslot:'слота немає', fromgame:'Твоє спорядження з гри', usemine:'поставити моє', inert:'Inert materials (порожнє)', quality:'Quality', modNote:'Гра вже врахувала твій лазер: #%. Без нього resistance @%.', inHold:'У трюмі зараз', gameSays:'Гра каже', leftOut:'Ще не розібрав', holdWait:'Увімкни майнінг у грі, і тут з’явиться те, що в трюмі.', lastRock:'Останній відсканований камінь', wholeSys:'Точного місця в базі немає. Ось що буває в системі', eyesSee:'Читаю екран гри', eyesWords:'слів', eyesOff:'Читання екрана вимкнено в програмі на ПК.', eyesBack:'Гра на ПК зараз не попереду: клацни по її вікну.', snap:'Знімок екрана гри для налаштування', snapWait:'Роблю знімок… Гра має бути попереду', snapDone:'Готово. Затисни картинку пальцем, збережи й надішли в чат Claude. Глянь, чи немає на ній зайвого.', snapFail:'Не вдалося. Спробуй ще раз.', snapWhy:'Якщо програма не бачить руду: виведи її на екран гри й натисни.', onscreen:'Бачу на екрані гри', notMiner:'Цей корабель не має майнінгового лазера, тому злам не рахую.', ahead:'Попереду', scanned:'Камінь відскановано', sellat:'Продати', value:'Ціна каменю', ago:'с тому', could:'Може бути', yourgear:'З твоїм обладнанням', eyeserr:'Не можу прочитати екран. Перевір, що гра у режимі Borderless і в Windows встановлено англійську мову.', notel:'Гра ще не під’єднана. Запусти Star Citizen.', auth:'Гра не прийняла passphrase. Перезапусти помічника.',
    updated:'Оновлено', nodata:'База ще порожня. Перше оновлення триває приблизно 10 хвилин.', loaderr:'Не вдалося завантажити базу. Перевір інтернет і натисни «Оновити».', patch:'гра', datafrom:'Камені й місця: дані версії', gearfrom:'Обладнання: дані версії', srcold:'Джерело зараз не відповідає, показано попередні дані.', refresh:'Оновити', settings:'Меню', sharebtn:'Поділитися програмою', install:'Встановити на пристрій', installhelp:'На iPhone та iPad: Поділитися → На початковий екран. На комп’ютері: значок встановлення в адресному рядку браузера.', force:'Запустити повне оновлення бази (власник)', copied:'Посилання скопійовано', credits:'Ціни: UEX (надсилають гравці). Камені, місця, обладнання: Star Citizen Wiki. Неофіційна програма фанатів.', awake:'Не гасити екран', rights:'Усі права захищено.', support:'Підтримати автора', sources:'Джерела й версії', auto:'База оновлюється сама двічі на день.' },
  en: { rocks:'Rocks', places:'Places', calc:'Calculator', gear:'Gear', live:'Game', refinery:'Refinery', rSes:'Mined this session', rHold:'In the hold now', rTry:'Example: 32 SCU', rNone:'Nothing mined in this session yet, so this is an example. Ore from the CARGO list will appear here.', rMethod:'Refining method', rWhere:'Where to refine: best stations', rThen:'Where to sell after refining', rNote:'Method yield, time and fee are approximate (scminer.rocks for 5.0); other sources give other numbers. The in-game terminal shows the exact ones. Station bonuses and prices: UEX. This is possible revenue: the program cannot see the sale itself.', rOut:'After refining', rRev:'Revenue when sold', rTime:'Refining time', rFee:'Refining fee', rRaw:'If sold raw', fuseT:'until it explodes', fuseE:'approximate, check the game timer', fuseG:'from the game timer', fuse0:'Time is up! Unload or jettison', dy:'d', history:'History', nowSes:'This session', pastSes:'Earlier sessions', allSes:'All time', mined:'Mined', worthRaw:'Approximate value', perH:'Per hour', playT:'Time in game', noMined:'Empty so far. In the Game tab type the numbers of the rock and press “Ore collected”.', sesNote:'A session starts when the game starts. Close the game and the next start is a new one. Selling or dropping cargo takes nothing away. The value is approximate: best raw price, or the refined value where nobody buys it raw.', needPC:'The PC program keeps the history. Open this page from it or with the QR code.', hr:'h', mnt:'min', search:'Ore name or signature', all:'All', ship:'Ship', ground:'ROC / vehicle', hand:'Hand',
    back:'← Back', refined:'refined', raw:'raw', noprice:'no price', perscu:'per 1 SCU', gMined:'Ore collected', gSaved:'Saved to history', gNeed:'First type the SCU of the rock and the share of each ore.', gSes:'This session', gUndo:'Undo the last one', gFail:'Not saved. Check that the program on the PC is running and press again.', hAll:'All time', hBy:'By session', hCount:'Sessions', gHas:'In this rock', gRes:'Resource', gAdd:'Add a resource', gWhere:'Where are you?', gPick:'Which rock do you see', gEff:'The game shows # % next to resistance', gMix:'What is inside, % (for the price)', gClear:'Clear the numbers', gOver:'The shares add up to more than 100%.', gHint:'Type the mass and resistance from SCAN RESULTS.', sigNone:'No ore has this signature. Most often it is debris or another object.', sigfound:'Signature', stones:'rocks in the group', nosig:'No match for this signature. Check the number or type an ore name.', none:'Nothing found.',
    res:'Resistance', inst:'Instability', sig:'Signature of 1 rock', dens:'Density, g/cm³', tier:'Rarity', how:'Mined with', sellref:'Where to sell refined', sellraw:'Where to sell raw', sellgem:'Where to sell', where:'Where to find it', yield:'Best refineries', inside:'What is inside', share:'found in', quality:'Quality', more:'Show more', best:'Best way to break it', openCalc:'Calculate this rock', volatile:'Volatile ore: it can explode in transit.', old:'old price', days:'days ago', today:'today', cluster:'rocks together',
    system:'System', find:'Place name', orefilter:'Ore', any:'Any', mbase:'mining bases',
    build:'Build', bare:'Laser only', passiveOn:'With passives', allOn:'Actives on', breakP:'Breaking power', extP:'Extraction', heavy:'Heaviest rock, kg', atres:'if resistance is', costb:'Build cost', cheapest:'cheapest', partprice:'without parts that are not sold', addcmp:'Add to comparison', cmp:'Compare builds', del:'Remove', buildnote:'Bonuses are multiplied, as player calculators do. The heaviest rock is an estimate from the community formula. On the MOLE, power is for all lasers in use together.', effectsL:'Effects', cmphint:'Add two or more builds to compare them side by side.', crack:'Can I break it', worth:'Rock value', refine:'Raw or refined', trip:'Trip and crew', mass:'Mass, kg', vol:'SCU of the rock or cargo', instS:'Instability from scanner', resS:'Resistance, %', shipL:'Ship', heads:'Lasers in use', laser:'Laser', module:'Module', gadget:'Gadget', no:'None',
    yes:'You can break it', edge:'Borderline', nope:'You cannot break it', power:'Your power', need:'Needed', effres:'Resistance with gear', effinst:'Instability with gear', recs:'Best for this rock', apply:'Use this', model:'An estimate from the player community formula. Enter scanner values without your laser’s effect.', enter:'Enter mass, resistance and instability from the scanner.', norec:'No loadout on this ship breaks this rock. Bring a second ship or find a smaller one.',
    ore:'Ore', pct:'Share, %', scuk:'SCU, if known', addore:'Add ore', total:'Total', est:'Enter total SCU and the share of each ore, or the SCU of the ore itself. SCU cannot be worked out reliably from mass in kg.',
    scu:'SCU of raw ore', yieldp:'Base yield, %', station:'Refinery', bonus:'bonus', cost:'Refining cost', rawp:'Sell raw', refp:'After refining', better:'Better', byraw:'sell raw', byref:'refine', gets:'SCU you get', yieldnote:'50% is only a starting number. Enter the yield and cost that the in-game refinery terminal shows.', methods:'Refining methods (3 = highest)', my:'yield', mc:'cost', ms:'speed', rawnone:'nobody buys it raw',
    income:'Income', costs:'Costs', hours:'Hours', people:'Players', net:'Net profit', perhour:'Per hour', each:'Each player',
    lasers:'Lasers', modules:'Modules', gadgets:'Gadgets', ships:'Ships and vehicles', sizeL:'size', slots:'slots', range:'Range', extract:'Extraction', buy:'Where to buy', nobuy:'No shop data.', active:'active', passive:'passive', uses:'uses', sec:'s', crew:'Crew', orecap:'Ore, SCU', lasersN:'Lasers', fixed:'laser cannot be swapped', unk:'not confirmed',
    modsSeen:'Read from the game.', modsNone:'Modules will be read when you switch mining on.', gearNone:'Laser and modules will be read when you switch mining on.', upto:'Your gear breaks up to about', withact:'with active modules up to', withact2:'With active modules', noact:'Without them', kg:'kg', connect:'Connect the game', liveintro:'Needs the Windows helper running on the PC with the game. The rest is automatic: fly, and the app sees the signature and shows the ore; scan the rock to see its contents, price and laser.', get:'Download the helper', waiting:'The helper is running and waiting for the game.', off:'Helper not found. Start it on this PC and allow the browser to access the local network.', minon:'Mining mode is on', minoff:'Mining mode is off', loc:'You are here', noloc:'No rock data for this location.', seekH:'Looking for rocks', nolive:'Point the ship at a rock: as soon as an ore name or a signature shows on the game screen, it lights up here by itself. The ores that occur in this place circle around.', stop:'Disconnect', autolock:'To be sure the iPad never sleeps: Settings → Display & Brightness → Auto-Lock → Never.', tapWake:'Touch here to keep the screen on', unit:'aUEC per SCU', empty:'Empty rock: inert materials only, no ore. Fly on.', noRes:'Resistance is not read yet, so no verdict for now.', rOwn:'Choose myself', sentOk:'Sent to your private GitHub. Now tell Claude: look at the snapshot.', sending:'Sending…', sentNo:'Not sent', spare:'Spare power', lack:'Power missing', addGad:'Add the gadget', addMod:'Add the module', helpH:'What to change in your gear', helpNo:'One change is not enough: you need another laser, a second player or a lighter rock.', noslot:'no slot', fromgame:'Your gear from the game', usemine:'use mine', inert:'Inert materials (waste)', quality:'Quality', modNote:'The game already counts your laser: #%. Without it resistance is @%.', inHold:'In the hold now', gameSays:'The game says', leftOut:'Not read yet', holdWait:'Switch mining on in the game to see your cargo here.', lastRock:'The last scanned rock', wholeSys:'This exact place is not in the database. Here is what occurs in', eyesSee:'Reading the game screen', eyesWords:'words', eyesOff:'Screen reading is switched off in the PC program.', eyesBack:'The game is not in front on the PC: click its window.', snap:'Snapshot of the game screen for tuning', snapWait:'Taking the snapshot… The game must be in front', snapDone:'Done. Press and hold the picture, save it and send it to the Claude chat. Check that nothing private is on it.', snapFail:'That did not work. Try again.', snapWhy:'If the app does not see an ore: bring it up on the game screen and press this.', onscreen:'Seen on the game screen', notMiner:'This ship has no mining laser, so breaking is not calculated.', ahead:'Ahead', scanned:'Rock scanned', sellat:'Sell', value:'Rock value', ago:'s ago', could:'Could be', yourgear:'With your gear', eyeserr:'Cannot read the screen. Check that the game runs in Borderless mode and that English is installed in Windows.', notel:'The game is not connected yet. Start Star Citizen.', auth:'The game refused the passphrase. Restart the helper.',
    updated:'Updated', nodata:'The database is still empty. The first update takes about 10 minutes.', loaderr:'Could not load the database. Check your connection and press Refresh.', patch:'game', datafrom:'Rocks and places: data from version', gearfrom:'Gear: data from version', srcold:'This source is not answering, showing earlier data.', refresh:'Refresh', settings:'Menu', sharebtn:'Share the app', install:'Install on this device', installhelp:'On iPhone and iPad: Share → Add to Home Screen. On a computer: the install icon in the browser address bar.', force:'Run a full database update (owner)', copied:'Link copied', credits:'Prices: UEX (sent by players). Rocks, places, gear: Star Citizen Wiki. Unofficial fan-made app.', awake:'Keep the screen on', rights:'All rights reserved.', support:'Support the author', sources:'Sources and versions', auto:'The database updates itself twice a day.' }
};
const MODS = { resistance:['Resistance'], laser_instability:['Instability'], optimal_charge_window_size:['Зелена зона','Green zone'], optimal_charge_rate:['Швидкість заряду','Charge rate'], all_charge_rates:['Усі швидкості заряду','All charge rates'], inert_materials:['Інертний матеріал','Inert material'], shatter_damage:['Шкода від вибуху','Shatter damage'], cluster_factor:['Кластер','Cluster'], overcharge_rate:['Перезаряд','Overcharge rate'], catastrophic_charge_rate:['Критичний заряд','Catastrophic charge'] };
const TABS = ['live','rocks','places','calc','gear','refinery','history'];
const ICON = { live:'<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="3"/><path d="M12 1.8v4M12 18.2v4M1.8 12h4M18.2 12h4"/>', rocks:'<path d="M7 3.5h10l4 6-9 11-9-11zM3 9.500h18M9 9.500l3 11 3-11-3-6z"/>', places:'<circle cx="12" cy="12" r="6"/><path d="M5.500 14.500C2.500 17 1.500 18.800 2.200 19.700c1.300 1.600 7-1.200 12.200-5.600s8.300-9 7-10.600c-.7-.9-2.900-.3-5.900 1.400"/>', calc:'<rect x="4.500" y="2.500" width="15" height="19" rx="3"/><path d="M8.500 7h7M8.500 12h.01M12 12h.01M15.500 12h.01M8.500 16.500h.01M12 16.500h.01M15.500 16.500h.01"/>', gear:'<path d="M3 21l8-8M13.500 3.500l7 7-4 4-7-7zM17 3l4 4M8 16l-2-2"/>', refinery:'<path d="M4 21V10l5 3.500V10l5 3.500V4h4.500L20 21zM8 17.500h.01M12 17.500h.01M16 17.500h.01"/>', history:'<path d="M3.500 12a8.500 8.500 0 1 0 2.800-6.300L3.500 8M3.500 3.500V8H8M12 7.500V12l3.200 2"/>' };
const icon = k => `<svg viewBox="0 0 24 24" aria-hidden="true">${ICON[k]}</svg>`;
const store = { get(k, d) { try { const v = JSON.parse(localStorage.getItem(k)); return v ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} } };
const $ = s => document.querySelector(s), esc = s => String(s ?? '').replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
let lang = store.get('lang', (navigator.language || '').startsWith('en') ? 'en' : 'uk'), db = null, loadErr = false, installEvt = null, installHelp = false, message = '';
let S = { tab:'rocks', q:'', method:'', ore:null, loc:null, locq:'', sys:'', locore:'', gear:'lasers', ct:'build', all:{} };
let C = Object.assign({ mass:'', res:'', inst:'', ship:'Prospector', heads:1, laser:'', mods:['','',''], gad:'', parts:[{k:'',pct:'',scu:''}], vscu:'', rk:'', rscu:'32', ry:'50', rt:'', rcost:'0', income:'', costs:'', hours:'', people:'1' }, store.get('calc', {}));
let L = { on: store.get('live', false), data: null, wasMining: false, timer: 0 };
const t = k => T[lang][k] || k, n0 = x => Math.round(x).toLocaleString(lang === 'uk' ? 'uk-UA' : 'en-US'), n1 = x => Number(x).toLocaleString(lang === 'uk' ? 'uk-UA' : 'en-US', { maximumFractionDigits: 1 });
const val = x => { const v = parseFloat(String(x).replace(/\s/g, '').replace(',', '.')); return isFinite(v) ? v : 0; };
const P = k => (db.prices.prices[k] || { raw:[], ref:[], yield:[] }), oreOf = k => db.mining.ores.find(o => o.k === k), term = id => db.prices.terminals[id] || { n:'?', s:'', p:'' };
const oreName = k => (oreOf(k) || P(k)).name || k;
const age = ts => ts ? Math.max(0, Math.floor((Date.now() / 1000 - ts) / 86400)) : 999, STALE = 45;
const ranked = list => [...list].sort((a, b) => (age(a[2]) > STALE) - (age(b[2]) > STALE) || b[1] - a[1]);
const best = k => { const p = P(k); return ranked(p.ref.length ? p.ref : p.raw)[0]; };
const methodLabel = m => /fps|hand/i.test(m) ? t('hand') : /ground|vehicle/i.test(m) ? t('ground') : t('ship');
const inMethod = (o, f) => !f || o.methods.some(m => methodLabel(m) === t(f));
const facts = a => `<div class="facts">${a.filter(x => x[1] !== null && x[1] !== undefined && x[1] !== '').map(([l, v]) => `<div><span>${l}</span><b>${v}</b></div>`).join('')}</div>`;
const chips = (items, cur, act) => `<div class="chips">${items.map(([v, l]) => `<button data-act="${act}" data-v="${esc(v)}" aria-pressed="${v === cur}">${esc(l)}</button>`).join('')}</div>`;
const pctRes = r => r === null || r === undefined ? null : n0(r * 100) + '%';

function listMore(key, items, first) {
  const open = S.all[key], show = open ? items : items.slice(0, first);
  return `<ul class="list">${show.join('')}</ul>` + (!open && items.length > first ? `<button class="back" data-act="more" data-v="${esc(key)}">${t('more')} (${items.length - first})</button>` : '');
}
function sellList(key, list) {
  return listMore(key, ranked(list).map(p => { const x = term(p[0]), d = age(p[2]);
    return `<li class="row"><span>${esc(x.n)}<br><span class="dim small">${esc([x.p, x.s].filter(Boolean).join(', '))}</span></span><span class="end num"><b class="${d > STALE ? 'dim' : 'ore'}">${n0(p[1])}</b><br><span class="small ${d > STALE ? 'bad' : 'dim'}">${d > STALE ? t('old') + ', ' : ''}${d ? d + ' ' + t('days') : t('today')}</span></span></li>`; }), 6);
}
function vRocks() {
  if (S.ore) return vOre(S.ore);
  return `<label class="search-l"><span>${t('search')}</span><input class="search" id="q" type="search" autocomplete="off" value="${esc(S.q)}"></label>
  ${chips([['', t('all')], ['ship', t('ship')], ['ground', t('ground')], ['hand', t('hand')]], S.method, 'method')}<div id="res">${rockResults()}</div>`;
}
function rockResults() {
  const q = S.q.trim().toLowerCase();
  if (/^\d[\d\s.,]*$/.test(q)) {
    const pool = [...db.mining.rocks, ...db.mining.ores.filter(o => !db.mining.rocks.some(r => r.k === o.k)).map(o => ({ n: o.name, k: o.k, sig: o.sig }))], hits = Calc.bySignature(val(q.replace(/[.,]/g, '')), pool), seen = new Set();
    const rows = hits.filter(h => { const r = pool[h.i], k = r.k + h.count; if (seen.has(k)) return false; seen.add(k); return true; });
    return rows.length ? `<ul class="list">${rows.map(h => { const r = pool[h.i]; return `<li><button class="row" data-act="ore" data-v="${esc(r.k)}">${pic(r.k)}<span><b>${esc(r.n)}</b><br><span class="dim small">${h.count} × ${n0(r.sig)}</span></span><span class="end">${h.count} <span class="dim small">${t('stones')}</span></span></button></li>`; }).join('')}</ul>` : `<p>${t('nosig')}</p>`;
  }
  const list = db.mining.ores.filter(o => inMethod(o, S.method) && (!q || o.name.toLowerCase().includes(q))).map(o => [o, best(o.k)]).sort((a, b) => (b[1] ? b[1][1] : 0) - (a[1] ? a[1][1] : 0));
  return list.length ? `<ul class="list">${list.map(([o, p]) => `<li><button class="row" data-act="ore" data-v="${esc(o.k)}">${pic(o.k)}<span><b>${esc(o.name)}</b><br><span class="dim small">${esc([[...new Set(o.methods.map(methodLabel))].join(', '), o.systems.join(', ')].filter(Boolean).join(' · '))}</span></span><span class="end num">${p ? `<b class="ore">${n0(p[1])}</b> <span class="dim small">${t('unit')}</span><br><span class="dim small">${P(o.k).raw.length ? t(P(o.k).ref.length ? 'refined' : 'raw') + ', ' : ''}${esc(term(p[0]).s)}</span>` : `<span class="dim small">${t('noprice')}</span>`}</span></button></li>`).join('')}</ul>` : `<p>${t('none')}</p>`;
}
function rocksWith(k) { return db.mining.rocks.map((r, i) => [r, i]).filter(([r]) => r.k === k || r.parts.some(p => p[0] === k)); }
function placesFor(k) {
  const out = [];
  for (const l of db.mining.locations) for (const g of l.g) for (const [i, p] of g.r) { const r = db.mining.rocks[i]; if (r.k === k) out.push({ l, p, m: g.m, r }); }
  const map = new Map();
  for (const o of out) { const mb = /^mining base/i.test((o.l.n || '').replace(/^.*?:\s*/, '')), key = [mb ? 'MB' + o.l.p : o.l.id, o.m].join('|'); const e = map.get(key); if (!e) map.set(key, { ...o, mb, count: 1 }); else { e.p = Math.max(e.p || 0, o.p || 0); if (e.lastId !== o.l.id && o.l.id !== e.l.id) e.count++; e.lastId = o.l.id; } }
  return [...map.values()].sort((a, b) => (b.p || 0) - (a.p || 0));
}
function rockBox(r) {
  return `<div class="box"><h3>${esc(r.n)} ${r.sig ? `<span class="dim small num">${t('sigfound')} ${n0(r.sig)}${r.cl && r.cl[0] ? ` · ${r.cl[0]}–${r.cl[1]} ${t('cluster')}` : ''}</span>` : ''}</h3>${r.parts.map(p => `<p class="num"><b>${esc(p[1])}</b> ${n1(p[2] || 0)}–${n1(p[3] || 0)}%<br><span class="dim small">${p[4] ? `${t('quality')} ${p[4]}–${p[5]} · ` : ''}resistance ${pctRes(p[7]) ?? '?'} · instability ${p[6] ?? '?'}</span></p>`).join('')}</div>`;
}
function vOre(k) {
  const o = oreOf(k) || { name: oreName(k), methods: [], systems: [], k }, p = P(k), locs = placesFor(k), rocks = rocksWith(k).filter(([r]) => r.k === k), top = best(k);
  const seen = new Set(), uniq = rocks.filter(([r]) => { const s = JSON.stringify([r.sig, r.parts]); if (seen.has(s)) return false; seen.add(s); return true; });
  const isShip = o.methods.some(m => methodLabel(m) === t('ship'));
  return `<button class="back" data-act="back">${t('back')}</button><div class="title">${hero(k, null, false, 'small')}<div><h1>${esc(o.name)}</h1>
  ${top ? `<p><b class="ore num" style="font-size:22px">${n0(top[1])} aUEC</b> <span class="dim">${t('perscu')}, ${esc(term(top[0]).n)}, ${esc(term(top[0]).s)}</span></p>` : ''}
  </div></div>${p.volatile ? `<p class="bad">${t('volatile')}</p>` : ''}
  ${facts([[t('res'), pctRes(o.res)], [t('inst'), o.inst], [t('sig'), ((rocks[0] && rocks[0][0].sig) || o.sig) ? n0((rocks[0] && rocks[0][0].sig) || o.sig) : null], [t('tier'), o.tier && esc(o.tier)], [t('how'), esc([...new Set(o.methods.map(methodLabel))].join(', '))], [t('dens'), o.density]])}
  ${isShip ? `<button class="btn main" data-act="calcore" data-v="${esc(k)}">${t('openCalc')}</button>` : ''}
  <div class="cols"><section><h2>${p.raw.length ? t('sellref') : t('sellgem')}</h2>${p.ref.length ? sellList('ref' + k, p.ref) : `<p class="dim">${t('noprice')}</p>`}
  ${p.raw.length ? `<h2>${t('sellraw')}</h2>${sellList('raw' + k, p.raw)}` : ''}
  ${p.yield.length ? `<h2>${t('yield')}</h2>${listMore('y' + k, p.yield.map(y => `<li class="row"><span>${esc(term(y[0]).n)}<br><span class="dim small">${esc(term(y[0]).s)}</span></span><b class="end num ${y[1] >= 0 ? 'good' : 'bad'}">${y[1] > 0 ? '+' : ''}${y[1]}%</b></li>`), 5)}` : ''}</section>
  <section><h2>${t('where')}</h2>${locs.length ? listMore('l' + k, locs.map(x => `<li><button class="row" data-act="loc" data-v="${esc(x.l.id)}"><span>${x.mb ? `${esc(x.l.p)}: ${x.count} ${t('mbase')}` : esc(x.l.n)}<br><span class="dim small">${esc([x.mb ? '' : x.l.p, x.l.s, x.m].filter(Boolean).join(', '))}</span></span><span class="end num">${x.p ? n1(x.p) + '%' : ''}<br><span class="dim small">${x.p ? t('share') : ''}</span></span></button></li>`), 8) : `<p class="dim">${t('none')}</p>`}
  ${uniq.length ? `<h2>${t('inside')}</h2>${uniq.slice(0, S.all['r' + k] ? 99 : 2).map(([r]) => rockBox(r)).join('')}${uniq.length > 2 && !S.all['r' + k] ? `<button class="back" data-act="more" data-v="r${esc(k)}">${t('more')} (${uniq.length - 2})</button>` : ''}` : ''}</section></div>`;
}
function locDetail(l) {
  return l.g.map(g => `<h2>${esc(g.m || '')}</h2><ul class="list">${[...g.r].sort((a, b) => (b[1] || 0) - (a[1] || 0)).map(([i, p]) => { const r = db.mining.rocks[i], b = best(r.k); return `<li><button class="row" data-act="ore" data-v="${esc(r.k)}">${pic(r.k)}<span><b>${esc(r.n)}</b><br><span class="dim small num">${r.sig ? t('sigfound') + ' ' + n0(r.sig) : ''}</span></span><span class="end num">${b ? `<b class="ore">${n0(b[1])}</b> <span class="dim small">${unitOf(r.k)}</span>` : ''}<br><span class="dim small">${p ? t('share') + ' ' + n1(p) + '%' : ''}</span></span></button></li>`; }).join('')}</ul>`).join('');
}
function vPlaces() {
  if (S.loc) { const l = db.mining.locations.find(x => x.id === S.loc); if (l) return `<button class="back" data-act="back">${t('back')}</button><div class="title">${placePic(l).replace('class="pic"', 'class="pic big"')}<div><h1>${esc(l.n)}</h1><p class="dim">${esc([l.t, l.p, l.s].filter(Boolean).join(', '))}</p></div></div>${locDetail(l)}`; }
  const sys = [...new Set(db.mining.locations.map(l => l.s))].filter(Boolean).sort();
  return `${chips([['', t('all')], ...sys.map(s => [s, s])], S.sys, 'sys')}<div class="form"><label>${t('find')}<input id="locq" type="search" value="${esc(S.locq)}"></label><label>${t('orefilter')}<select id="locore"><option value="">${t('any')}</option>${oreOptions(S.locore)}</select></label></div><div id="res">${placeResults()}</div>`;
}
function placeResults() {
  const q = S.locq.trim().toLowerCase();
  const list = db.mining.locations.filter(l => (!S.sys || l.s === S.sys) && (!q || (l.n + ' ' + l.p).toLowerCase().includes(q)) && (!S.locore || l.g.some(g => g.r.some(([i]) => db.mining.rocks[i].k === S.locore))));
  const share = l => S.locore ? Math.max(0, ...l.g.flatMap(g => g.r.filter(([i]) => db.mining.rocks[i].k === S.locore).map(r => r[1] || 0))) : 0;
  const order = x => /planet/i.test(x.t) ? 0 : /moon/i.test(x.t) ? 1 : /asteroid|belt/i.test(x.t) && !/mining base/i.test(x.n) ? 2 : 3;
  list.sort((a, b) => S.locore ? share(b) - share(a) : a.s.localeCompare(b.s) || order(a) - order(b) || (a.n || '').localeCompare(b.n || ''));
  return list.length ? listMore('places', list.map(l => `<li><button class="row" data-act="loc" data-v="${esc(l.id)}">${placePic(l)}<span><b>${esc(l.n)}</b><br><span class="dim small">${esc([l.t, l.p, l.s].filter(Boolean).join(', '))}</span></span><span class="end num dim small">${S.locore ? n1(share(l)) + '%' : new Set(l.g.flatMap(g => g.r.map(r => db.mining.rocks[r[0]].k))).size}</span></button></li>`), 40) : `<p>${t('none')}</p>`;
}
const oreOptions = cur => [...db.mining.ores].sort((a, b) => a.name.localeCompare(b.name)).map(o => `<option value="${esc(o.k)}" ${o.k === cur ? 'selected' : ''}>${esc(o.name)}</option>`).join('');
const inp = (k, label, extra = '') => `<label>${label}<input data-c="${k}" inputmode="decimal" value="${esc(C[k])}" ${extra}></label>`;
const sel = (k, label, opts, cur) => `<label>${label}<select data-c="${k}">${opts.map(([v, l]) => `<option value="${esc(v)}" ${String(v) === String(cur) ? 'selected' : ''}>${esc(l)}</option>`).join('')}</select></label>`;
const miners = () => db.ships.filter(s => s.type === 'ship');
function rig() {
  const ship = miners().find(s => s.name === C.ship) || miners()[0]; let lasers = db.gear.lasers.filter(l => l.size === ship.size && (l.n !== 'Hyūn' || ship.fixed === 'Hyūn'));
  if (ship.swap === false && ship.fixed) { const f = lasers.filter(l => l.n.includes(ship.fixed)); if (f.length) lasers = f; }
  const laser = lasers.find(l => l.n === C.laser) || lasers[0], slots = laser ? Math.min(laser.slots, 3) : 0;
  const mods = C.mods.slice(0, slots).map(m => db.gear.modules.find(x => x.n === m)).filter(Boolean);
  return { ship, lasers, laser, slots, mods, heads: Math.min(Math.max(1, +C.heads || 1), ship.lasers), gad: db.gear.gadgets.find(g => g.n === C.gad) || null };
}
function vCalc() {
  if (L.on && L.data && !(L.data.show && L.data.show.scan)) syncRig(L.data);
  const mine = L.on && L.data && L.data.show && L.data.show.scan && !document.activeElement?.matches?.('select') ? myRig(L.data) : null, sig = mine && mine.laser ? JSON.stringify([mine.ship.name, mine.laser.n, mine.mods.map(m => m.n)]) : '';
  if (sig && store.get('gearsig', '') !== sig) { C.ship = mine.ship.name; C.laser = mine.laser.n; C.mods = [0, 1, 2].map(i => mine.mods[i] ? mine.mods[i].n : ''); store.set('calc', C); store.set('gearsig', sig); } // new gear seen in the game: use it here too
  const body = { build: cBuild, crack: cCrack, worth: cWorth, refine: cRefine, trip: cTrip }[S.ct]();
  return chips([['build', t('build')], ['crack', t('crack')], ['worth', t('worth')], ['refine', t('refine')], ['trip', t('trip')]], S.ct, 'ct') + (sig ? `<p class="good small">${t('fromgame')}: ${esc([mine.ship.name, mine.laser.n, ...mine.mods.map(m => m.n)].join(' + '))} <button class="back" data-act="mygear">${t('usemine')}</button></p>` : '') + body;
}
const partText = m => [m.power ? `${t('breakP')} ${sign(m.power * 100)}` : '', m.ext ? `${t('extP')} ${sign(m.ext * 100)}` : '', modText(m.mod)].filter(Boolean).join(' · ');
const sign = x => (x > 0 ? '+' : '') + n1(x) + '%';
function picker(k, label, list, cur) {
  const o = m => `<option value="${esc(m.n)}" ${m.n === cur ? 'selected' : ''}>${esc(m.n)}</option>`, act = list.filter(m => m.active), pas = list.filter(m => !m.active), m = list.find(m => m.n === cur);
  return `<label>${label}<select data-c="${k}"><option value="">${t('no')}</option>${act.length ? `<optgroup label="${t('passive')}">${pas.map(o).join('')}</optgroup><optgroup label="${t('active')}">${act.map(o).join('')}</optgroup>` : pas.map(o).join('')}</select>${m ? `<span class="small">${partText(m)}${m.active ? ` · ${m.sec ?? '?'} ${t('sec')}, ${m.uses ?? '?'} ${t('uses')}` : ''}</span>` : ''}</label>`;
}
function rigForm(r) {
  return `<div class="form rig">${sel('ship', t('shipL'), miners().map(s => [s.name, s.maker + ' ' + s.name]), r.ship.name)}${r.ship.lasers > 1 ? sel('heads', t('heads'), [1, 2, 3].slice(0, r.ship.lasers).map(x => [x, x]), r.heads) : ''}
  <label>${t('laser')}<select data-c="laser">${r.lasers.map(l => `<option ${r.laser && l.n === r.laser.n ? 'selected' : ''}>${esc(l.n)}</option>`).join('')}</select>${r.laser ? `<span class="small">${modText(r.laser.mod)}</span>` : ''}</label>
  ${Array.from({ length: r.slots }, (_, i) => picker('mods.' + i, t('module') + ' ' + (i + 1), db.gear.modules, C.mods[i])).join('')}${Array.from({ length: Math.max(0, 3 - r.slots) }, (_, i) => `<label class="shut">${t('module')} ${r.slots + i + 1}<select disabled><option>${t('noslot')}</option></select></label>`).join('')}${picker('gad', t('gadget'), db.gear.gadgets, C.gad)}</div>`;
}
// +1: more is better, -1: less is better
const WANT = { resistance: -1, laser_instability: -1, optimal_charge_window_size: 1, optimal_charge_rate: 1, inert_materials: -1, overcharge_rate: -1, shatter_damage: -1, cluster_factor: 1 };
const label = k => (MODS[k] || [k])[lang === 'en' ? 1 : 0] || (MODS[k] || [k])[0];
const effCell = (k, v) => `<td class="${Math.abs(v) < .05 ? 'dim' : v * WANT[k] > 0 ? 'good' : 'bad'}">${Math.abs(v) < .05 ? '0' : sign(v)}</td>`;
function statTable(heads, cols) {
  const line = (l, f) => `<tr><th scope="row">${l}</th>${cols.map(c => `<td>${f(c)}</td>`).join('')}</tr>`, used = Object.keys(WANT).filter(k => cols.some(c => Math.abs(c.eff[k]) >= .05));
  return `<div class="scroll"><table class="num"><thead><tr><td></td>${heads.map(h => `<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${line(t('breakP'), c => `<b class="ore">${n0(c.max)}</b>`)}${line(t('extP'), c => n0(c.ext))}
  ${used.map(k => `<tr><th scope="row">${label(k)}</th>${cols.map(c => effCell(k, c.eff[k])).join('')}</tr>`).join('')}${[0, 25, 50, 75].map((q, i) => line(`${t('heavy')}<br><b>${t('atres')} ${q}%</b>`, c => n0(c.mass[i]))).join('')}</tbody></table></div>`;
}
const cheap = x => x && x.shops && x.shops[0];
function costOf(r) { const each = [r.laser, ...r.mods], sum = each.reduce((a, x) => a + (cheap(x) ? cheap(x)[2] : 0), 0) * r.heads + (cheap(r.gad) ? cheap(r.gad)[2] : 0); return { sum, gap: [...each, r.gad].filter(Boolean).some(x => !cheap(x)) }; }
function cBuild() {
  const r = rig(), pas = r.mods.filter(m => !m.active), hasAct = pas.length < r.mods.length, c = costOf(r);
  const cols = [Calc.build(r.laser, [], null, r.heads), Calc.build(r.laser, pas, r.gad, r.heads), ...(hasAct ? [Calc.build(r.laser, r.mods, r.gad, r.heads)] : [])];
  const list = store.get('builds', []).map(b => { const l = db.gear.lasers.find(x => x.n === b.laser); return l && { b, l, mods: b.mods.map(n => db.gear.modules.find(x => x.n === n)).filter(Boolean), g: db.gear.gadgets.find(x => x.n === b.gad) }; }).filter(Boolean);
  return `${rigForm(r)}${statTable([t('bare'), t('passiveOn'), ...(hasAct ? [t('allOn')] : [])], cols)}
  <p>${t('costb')}: <b class="num">${n0(c.sum)} aUEC</b> <span class="dim small">${t('cheapest')}${c.gap ? ', ' + t('partprice') : ''}</span></p><p><button class="btn main" data-act="addbuild">${t('addcmp')}</button></p>
  <h2>${t('cmp')}</h2>${list.length ? statTable(list.map((x, i) => `${esc(x.b.ship)}${x.b.heads > 1 ? ' ×' + x.b.heads : ''}<br>${esc(x.l.n)}<br><span class="dim small">${esc([...x.mods.map(m => m.n), x.g && x.g.n].filter(Boolean).join(' + ') || t('no'))}</span><br><button class="back" data-act="delbuild" data-v="${i}">${t('del')}</button>`), list.map(x => Calc.build(x.l, x.mods, x.g, x.b.heads))) : `<p class="dim">${t('cmphint')}</p>`}
  <p class="dim small">${t('buildnote')}</p>`;
}
function cCrack() {
  const r = rig();
  return `<div class="form">${inp('mass', t('mass'))}${inp('res', t('resS'))}${inp('inst', t('instS'))}</div>${rigForm(r)}<div id="out">${outCrack()}</div>`;
}
let recs = [], support = '';
fetch('support.json').then(r => r.json()).then(d => { if (/^https:\/\//.test(d.url || '')) support = d.url; }).catch(() => {});
// the smallest change to the player's own gear that breaks this rock
function helpBox(rock, r, now) {
  const run = (mods, gad) => Calc.breakRock(rock, Array(r.heads).fill({ laser: r.laser, modules: mods }), gad).ratio, out = [];
  for (const g of db.gear.gadgets) out.push([run(r.mods, g), `${t('addGad')} ${g.n}`]);
  for (const m of db.gear.modules) { if (r.mods.length < r.slots || r.mods.length < Math.min(3, r.laser.slots)) out.push([run([...r.mods, m], r.gad), `${t('addMod')} ${m.n}`]); r.mods.forEach((o, i) => { if (o.n !== m.n) out.push([run(r.mods.map((x, j) => j === i ? m : x), r.gad), `${o.n} → ${m.n}${m.active ? ` (${t('active')})` : ''}`]); }); }
  const ok = out.filter(x => x[0] >= 1.02 && x[0] > now).sort((a, b) => b[0] - a[0]), gad = ok.filter(x => x[1].startsWith(t('addGad'))).slice(0, 3), mod = ok.filter(x => !x[1].startsWith(t('addGad'))).slice(0, 4);
  return `<h2>${t('helpH')}</h2>${gad.length + mod.length ? `<ul class="list">${[...gad, ...mod].map(x => `<li class="row"><b>${esc(x[1])}</b><span class="end num good">${t('spare')} ${n0((x[0] - 1) * 100)}%</span></li>`).join('')}</ul>` : `<p>${t('helpNo')}</p>`}`;
}
function outCrack(verdict = true, advice = true, r = rig(), live = false) {
  const rock = { mass: val(C.mass), res: val(C.res), inst: val(C.inst) };
  if (!rock.mass || !r.laser) return `<p class="dim">${t('enter')}</p>`;
  const pas = r.mods.filter(m => !m.active), calm = Calc.breakRock(rock, Array(r.heads).fill({ laser: r.laser, modules: pas }), r.gad), x = pas.length < r.mods.length ? Calc.breakRock(rock, Array(r.heads).fill({ laser: r.laser, modules: r.mods }), r.gad) : calm, c = x.ratio >= 1.1 ? 'good' : x.ratio >= 1 ? 'ore' : 'bad';
  recs = Calc.recommend(rock, r.ship, r.heads, db.gear).filter(z => z.r.ratio >= 1).slice(0, 3);
  return (verdict ? `<div class="box" aria-live="polite"><p class="verdict ${c}">${t(c === 'good' ? 'yes' : c === 'ore' ? 'edge' : 'nope')}</p><p>${x.ratio >= 1 ? `${t('spare')}: <b class="num ${c}">${n0((x.ratio - 1) * 100)}%</b>` : `${t('lack')}: <b class="num bad">${n0(Math.max(1, (1 - x.ratio) * 100))}%</b>`}</p>${x !== calm ? `<p class="num">${t('withact2')}. ${t('noact')}: <b class="${calm.ratio >= 1.1 ? 'good' : calm.ratio >= 1 ? 'ore' : 'bad'}">${n0(calm.ratio * 100)}%</b></p>` : ''}<div class="meter"><i style="width:${Math.min(100, x.ratio * 100)}%;background:var(--${c})"></i></div>
  ${facts([[t('power'), n0(x.power)], [t('need'), n0(x.need)], [t('effres'), n1(x.res) + '%'], [t('effinst'), n1(x.inst)]])}</div>${x.ratio < 1.1 ? helpBox(rock, r, x.ratio) : ''}` : '') + (advice ? `<h2>${t('recs')}</h2>${recs.length ? recs.map((z, i) => `<div class="box"><p><b>${esc(z.laser.n)}</b> <span class="${z.r.ratio >= 1.1 ? 'good' : 'ore'} num">${t('spare')} ${n0((z.r.ratio - 1) * 100)}%</span></p><p class="dim">${esc([...z.mods.map(m => m.n), z.gad && z.gad.n].filter(Boolean).join(' + ') || t('no'))}<br><span class="small num">resistance ${n1(z.r.res)}% · instability ${n1(z.r.inst)}</span></p>${live ? '' : `<button class="btn" data-act="apply" data-v="${i}">${t('apply')}</button>`}</div>`).join('') : `<p>${t('norec')}</p>`}` : '') + `<p class="dim small">${t('model')}</p>`;
}
function cWorth() {
  return `<div class="form">${inp('vscu', t('vol'))}</div>${C.parts.map((p, i) => `<div class="form"><label>${t('ore')}<select data-c="parts.${i}.k"><option value=""></option>${oreOptions(p.k)}</select></label><label>${t('pct')}<input inputmode="decimal" data-c="parts.${i}.pct" value="${esc(p.pct)}"></label><label>${t('scuk')}<input inputmode="decimal" data-c="parts.${i}.scu" value="${esc(p.scu)}"></label></div>`).join('')}<button class="btn" data-act="addpart">${t('addore')}</button><div id="out">${outWorth()}</div>`;
}
function outWorth() {
  let raw = 0, ref = 0;
  const rows = C.parts.filter(p => p.k).map(p => { const s = val(p.scu) || val(C.vscu) * val(p.pct) / 100, a = ranked(P(p.k).raw)[0], b = ranked(P(p.k).ref)[0]; raw += a ? s * a[1] : 0; ref += b ? s * b[1] : 0;
    return `<li class="row"><span><b>${esc(oreName(p.k))}</b> <span class="num">${n1(s)} SCU</span><br><span class="dim small">${b ? esc(term(b[0]).n + ', ' + term(b[0]).s) : t('noprice')}</span></span><span class="end num">${b ? n0(s * b[1]) : '–'}<br><span class="dim small">${a ? t('raw') + ' ' + n0(s * a[1]) : ''}</span></span></li>`; });
  return rows.length ? `<ul class="list">${rows.join('')}</ul>${facts([[t('total') + ', ' + t('refined') + ' 100%', n0(ref) + ' aUEC'], [t('total') + ', ' + t('raw'), n0(raw) + ' aUEC']])}<p class="dim small">${t('est')}</p>` : `<p class="dim">${t('est')}</p>`;
}
function cRefine() {
  const ores = db.mining.ores.filter(o => P(o.k).yield.length && P(o.k).ref.length), k = ores.some(o => o.k === C.rk) ? C.rk : (ores[0] || {}).k; C.rk = k; if (!k) return `<p>${t('none')}</p>`;
  const ys = P(k).yield; if (!ys.some(y => String(y[0]) === String(C.rt))) C.rt = String(ys[0][0]);
  return `<div class="form">${sel('rk', t('ore'), ores.map(o => [o.k, o.name]).sort((a, b) => a[1].localeCompare(b[1])), k)}${inp('rscu', t('scu'))}${sel('rt', t('station'), ys.map(y => [y[0], `${term(y[0]).n} (${y[1] > 0 ? '+' : ''}${y[1]}%)`]), C.rt)}${inp('ry', t('yieldp'))}${inp('rcost', t('cost'))}</div><div id="out">${outRefine()}</div>
  <h2>${t('methods')}</h2><ul class="list">${db.prices.methods.map(m => `<li class="row"><span>${esc(m.n)}</span><span class="end dim small num">${t('my')} ${m.y ?? '?'} · ${t('mc')} ${m.c ?? '?'} · ${t('ms')} ${m.s ?? '?'}</span></li>`).join('')}</ul>`;
}
function outRefine() {
  const p = P(C.rk), a = ranked(p.raw)[0], b = ranked(p.ref)[0], y = p.yield.find(y => String(y[0]) === String(C.rt)); if (!b || !y) return '';
  const r = Calc.refine({ scu: val(C.rscu), yield: val(C.ry), bonus: y[1], rawPrice: a ? a[1] : 0, refPrice: b[1], cost: val(C.rcost) });
  return `<div class="box"><p class="verdict good">${t('better')}: ${t(r.diff > 0 ? 'byref' : 'byraw')}${a ? `, +${n0(Math.abs(r.diff))} aUEC` : ''}</p>${facts([[t('refp'), n0(r.refined)], [t('rawp'), a ? n0(r.raw) : t('rawnone')], [t('gets'), n1(r.out)]])}<p class="dim small">${t('refined')}: ${esc(term(b[0]).n)}, ${esc(term(b[0]).s)}${a ? `. ${t('raw')}: ${esc(term(a[0]).n)}, ${esc(term(a[0]).s)}` : ''}</p></div><p class="dim small">${t('yieldnote')}</p>`;
}
const cTrip = () => `<div class="form">${inp('income', t('income'))}${inp('costs', t('costs'))}${inp('hours', t('hours'))}${inp('people', t('people'))}</div><div id="out">${outTrip()}</div>`;
function outTrip() { const r = Calc.trip({ income: val(C.income), costs: val(C.costs), hours: val(C.hours), people: val(C.people) || 1 }); return facts([[t('net'), n0(r.net)], [t('perhour'), val(C.hours) ? n0(r.perHour) : '–'], [t('each'), n0(r.each)]]); }
const modText = m => Object.entries(m || {}).map(([k, v]) => `${esc((MODS[k] || [k.replace(/_/g, ' ')])[lang === 'en' ? 1 : 0] || (MODS[k] || [k])[0])} ${v > 0 ? '+' : ''}${n1(v)}%`).join(' · ');
const shop = s => `<h3>${t('buy')}</h3>${s.length ? s.slice(0, 8).map(x => `<p class="row" style="padding:4px 0;min-height:0"><span>${esc(x[0])} <span class="dim small">${esc(x[1])}</span></span><b class="end num">${n0(x[2])}</b></p>`).join('') : `<p class="dim">${t('nobuy')}</p>`}`;
function vGear() {
  const g = S.gear; let body;
  if (g === 'ships') body = db.ships.map(s => `<div class="box"><h3>${esc(s.maker)} ${esc(s.name)}</h3>${facts([[t('crew'), s.crew], [t('orecap'), s.ore], [t('lasersN'), `${s.lasers} × S${s.size}`]])}${s.swap === false ? `<p class="dim small">${t('fixed')}: ${esc(s.fixed)}</p>` : ''}</div>`).join('');
  else if (g === 'lasers') body = db.gear.lasers.map(l => `<details><summary><b>${esc(l.n)}</b> <span class="dim">S${l.size}</span> <span class="num ore">${n1(l.max)}</span>${fx() ? `<i class="beam" style="--w:${Math.max(3, l.max / Math.max(...db.gear.lasers.map(x => x.max)) * 100)}%"></i>` : '<br>'}<span class="dim small">${modText(l.mod)}</span></summary><div>${facts([[lang === 'uk' ? 'Потужність' : 'Power', `${n1(l.min)}–${n1(l.max)}`], [t('extract'), l.ext && n0(l.ext)], [t('range'), l.opt && `${l.opt}–${l.rng} m`], [t('slots'), l.slots]])}${shop(l.shops)}</div></details>`).join('');
  else body = db.gear[g].map(m => `<details><summary><b>${esc(m.n)}</b> ${g === 'modules' ? `<span class="dim">${t(m.active ? 'active' : 'passive')}</span>` : ''}<br><span class="dim small">${partText(m)}</span></summary><div>${m.active ? `<p>${m.uses ?? '?'} ${t('uses')}, ${m.sec ?? '?'} ${t('sec')}</p>` : ''}${shop(m.shops)}</div></details>`).join('');
  return chips(['lasers', 'modules', 'gadgets', 'ships'].map(x => [x, t(x)]), g, 'gear') + body;
}
const local = () => location.port === '8787' || /^(localhost|127\.|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(location.hostname);
const repo = () => { const m = location.hostname.match(/^([\w-]+)\.github\.io$/); return m ? `https://github.com/${m[1]}/${location.pathname.split('/')[1]}` : null; };
const flatName = x => (x || '').toLowerCase().replace(/ system$/, '').replace(/[^a-z0-9]/g, '').replace(/^pyro(vi|iv|v|iii|ii|i)(?=l\d)/, (_, n) => 'pyr' + { i: 1, ii: 2, iii: 3, iv: 4, v: 5, vi: 6 }[n]);
function liveLoc(d) {
  const L0 = db.mining.locations.filter(l => flatName(l.n) !== flatName(l.s)), here = [d.place, ...[...(d.location || [])].reverse()].filter(Boolean);
  const sys = [...new Set(L0.map(l => l.s))].find(x => here.some(n => flatName(n) === flatName(x))), mine = L0.find(l => l.id === C.gplace && (!sys || l.s === sys));
  for (const n of here) { const f = flatName(n), l = L0.find(l => flatName(l.n) === f) || (f.length > 3 && L0.find(l => (!sys || l.s === sys) && flatName(l.n).length > 3 && (f.startsWith(flatName(l.n)) || flatName(l.n).startsWith(f)))); if (l) return l; }
  if (mine) return { ...mine, byHand: true };
  // the exact place is not known: everything that occurs in this star system, the most common first
  if (!sys) return null;
  const by = {}; for (const l of L0) if (l.s === sys) for (const g of l.g) { const m = by[g.m] || (by[g.m] = new Map()); for (const [i, p] of g.r) { const k = db.mining.rocks[i].k, o = m.get(k); if (!o || (p || 0) > (o[1] || 0)) m.set(k, [i, p]); } }
  return { n: sys, s: sys, whole: true, g: Object.entries(by).map(([m, r]) => ({ m, r: [...r.values()] })) };
}
// the rocks of this place: one touch picks the one in front of the ship
const belt = (d, l) => fx() && !(d && d.connected) ? `<div class="belt">${radar(l)}</div>` : ''; // only at the very start: once the game is connected there is nothing but the numbers
function pickBox(d, l) {
  const sys = l && l.s, all = sys ? db.mining.locations.filter(x => x.s === sys && flatName(x.n) !== flatName(x.s)).sort((a, b) => a.n.localeCompare(b.n)) : [];
  const where = l && (l.whole || l.byHand) ? `<div class="form"><label>${t('gWhere')}<select data-c="gplace"><option value="">${esc(sys)}: ${t('all')}</option>${all.map(x => `<option value="${esc(x.id)}" ${x.id === C.gplace ? 'selected' : ''}>${esc(x.n)}</option>`).join('')}</select></label></div>` : '';
  const groups = l ? [...l.g].sort((a, b) => /ship/i.test(b.m || '') - /ship/i.test(a.m || '')) : [{ m: '', r: db.mining.rocks.map((r, i) => [i, 0]).filter(([i], n, a) => a.findIndex(([j]) => db.mining.rocks[j].k === db.mining.rocks[i].k) === n) }];
  return `${belt(d, l)}<h1 class="pickh">${t('gPick')}${l && !l.whole ? `: ${esc(l.n)}` : ''}</h1>${where}${groups.map(g => { const seen = new Set(), r = [...g.r].sort((a, b) => (b[1] || 0) - (a[1] || 0)).filter(([i]) => { const k = db.mining.rocks[i].k; return !seen.has(k) && seen.add(k); }); return `${groups.length > 1 ? `<h2>${esc(g.m || '')}</h2>` : ''}<div class="tiles">${r.map(([i, p]) => { const x = db.mining.rocks[i], b = best(x.k); return `<button data-act="gpick" data-v="${i}" aria-pressed="${C.gk === String(i)}">${pic(x.k)}<span><b>${esc(oreName(x.k))}</b><br>${p ? `<i class="num">${n1(p)}%</i> ` : ''}<span class="num ore">${b ? n0(b[1]) : ''}</span></span></button>`; }).join('')}</div>`; }).join('')}`;
}
// The ship comes from telemetry, and the laser too when the game names it. What was chosen by hand stays for each ship until it is changed.
function syncRig(d) {
  const ship = liveShip(d); if (!ship) return; let ch = false;
  if (C.onShip !== ship.name) { const f = (C.fits || {})[ship.name], g = (d.fits || {})[d.vehicle] || {}; C.onShip = C.ship = ship.name; if (f) { C.laser = f.laser; C.mods = [...f.mods]; C.gad = f.gad; } else if (g.laser) { C.laser = g.laser; C.mods = [0, 1, 2].map(i => (g.mods || [])[i] || ''); C.gad = ''; } ch = true; }
  const named = db.gear.lasers.filter(l => l.size === ship.size && (d.gear || []).some(g => new RegExp('(^|[^a-z0-9])' + l.n.toLowerCase().replace(/[^a-z0-9ū ]/g, '.') + '($|[^a-z0-9])').test(g.toLowerCase()))).sort((a, b) => b.n.length - a.n.length)[0];
  if (named && C.gameLaser !== ship.name + named.n) { C.gameLaser = ship.name + named.n; if (C.ship === ship.name) C.laser = named.n; ch = true; }
  if (ch) { keepFit(); store.set('calc', C); }
}
function keepFit() { C.fits = { ...(C.fits || {}), [C.ship]: { laser: C.laser, mods: [...C.mods], gad: C.gad } }; }
const laserMod = R => R && R.laser ? Math.round(Calc.build(R.laser, R.mods, null, 1).eff.resistance) : 0;
function rockList() { // rows [{k, p: share, q: quality}]; a new rock starts with what usually is inside
  const x = db.mining.rocks[+C.gk]; if (!x) return []; C.gd = C.gd || {}; const v = C.gd[C.gk] = C.gd[C.gk] || {};
  if (!Array.isArray(v.L)) { v.L = x.parts.map((p, i) => ({ k: p[0], p: v['p' + i] || '', q: '' })); for (const k of Object.keys(v)) if (/^p\d$/.test(k)) delete v[k]; }
  return v.L;
}
const rowScu = l => { const v = (C.gd || {})[C.gk] || {}; return (val(v.v) || 0) * Math.min(100, val(l.p) || 0) / 100; };
function listBox(x) {
  const L = rockList(), all = db.mining.ores.map(o => [o.k, o.name]).sort((a, b) => a[1].localeCompare(b[1])), hint = l => { const m = x.parts.filter(p => p[0] === l.k && p[4]); return m.length ? m[Math.min(m.length - 1, L.filter(z => z.k === l.k).indexOf(l))] : null; };
  return `<h3>${t('inside')}</h3><div class="lines"><div class="ln head"><span>${t('gRes')}</span><span>%</span><span>${t('quality')}</span><span>SCU</span><span></span></div>${L.map((l, i) => { const h = hint(l), c = `gd.${C.gk}.L.${i}.`; return `<div class="ln"><select data-c="${c}k" aria-label="${t('gRes')}">${all.map(([k, n]) => `<option value="${esc(k)}" ${k === l.k ? 'selected' : ''}>${esc(n)}</option>`).join('')}</select><input data-c="${c}p" inputmode="decimal" autocomplete="off" aria-label="%" value="${esc(l.p || '')}"><input data-c="${c}q" inputmode="numeric" autocomplete="off" aria-label="${t('quality')}" placeholder="${h ? h[4] + '–' + h[5] : ''}" value="${esc(l.q || '')}"><b class="num lscu" data-i="${i}">${rowScu(l) ? n1(rowScu(l)) : '–'}</b><button class="x" data-act="lndel" data-v="${i}" aria-label="${t('del')}">×</button></div>`; }).join('')}<p class="ln-rest dim small">${restText()}</p></div><button class="btn" data-act="lnadd">+ ${t('gAdd')}</button>`;
}
function restText() { const L = rockList(), sum = L.reduce((a, l) => a + (val(l.p) || 0), 0), scu = val((C.gd[C.gk] || {}).v) || 0; return sum > 100.5 ? `<span class="bad">${t('gOver')}</span>` : sum > 0 ? `${t('inert')}: ${n1(100 - Math.min(100, sum))}%${scu ? ` · ${n1(scu * (100 - Math.min(100, sum)) / 100)} SCU` : ''}` : ''; }
function syncRows() { const L = rockList(); document.querySelectorAll('.lscu').forEach(e => { const l = L[+e.dataset.i]; e.textContent = l && rowScu(l) ? n1(rowScu(l)) : '–'; }); const e = document.querySelector('.ln-rest'); if (e) e.innerHTML = restText(); }
function handBox(d) {
  const x = db.mining.rocks[+C.gk], R = rig(); if (C.gk === '' || C.gk === undefined || !x) return `<details class="mygear"><summary>${t('yourgear')}: ${esc(R.ship.name)}</summary>${rigForm(R)}</details>`;
  C.gd = C.gd || {}; const v = C.gd[C.gk] = C.gd[C.gk] || {}, m = laserMod(R), many = x.cl && x.cl[1] ? Array.from({ length: x.cl[1] }, (_, i) => n0(x.sig * (i + 1))).slice(0, 6).join(' · ') : x.sig ? n0(x.sig) : '';
  const f = (k, label) => `<label>${label}<input data-c="gd.${C.gk}.${k}" inputmode="decimal" autocomplete="off" value="${esc(v[k] || '')}"></label>`;
  return `<div class="work"><div class="box hand"><div class="title">${pic(x.k)}<div><h2>${esc(oreName(x.k))}</h2><p>${sellLine(x.k)}</p>${many ? `<p class="dim small num">${t('sigfound')}: ${many}</p>` : ''}</div></div>
  <div class="form big">${f('m', t('mass'))}${f('r', 'Resistance, %')}${f('i', 'Instability')}${f('v', 'SCU')}</div>${m ? `<button class="btn tog" data-act="geff" aria-pressed="${!!C.ge}">${C.ge ? '✓ ' : ''}${t('gEff').replace('#', (m > 0 ? '+' : '') + m)}</button>` : ''}
  ${listBox(x)}
  <button class="back" data-act="gclear">${t('gClear')}</button></div><div><div id="gout">${handOut()}</div><div id="gdone">${doneBox()}</div></div></div>
  <h2>${t('yourgear')}: ${esc(R.ship.name)}</h2>${rigForm(R)}<div id="gmore">${handMore()}</div>`;
}
// the rock is in the hold: one press writes it into the history of this session
function handOres() {
  const x = db.mining.rocks[+C.gk], v = (C.gd || {})[C.gk] || {}, scu = val(v.v) || 0, o = {}; if (!x || !scu) return null;
  for (const l of rockList()) { const a = rowScu(l); if (a > 0) o[l.k] = (o[l.k] || 0) + a; }
  if (Object.values(o).reduce((a, b) => a + b, 0) > scu * 1.005) return null;
  for (const k of Object.keys(o)) { o[k] = Math.round(o[k] * 100) / 100; if (!o[k]) delete o[k]; } return Object.keys(o).length ? o : null;
}
const handSign = () => JSON.stringify([C.gk, (C.gd || {})[C.gk] || {}]);
function thisSession() { const all = (L.history && L.history.sessions) || [], s = all[all.length - 1]; return s && Date.now() / 1000 + (L.skew || 0) - s.end < (L.history.gap || 90) + 30 ? s : null; }
function doneBox() {
  if (!local() || !on('history') || (L.data && L.data.show && L.data.show.eyes)) return ''; // with the hold read from the screen it is counted by itself
  const o = handOres(), was = C.gdone === handSign(), s = thisSession(), sum = s ? sumOf(s.ores) : 0;
  return `<div class="box done"><button class="btn main big" data-act="mined" ${!o || was || S.sending ? 'disabled' : ''}>${was ? '✓ ' + t('gSaved') : t('gMined')}</button>${was && o ? `<p class="good">${Object.entries(o).map(([k, a]) => `${esc(oreName(k))} ${n1(a)} SCU`).join(', ')}</p>` : ''}${o ? '' : `<p class="dim">${t('gNeed')}</p>`}${S.minedErr ? `<p class="bad">${t('gFail')}</p>` : ''}
  ${sum ? `<p>${t('gSes')}: <b class="num">${n1(sum)} SCU</b> <span class="num good">≈ ${n0(worthOf(s.ores))} aUEC</span></p>${mixOf(s.ores)}` : ''}${s && s.adds && s.adds.length ? `<button class="back" data-act="unmined">${t('gUndo')}</button>` : ''}</div>`;
}
async function sendMined(path, body) {
  S.sending = true; S.minedErr = false; draw(true); let ok = false;
  try { const r = await fetch(path, { method: 'POST', body, signal: AbortSignal.timeout(5000) }); ok = r.ok; } catch {}
  S.sending = false; S.minedErr = !ok; if (ok) { await loadHistory(); } draw(true); return ok;
}
function handMore() { // power, what to change, the best gear for this rock
  const v = (C.gd || {})[C.gk] || {}, R = rig(); if (!val(v.m) || v.r === undefined || v.r === '') return '';
  const m = C.ge ? laserMod(R) : 0; C.mass = String(val(v.m)); C.res = String(Math.min(100, Math.round(val(v.r) / (1 + m / 100)))); C.inst = String(val(v.i) || 0); store.set('calc', C);
  return outCrack(true, true, R, true).replace(t('model'), t('model').split('. ')[0] + '.');
}
function handOut() {
  const x = db.mining.rocks[+C.gk], R = rig(); if (!x) return ''; const v = (C.gd || {})[C.gk] || {}, num = k => v[k] === undefined || v[k] === '' ? null : val(v[k]);
  const mass = num('m'), res = num('r'), scu = num('v');
  const lines = rockList().map(l => ({ k: l.k, pct: Math.min(100, val(l.p) || 0), q: val(l.q) || null })).filter(p => p.pct > 0), full = lines.reduce((a, p) => a + p.pct, 0), parts = Object.entries(lines.reduce((a, p) => ({ ...a, [p.k]: (a[p.k] || 0) + p.pct }), {})).map(([k, pct]) => ({ k, pct }));
  if (lines.length && full < 99.5) lines.push({ k: 'inert', pct: 100 - full });
  const known = mass && res !== null;
  return `${known ? '' : `<div class="box">${reach(x.k, R)}<p class="dim">${t('gHint')}</p></div>`}${known || (scu && lines.length) ? rockLive({ mass: mass || 0, res: known ? Math.min(100, res) : null, mod: known && C.ge ? laserMod(R) : null, inst: num('i') || 0, scu, hard: null, title: x.k, lines, parts, hand: true }, R) : ''}`;
}
// switches from the PC app; everything is on when there is no app
const on = k => !(L.on && L.data && L.data.show) || L.data.show[k] !== false;
const fresh = (x, sec) => x && Date.now() / 1000 + (L.skew || 0) - x.at < sec ? x : null;
function liveShip(d) { const v = (d.vehicle || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); return miners().find(s => v.includes(s.name.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''))); }
// the gear on the ship: read from telemetry and from the mining screen, and remembered for each ship
function myRig(d) {
  const ship = liveShip(d); if (!ship) return null;
  const f = (d.fits || {})[d.vehicle] || {}, all = db.gear.lasers.filter(l => l.size === ship.size && (l.n !== 'Hyūn' || ship.fixed === 'Hyūn'));
  const live = all.find(l => (d.gear || []).some(g => g.toLowerCase().includes(l.n.toLowerCase()))), fixed = ship.fixed && all.find(l => l.n.includes(ship.fixed));
  const laser = live || fixed || all.find(l => l.n === f.laser); if (!laser) return { ship, laser: null };
  return { ship, laser, mods: (f.mods || []).map(n => db.gear.modules.find(m => m.n === n)).filter(Boolean).slice(0, laser.slots), gad: null, heads: 1, knownMods: !!f.mods };
}
const gearText = R => `<p class="dim small">${esc([R.laser.n, ...R.mods.map(m => m.n)].join(' + '))}. ${t(R.knownMods ? 'modsSeen' : 'modsNone')}</p>`;
const noGear = R => `<p class="dim">${t(R || !(L.data && L.data.vehicle) ? 'gearNone' : 'notMiner')}</p>`;
const withOut = R => [Calc.build(R.laser, R.mods.filter(m => !m.active), R.gad, R.heads), R.mods.some(m => m.active) ? Calc.build(R.laser, R.mods, R.gad, R.heads) : null];
// before the scan the mass is unknown: say how heavy a rock of this ore the gear can take
function reach(k, R) {
  const o = oreOf(k); if (!o || !R || !R.laser || !o.methods.some(m => methodLabel(m) === t('ship'))) return '';
  const kg = b => b.max * (1 - Math.min(Math.max((o.res || 0) * (1 + b.eff.resistance / 100), 0), .99)) / .2, [p, a] = withOut(R);
  return `<p class="num">${t('upto')} <b class="good">${n0(kg(p))} ${t('kg')}</b>${a ? `, ${t('withact')} <b class="good">${n0(kg(a))} ${t('kg')}</b>` : ''}</p>`;
}
const unitOf = k => t('unit') + (P(k).yield.length || P(k).raw.length ? (P(k).ref.length ? ', ' + t('refined') : ', ' + t('raw')) : '');
const sellLine = k => { const b = best(k); if (!on('price') && !on('sell')) return ''; return b ? `${on('price') ? `<b class="ore num">${n0(b[1])}</b> <span class="dim small">${unitOf(k)}</span><br>` : ''}${on('sell') ? `<span class="dim small">${esc(term(b[0]).n)}, ${esc(term(b[0]).s)}</span>` : ''}` : `<span class="dim">${t('noprice')}</span>`; };
// pictures; the PC app can switch them off
const fx = () => on('fx'), isGem = k => { const o = oreOf(k); return !!o && !o.methods.some(m => methodLabel(m) === t('ship')) && k !== 'ice'; };
const pic = k => fx() ? `<img class="pic" alt="" width="52" height="52" src="${Art.thumb(k, isGem(k))}">` : '';
const placePic = l => fx() ? `<img class="pic" alt="" width="52" height="52" src="${Art.place(l.n || '', l.t)}">` : '';
const hero = (k, parts, laser, cls = '') => fx() ? `<canvas class="hero ${cls}" aria-hidden="true" data-rock="${esc(k)}" data-gem="${isGem(k) ? 1 : 0}" ${parts ? `data-parts="${esc(JSON.stringify(parts))}"` : ''} data-laser="${laser === true ? 1 : 0}" data-scan="${laser === 'scan' ? 1 : 0}"></canvas>` : '';
const rich = k => { const b = best(k); return b && b[1] >= 100000; };
function mixBar(parts) { const rest = Math.max(0, 100 - parts.reduce((a, p) => a + p.pct, 0)); return fx() ? `<div class="mix" aria-hidden="true">${parts.map(p => `<i style="flex:${p.pct};background:${Art.color(p.k)}"></i>`).join('')}<i style="flex:${rest};background:#4a4a47"></i></div>` : ''; }
function radar(l) {
  if (!fx()) return '<i class="radar" aria-hidden="true"></i>';
  const all = new Map(); if (l) for (const g of [...l.g].sort((a, b) => /ship/i.test(b.m || '') - /ship/i.test(a.m || '')).slice(0, 1)) for (const [i, p] of [...g.r].sort((a, b) => (b[1] || 0) - (a[1] || 0))) { const k = db.mining.rocks[i].k; if (oreOf(k) && !all.has(k)) all.set(k, [k, isGem(k), oreName(k), p ? n1(p) + '%' : '', i]); }
  const show = all.size ? [...all.values()].slice(0, 7) : ['quantainium', 'gold', 'lindinium', 'bexalite', 'torite'].map(k => [k, isGem(k), oreName(k), '', db.mining.rocks.findIndex(r => r.k === k)]), now = db.mining.rocks[+C.gk];
  return `<canvas class="scope" aria-hidden="true" data-scope="${esc(JSON.stringify(show))}" data-pick="${C.gk !== '' && C.gk !== undefined && now ? esc(now.k) : ''}"></canvas>`;
}
function gearRow(R) { return on('crack') ? `<div class="box">${R && R.laser ? gearText(R) : noGear(R)}</div>` : ''; }
function contactBox(list) {
  const km = m => m === null ? '' : m >= 1000 ? n1(m / 1000) + ' km' : n0(m) + ' m', top = [...list].sort((a, b) => ((best(b.k) || [])[1] || 0) - ((best(a.k) || [])[1] || 0))[0].k;
  return `<div class="box ahead ${fx() && list.some(o => rich(o.k)) ? 'rich' : ''}">${hero(top, null, 'scan')}<div><p class="dim">${t('onscreen')}</p>${list.map(o => `<button class="row" data-act="ore" data-v="${esc(o.k)}">${list.length > 1 ? pic(o.k) : ''}<span><span class="verdict">${esc(oreName(o.k))}</span>${o.m === null ? '' : `<br><span class="dim num">${km(o.m)}</span>`}</span><span class="end">${sellLine(o.k)}</span></button>`).join('')}</div></div>`;
}
function signalBox(s, R) {
  if (!s.ores.length) return `<div class="box ahead"><div><p class="dim">${t('sigfound')}</p><p class="verdict num">${n0(s.sig)}</p><p>${t('sigNone')}</p></div></div>`;
  return `<div class="box ahead ${fx() && s.ores.some(o => rich(o.k)) ? 'rich' : ''}" aria-live="polite">${s.ores.length === 1 ? hero(s.ores[0].k, null, 'scan') : ''}<div><p class="dim">${t(s.ores.length > 1 ? 'could' : 'ahead')} · ${t('sigfound')} <span class="num">${n0(s.sig)}</span></p>${s.ores.map(o => `<button class="row" data-act="ore" data-v="${esc(o.k)}">${s.ores.length > 1 ? pic(o.k) : ''}<span><span class="verdict">${esc(oreName(o.k))}</span><br><span class="dim">${o.count} ${t('stones')}</span></span><span class="end">${sellLine(o.k)}</span></button>${on('crack') ? reach(o.k, R) : ''}`).join('')}${on('crack') ? (R && R.laser ? gearText(R) : noGear(R)) : ''}</div></div>`;
}
// one line right under the numbers: can this rock be broken with what is on the ship
function quick(r, base, R) {
  const run = m => Calc.breakRock({ mass: r.mass, res: base, inst: r.inst || 0 }, Array(R.heads || 1).fill({ laser: R.laser, modules: m }), R.gad || null).ratio, calm = run(R.mods.filter(m => !m.active)), full = run(R.mods), hard = r.hard === 'impossible' || r.hard === 'extreme', ok = full >= 1 && r.hard !== 'impossible', c = !ok ? 'bad' : full >= 1.1 && !hard ? 'good' : 'ore';
  return `<div class="quick ${c}"><b>${t(c === 'good' ? 'yes' : c === 'ore' ? 'edge' : 'nope')}</b><span>${full >= 1 ? `${t('spare')} ${n0((full - 1) * 100)}%` : `${t('lack')} ${n0(Math.max(1, (1 - full) * 100))}%`}${full !== calm && calm < 1 && full >= 1 ? ` · ${t('withact2')}` : ''}</span></div>`;
}
function rockLive(r, R) {
  C.mass = String(r.mass); const base = r.res === null ? null : r.mod ? Math.min(100, Math.round(r.res / (1 + r.mod / 100))) : r.res; C.res = String(base ?? ''); C.inst = String(r.inst ?? ''); if (r.scu) C.vscu = String(r.scu);
  if (r.parts.length) C.parts = r.parts.map(p => ({ k: p.k, pct: String(p.pct), scu: '' })); store.set('calc', C);
  const lines = r.lines && r.lines.length ? r.lines : r.parts.map(p => ({ ...p, q: null })); let sum = 0;
  const rows = lines.map(p => { const scu = r.scu ? r.scu * p.pct / 100 : 0, amount = scu ? ` · <span class="num">${n1(scu)} SCU</span>` : ''; if (p.k === 'inert') return `<li class="row dim"><span>${t('inert')} <span class="num">${n1(p.pct)}%</span>${amount}</span></li>`; const b = best(p.k), v = scu && b ? scu * b[1] : 0; sum += v; return `<li><button class="row" data-act="ore" data-v="${esc(p.k)}">${pic(p.k)}<span><b>${esc(oreName(p.k))}</b> <span class="num">${n1(p.pct)}%</span>${amount}${probe(p)}${v && on('price') ? `<br><span class="num good">≈ ${n0(v)} aUEC</span>` : ''}</span><span class="end">${sellLine(p.k)}</span></button></li>`; });
  if (r.hand) return `${base !== null && R && R.laser ? quick(r, base, R) : ''}${r.mod ? `<p class="dim small">${t('modNote').replace('#', r.mod).replace('@', base)}</p>` : ''}${rows.length ? `<h2>${t('gHas')}</h2>` : ''}${sum ? facts([[t('value') + ', ' + t('refined') + ' 100%', n0(sum) + ' aUEC']]) : ''}${rows.length ? `<ul class="list">${rows.join('')}</ul>` : ''}`;
  const pretty = fx() && on('numbers'); const nums = on('numbers') ? [[t('mass'), n0(r.mass)], ...(pretty ? [] : [[t('res'), r.res === null ? '?' : n1(r.res) + '%'], [t('inst'), r.inst === null ? '?' : n1(r.inst)]]), ['SCU', r.scu && n1(r.scu)]] : [], cells = [...nums, ...(on('price') && sum ? [[t('value') + ', ' + t('refined') + ' 100%', n0(sum) + ' aUEC']] : [])];
  const main = r.title || (r.parts[0] && r.parts[0].k), tone = { easy: 'good', medium: 'good', hard: 'ore', challenging: 'ore', extreme: 'bad', impossible: 'bad' }[r.hard];
  return `${r.hand ? '' : `<p class="good">${t('scanned')}${main ? `: <b>${esc(oreName(main))}</b>` : ''}</p>`}${lines.length && !r.parts.length ? `<p class="says bad">${t('empty')}</p>` : ''}${r.hard ? `<p class="says ${tone}">${t('gameSays')}: <b>${r.hard.toUpperCase()}</b></p>` : ''}<div class="${fx() && main && !r.hand ? 'stage' : ''} ${fx() && r.parts.some(p => rich(p.k)) ? 'rich' : ''}">${main && !r.hand ? hero(main, r.parts, !!(L.data && L.data.mining)) : ''}<div>${pretty ? `<div class="gauges">${Art.gauge(t('res'), r.res === null ? '?' : n1(r.res) + '%', (r.res || 0) / 100, r.res > 60 ? 'bad' : r.res > 30 ? 'ore' : 'good')}${Art.gauge(t('inst'), r.inst === null ? '?' : n0(r.inst), (r.inst || 0) / 1000, r.inst > 600 ? 'bad' : r.inst > 300 ? 'ore' : 'good')}</div>` : ''}${r.mod ? `<p class="dim small">${t('modNote').replace('#', r.mod).replace('@', base)}</p>` : ''}${cells.length ? facts(cells) : ''}${on('inside') && r.parts.length ? mixBar(r.parts) : ''}</div></div>
  ${on('crack') && base !== null && R && R.laser ? quick(r, base, R) : ''}${rows.length && on('inside') ? `<h2>${t('inside')}</h2><ul class="list">${rows.join('')}</ul>` : ''}${on('crack') ? `<h2>${t('yourgear')}${R ? ': ' + esc(R.ship.name) : ''}</h2>${R && R.laser ? gearText(R) : noGear(R)}` : ''}${r.res === null ? `<p class="dim">${t('noRes')}</p>` : (on('crack') && R && R.laser) || on('advice') ? outCrack(on('crack') && !!(R && R.laser), on('advice'), R && R.laser ? R : rig(), true) : ''}`;
}
const rawOnly = k => (ranked(P(k).raw)[0] || [])[1] || 0, rawPrice = k => { const p = P(k); return rawOnly(k) || refOf(k) * (p.yield.length ? .45 : 1); }; // nobody buys it raw: count what is left after refining
const sumOf = o => Object.values(o).reduce((a, b) => a + b, 0), worthOf = o => Object.entries(o).reduce((a, [k, v]) => a + v * rawPrice(k), 0);
const span = s => { const m = Math.max(0, Math.round(s / 60)), h = Math.floor(m / 60); return (h ? h + ' ' + t('hr') + ' ' : '') + m % 60 + ' ' + t('mnt'); };
const mixOf = o => { const e = Object.entries(o).sort((a, b) => b[1] - a[1]), all = sumOf(o) || 1; return `<div class="mix">${e.map(([k, v]) => `<i style="width:${v / all * 100}%;background:${Art.color(k)}"></i>`).join('')}</div>`; };
const oreRows = o => `<ul class="list">${Object.entries(o).sort((a, b) => b[1] - a[1]).map(([k, v]) => `<li><button class="row" data-act="ore" data-v="${esc(k)}">${pic(k)}<span><b>${esc(oreName(k))}</b><br><span class="dim small num">≈ ${n0(v * rawPrice(k))} aUEC</span></span><span class="end num"><b class="ore big">${v.toLocaleString(lang === 'uk' ? 'uk-UA' : 'en-US')}</b> <span class="dim">SCU</span></span></button></li>`).join('')}</ul>`;
function vHistory() {
  if (!local()) return `<h1>${t('history')}</h1><p class="dim">${t('needPC')}</p>`;
  const all = (L.history && L.history.sessions) || [], nowS = Date.now() / 1000 + (L.skew || 0), last = all[all.length - 1], cur = last && nowS - last.end < (L.history.gap || 90) + 30 ? last : null, past = all.filter(s => s !== cur && sumOf(s.ores)).reverse();
  const total = {}; for (const s of all) for (const [k, v] of Object.entries(s.ores)) total[k] = Math.round(((total[k] || 0) + v) * 100) / 100;
  const long = cur ? cur.end - cur.start : 0, w = cur ? worthOf(cur.ores) : 0, date = x => new Date(x * 1000).toLocaleString(lang === 'uk' ? 'uk-UA' : 'en-US', { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' });
  const view = cur && S.hist === 'now' ? 'now' : 'all', played = all.reduce((a, x) => a + (sumOf(x.ores) ? x.end - x.start : 0), 0), tabs = cur ? chips([['all', t('hAll')], ['now', t('nowSes')]], view, 'hist') : '';
  if (view === 'now') return `<h1>${t('history')}</h1>${tabs}${sumOf(cur.ores) ? `${facts([[t('mined'), n1(sumOf(cur.ores)) + ' SCU'], [t('worthRaw'), n0(w)], [t('perH'), long > 600 ? n0(w / long * 3600) : null], [t('playT'), span(long)]])}${mixOf(cur.ores)}${oreRows(cur.ores)}` : `<div class="box"><p>${t('noMined')}</p></div>`}<p class="dim small">${t('sesNote')}</p>`;
  const list = all.filter(x => sumOf(x.ores)).reverse();
  return `<h1>${t('history')}</h1>${tabs}${sumOf(total) ? `${facts([[t('mined'), n1(sumOf(total)) + ' SCU'], [t('worthRaw'), n0(worthOf(total))], [t('hCount'), n0(list.length)], [t('playT'), span(played)]])}${mixOf(total)}${oreRows(total)}` : `<div class="box"><p>${t('noMined')}</p></div>`}
  ${list.length ? `<h2>${t('hBy')}</h2>${list.slice(0, S.all.ses ? 300 : 8).map(x => `<details class="ses"><summary><span><b>${date(x.start)}</b>${x === cur ? ` <span class="probe">${t('nowSes')}</span>` : ''}<br><span class="dim small">${span(x.end - x.start)}</span></span><span class="end num"><b class="ore">${n1(sumOf(x.ores))} SCU</b><br><span class="dim small">≈ ${n0(worthOf(x.ores))} aUEC</span></span></summary><div>${mixOf(x.ores)}${oreRows(x.ores)}</div></details>`).join('')}${list.length > 8 && !S.all.ses ? `<button class="back" data-act="more" data-v="ses">${t('more')} (${list.length - 8})</button>` : ''}` : ''}<p class="dim small">${t('sesNote')}</p>`;
}
const refOf = k => (ranked(P(k).ref)[0] || [])[1] || 0;
function vRefinery() {
  const all = (L.history && L.history.sessions) || [], last = all[all.length - 1], cur = local() && last && Date.now() / 1000 + (L.skew || 0) - last.end < 120 ? last.ores : {}, live0 = {}; for (const l of (L.data && on('eyes') && L.data.hold && L.data.hold.lines) || []) if (l.k !== 'inert') live0[l.k] = (live0[l.k] || 0) + l.scu; const hold = Object.keys(live0).length ? live0 : (local() && on('eyes') && L.history && L.history.hold) || {};
  const can = o => Object.fromEntries(Object.entries(o).filter(([k]) => P(k).yield.length || P(k).ref.length)), sets = { ses: can(cur), hold: can(hold), try: { [C.rk || 'quantainium']: Math.max(0, val(C.rscu)) || 32 } };
  const src = S.rsrc && sumOf(sets[S.rsrc]) ? S.rsrc : sumOf(sets.hold) ? 'hold' : sumOf(sets.ses) ? 'ses' : 'try', load = sets[src], scu = sumOf(load);
  const ms = db.prices.methods.filter(m => m.est), M = ms.find(m => m.n === store.get('rmethod', '')) || ms.find(m => /ferron/i.test(m.n)) || ms[0], base = M ? M.est[0] / 100 : .5;
  const time = x => { const m = Math.round(x), d = Math.floor(m / 1440), h = Math.floor(m % 1440 / 60); return (d ? d + ' ' + t('dy') + ' ' : '') + (h ? h + ' ' + t('hr') + ' ' : '') + (d ? '' : m % 60 + ' ' + t('mnt')); };
  const ids = [...new Set(Object.keys(load).flatMap(k => P(k).yield.map(y => y[0])))].filter(i => db.prices.terminals[i]), sysAll = [...new Set(ids.map(i => term(i).s))].filter(Boolean).sort();
  const at = i => { let out = 0, sum = 0; for (const [k, v] of Object.entries(load)) { const b = (P(k).yield.find(y => y[0] === i) || [0, 0])[1], x = v * base * (1 + b / 100); out += x; sum += x * refOf(k); } return { i, out, sum, b: (out / (scu * base) - 1) * 100 }; };
  const places = ids.map(at).sort((a, b) => b.sum - a.sum || b.out - a.out), seen = new Set(), list = places.filter(p => { const x = term(p.i), id = x.l || x.n; if (seen.has(id) || (S.rsys && x.s !== S.rsys)) return false; seen.add(id); return true; }), top = list[0] || at(0);
  return `<h1>Refinery</h1>${chips([['ses', t('rSes')], ['hold', t('rHold')], ['try', t('rOwn')]].filter(([k]) => sumOf(sets[k])), src, 'rsrc')}
  ${src === 'try' ? `<div class="form"><label>${t('ore')}<select data-c="rk">${db.mining.ores.filter(o => P(o.k).yield.length).map(o => [o.k, o.name]).sort((a, b) => a[1].localeCompare(b[1])).map(([k, n]) => `<option value="${esc(k)}" ${k === (C.rk || 'quantainium') ? 'selected' : ''}>${esc(n)}</option>`).join('')}</select></label><label>${t('scu')}<input data-c="rscu" inputmode="decimal" value="${esc(C.rscu)}"></label></div>` : ''}${mixOf(load)}<div class="loads">${Object.entries(load).sort((a, b) => b[1] - a[1]).map(([k, v]) => `<button data-act="ore" data-v="${esc(k)}">${pic(k)}<span><b>${esc(oreName(k))}</b><br><span class="num dim">${n1(v)} SCU</span></span></button>`).join('')}</div>
  ${facts([[t('rOut'), n1(top.out) + ' SCU'], [t('rRev'), `<span class="ore">${n0(top.sum)}</span>`], M ? [t('rTime'), '≈ ' + time(scu * M.est[1])] : ['', null], M ? [t('rFee'), '≈ ' + n0(scu * M.est[2])] : ['', null], [t('rRaw'), n0(Object.entries(load).reduce((a, [k, v]) => a + v * rawOnly(k), 0))]])}
  <h2>${t('rMethod')}</h2><div class="methods">${ms.map(m => `<button data-act="rmethod" data-v="${esc(m.n)}" aria-pressed="${m === M}"><b>${esc(m.n)}</b><span class="num"><i>${n0(m.est[0])}%</i> ${time(scu * m.est[1])}</span><span class="dim small num">≈ ${n0(scu * m.est[2])} aUEC</span></button>`).join('')}</div>
  <h2>${t('rWhere')}</h2>${chips([['', t('all')], ...sysAll.map(x => [x, x])], S.rsys || '', 'rsys')}${listMore('rplaces', list.map((p, n) => `<li class="row ${n ? '' : 'first'}"><span><b>${esc(term(p.i).n)}</b><br><span class="dim small">${esc([term(p.i).p, term(p.i).s].filter(Boolean).join(', '))}</span></span><span class="end num"><b class="${p.b >= .05 ? 'good' : p.b <= -.05 ? 'bad' : ''} big">${sign(p.b)}</b><br><span class="dim small">${n1(p.out)} SCU · ${n0(p.sum)}</span></span></li>`), 6)}
  <h2>${t('rThen')}</h2><ul class="list">${Object.keys(load).map(k => { const b = ranked(P(k).ref)[0]; return `<li><button class="row" data-act="ore" data-v="${esc(k)}">${pic(k)}<span><b>${esc(oreName(k))}</b><br><span class="dim small">${b ? esc(term(b[0]).n + ', ' + term(b[0]).s) : t('noprice')}</span></span><span class="end num"><b class="ore">${b ? n0(b[1]) : ''}</b><br><span class="dim small">${b ? t('perscu') : ''}</span></span></button></li>`; }).join('')}</ul><p class="dim small">${t('rNote')}</p>`;
}
// Quantainium in the hold: the countdown stays on top of every section
function fuse() {
  const e = $('#fuse'), v = L.on && L.data && L.data.volatile; e.hidden = !v; if (!v) return;
  const left = Math.max(0, Math.round(v.until - Date.now() / 1000 - (L.skew || 0))); e.className = left < 300 ? 'hot' : '';
  e.innerHTML = left ? `<b class="num">${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}</b><span><b>${esc(oreName(v.k))}</b> ${t('fuseT')}<br><span class="small">${t(v.exact ? 'fuseG' : 'fuseE')}</span></span>` : `<b>0:00</b><span><b>${t('fuse0')}</b></span>`;
}
setInterval(fuse, 500);
async function loadHistory() { try { const r = await fetch('/history.json', { cache: 'no-store' }); if (!r.ok) throw 0; L.history = await r.json(); if (((S.tab === 'live' && !document.activeElement?.matches?.('input,select')) || S.tab === 'refinery' || S.tab === 'history') && !document.querySelector('.ses[open]')) draw(true); } catch { L.mined = undefined; } }
const probe = p => `${p.f ? ` <span class="form-of">${p.f}</span>` : ''}${p.q ? ` <span class="probe num">${t('quality')} ${p.q}</span>` : ''}`;
function holdBox(d) {
  const h = d.hold; if (!h || !h.lines) return '';
  let got = 0, money = 0; for (const l of h.lines) { got += l.scu; if (l.k !== 'inert') money += l.scu * rawPrice(l.k); }
  const miss = h.total - got, f = x => x.toLocaleString(lang === 'uk' ? 'uk-UA' : 'en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  return `<h2>${t('inHold')}: <span class="num">${f(h.total)}${h.cap ? ' / ' + f(h.cap) : ''} SCU</span>${money ? ` <span class="num good small">≈ ${n0(money)} aUEC</span>` : ''}</h2>${h.cap ? `<div class="meter big"><i style="width:${Math.min(100, h.total / h.cap * 100)}%;background:var(--key)"></i></div>` : ''}<ul class="list tight">${h.lines.map(l => l.k === 'inert' ? `<li class="row dim"><span>${t('inert')}</span><b class="end num">${f(l.scu)} SCU</b></li>` : `<li><button class="row" data-act="ore" data-v="${esc(l.k)}">${pic(l.k)}<span><b>${esc(oreName(l.k))}</b>${probe(l)}<br><span class="dim small num">≈ ${n0(l.scu * rawPrice(l.k))} aUEC</span></span><b class="end num ore big">${f(l.scu)} SCU</b></button></li>`).join('')}${miss > .3 ? `<li class="row dim"><span>${t('leftOut')}</span><span class="end num">${f(miss)} SCU</span></li>` : ''}</ul>`;
}
function snapBox(d) {
  if (!local() || d.check === undefined) return ''; const c = d.check;
  const e = d.eyes || '', see = /^error/.test(e) ? `<p class="bad small">${esc(e)}</p>` : e === 'ok' && d.read ? `<p class="dim small">${t('eyesSee')} ${esc(d.read.size)}, ${t('eyesWords')}: ${n0(d.read.n)}. ${esc(d.read.some.join(' · '))}</p>` : `<p class="dim small">${t(e === 'off' ? 'eyesOff' : 'eyesBack')}${d.front ? ` (${esc(d.front)})` : ''}</p>`;
  return `<div class="box snap">${see}<p><button class="btn" data-act="snap">${t(c === 'now' || c === 'wait' ? 'snapWait' : 'snap')}</button></p>${(c === 'done' && Date.now() - (L.snap || 0) < 60000) || ['sending', 'sent', 'notsent'].includes(c) ? `<p class="${c === 'notsent' ? 'bad' : c === 'sent' ? 'good' : ''}">${c === 'done' ? t('snapDone') : c === 'sending' ? t('sending') : c === 'sent' ? t('sentOk') : t('sentNo') + ': ' + esc(d.why || '')}</p>${c === 'done' || c === 'notsent' ? `<img alt="" src="check.jpg?${L.snap || 0}">` : ''}` : `<p class="dim small">${t(c === 'fail' ? 'snapFail' : 'snapWhy')}</p>`}</div>`;
}
function vLive() {
  const d = L.data; if (!L.on) return `${belt(null, null)}<h1>${t('connect')}</h1><p>${t('liveintro')}</p><p><button class="btn main" data-act="connect">${t('connect')}</button></p>${repo() ? `<p><a class="ore" href="${repo()}/releases/download/helper/StarMiner.zip">${t('get')}</a></p>` : ''}`;
  const stop = local() ? '' : `<button class="back" data-act="disconnect">${t('stop')}</button>`;
  if (!d) return `${belt(null, null)}<p>${t('off')}</p>${stop}`;
  const rock = d.rock && fresh({ ...d.rock, at: d.rock.seen || d.rock.at }, 600) && d.rock, rockSeen = rock && (rock.seen || rock.at), other = rock && Math.max((d.signal || {}).seen || 0, ...(d.contacts || []).map(c => c.at || 0)) > rockSeen + 1, rockNow = rock && fresh({ at: rockSeen }, other ? 3 : 90), sig0 = on('signal') && d.signal && fresh({ ...d.signal, at: d.signal.seen || d.signal.at }, 60) && d.signal, sig = sig0 && !(d.contacts || []).some(c => oreOf(c.k) && (c.at || 0) > (sig0.seen || sig0.at) + 2) ? sig0 : null, l = liveLoc(d), eyesErr = /^error/.test(d.eyes || '');
  if (!d.connected && !rock && !sig && !(d.contacts || []).length && (d.show && d.show.scan)) return `<p>${t(d.note === 'OFF' ? 'notel' : /UNAUTH|EXHAUSTED/.test(d.note) ? 'auth' : 'waiting')}</p>${eyesErr ? `<p class="bad">${t('eyeserr')}</p>` : ''}${stop}`;
  const R = myRig(d), scan = !!(d.show && d.show.scan);
  const seen = on('signal') ? (d.contacts || []).filter(c => oreOf(c.k)) : [], newer = rockNow || (rock && !sig && !seen.length);
  return `${on('where') ? `<div class="status">${d.connected ? `<span><i class="dot ok"></i><b>${esc([...(d.location || []), ...(d.place && !(d.location || []).includes(d.place) ? [d.place] : [])].join(' › ') || '–')}</b></span>${d.vehicle ? `<span>${esc(d.vehicle)}</span>` : ''}<span class="${d.mining ? 'lit' : 'dim'}">${t(d.mining ? 'minon' : 'minoff')}</span>` : `<span class="dim">${t('notel')}</span>`}</div>` : ''}
  ${eyesErr ? `<p class="bad">${t('eyeserr')}</p>` : ''}${newer && !rockNow ? `<p class="dim">${t('lastRock')}</p>` : ''}${!scan ? (syncRig(d), pickBox(d, l) + handBox(d)) : newer ? rockLive(rock, R) : sig ? signalBox(sig, R) : seen.length ? contactBox(seen) + gearRow(R) : `<div class="box seek">${radar(l)}<div><h2>${t('seekH')}</h2><p class="dim">${t('nolive')}</p></div></div>`}${scan || (d.show && d.show.eyes) ? holdBox(d) : ''}${newer || !scan ? '' : snapBox(d)}${!scan || newer || !on('near') || d.mining ? '' : l ? (l.whole ? `<p class="dim">${t('wholeSys')} ${esc(l.n)}:</p>` : '') + locDetail(l) : `<p class="dim">${t('noloc')}</p>`}${scan && newer ? snapBox(d) : ''}${stop}`;
}
function vMenu() {
  const s = db ? db.sources : {}, line = (k, label) => s[k] ? `<p>${label} <b>${esc(s[k].version || '?')}</b>${s[k].at ? `, ${new Date(s[k].at).toLocaleString(lang === 'uk' ? 'uk-UA' : 'en-US')}` : ''}${s[k].ok ? '' : `<br><span class="bad">${t('srcold')}</span>`}</p>` : '';
  return `<button class="back" data-act="back">${t('back')}</button><h1>${t('settings')}</h1><p><button class="btn main" data-act="share">${t('sharebtn')}</button></p><p><button class="btn" data-act="install">${t('install')}</button></p>${support ? `<p><a class="btn link" target="_blank" rel="noopener" href="${esc(support)}">♥ ${t('support')}</a></p>` : ''}<p class="dim small">${t('autolock')}</p>${installHelp ? `<p>${t('installhelp')}</p>` : ''}${message ? `<p class="good" role="status">${esc(message)}</p>` : ''}
  <h2>${t('sources')}</h2><p>${t('auto')}</p>${line('prices', lang === 'uk' ? 'Ціни: версія гри' : 'Prices: game version')}${line('mining', t('datafrom'))}${line('gear', t('gearfrom'))}${repo() ? `<p><a class="ore" href="${repo()}/actions/workflows/update.yml">${t('force')}</a></p>` : ''}<p class="dim small">${t('credits')}</p><p class="dim small">© 2026 Serganiuk. ${t('rights')}</p>`;
}
const ready = () => db && db.prices && db.mining && db.gear;
function draw(keep) {
  if (TABS.includes(S.tab) && S.tab !== 'live' && !on(S.tab)) Object.assign(S, { tab: 'live', ore: null, loc: null });
  document.documentElement.lang = lang; document.body.classList.toggle('stars', !db || fx()); const act = document.activeElement, id = act && (act.id || act.dataset?.c), y = scrollY;
  $('#tabs').innerHTML = TABS.filter(x => x === 'live' || on(x)).map(x => `<button data-act="tab" data-v="${x}" ${S.tab === x ? 'aria-current="page"' : ''}>${icon(x)}<span>${t(x)}</span></button>`).join('');
  $('#lang').textContent = lang === 'uk' ? 'EN' : 'УКР'; $('#refresh').textContent = '↻'; $('#refresh').setAttribute('aria-label', t('refresh')); $('#awake').textContent = '☀'; $('#awake').setAttribute('aria-label', t('awake')); $('#awake').title = t('awake'); $('#awake').setAttribute('aria-pressed', Awake.on ? 'true' : 'false'); $('#menu').textContent = '☰'; $('#menu').setAttribute('aria-label', t('settings'));
  $('#fresh').textContent = db && db.updated ? `${t('updated')} ${new Date(db.updated).toLocaleString(lang === 'uk' ? 'uk-UA' : 'en-US', { day:'numeric', month:'short', hour:'2-digit', minute:'2-digit' })}${db.game ? `, ${t('patch')} ${db.game}` : ''}` : '';
  const kept = new Map([...document.querySelectorAll('#view canvas')].map(c => [c.className + c.dataset.rock + c.dataset.gem + (c.dataset.parts || '') + (c.dataset.scope || ''), c]));
  $('#view').innerHTML = S.tab === 'menu' ? vMenu() : !ready() ? `<p>${t(loadErr ? 'loaderr' : 'nodata')}</p>` : { rocks: vRocks, places: vPlaces, calc: vCalc, gear: vGear, live: vLive, refinery: vRefinery, history: vHistory }[S.tab]();
  document.querySelectorAll('#view canvas').forEach(c => { const o = kept.get(c.className + c.dataset.rock + c.dataset.gem + (c.dataset.parts || '') + (c.dataset.scope || '')); if (o) { Object.assign(o.dataset, { ...c.dataset }); c.replaceWith(o); } }); // moving pictures go on without a blink
  if (keep) { scrollTo(0, y); if (id) { const e = document.getElementById(id) || document.querySelector(`[data-c="${id}"]`); if (e) e.focus(); } } else scrollTo(0, 0);
}
function push() { history.pushState({ ...S, all: {} }, ''); }
function go(o) { Object.assign(S, o); push(); draw(); }
function setC(path, v) { const p = path.split('.'); let o = C; while (p.length > 1) o = o[p.shift()]; o[p[0]] = v; if (/^(laser|mods|gad|ship)/.test(path)) { if (path === 'ship') { const f = (C.fits || {})[v]; if (f) { C.laser = f.laser; C.mods = [...f.mods]; C.gad = f.gad; } } else keepFit(); } store.set('calc', C); }
async function load() { try { const r = await fetch('data/db.json', { cache: 'no-cache' }); if (!r.ok) throw 0; db = await r.json(); loadErr = false; } catch { loadErr = !db; } draw(true); }
// a new rock arrives: cards slide in, bars fill, numbers count up
function animate() {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const v = $('#view'); v.classList.remove('arrive'); void v.offsetWidth; v.classList.add('arrive'); setTimeout(() => v.classList.remove('arrive'), 1200);
  v.querySelectorAll('.facts b').forEach(b => { const end = b.textContent, m = end.match(/^([\d\s\u00a0\u202f,.]+)(.*)$/); if (!m) return; const x = val(lang === 'en' ? m[1].replace(/,/g, '') : m[1]), dec = x % 1 ? n1 : n0, t0 = performance.now();
    (function step(now) { const p = Math.min(1, (now - t0) / 700); if (!b.isConnected) return; b.textContent = p < 1 ? dec(x * (1 - (1 - p) ** 3)) + m[2] : end; if (p < 1) requestAnimationFrame(step); })(t0); });
}
const near = d => (d.contacts || []).map(c => c.k + (c.m === null ? '' : c.m >= 1000 ? Math.round(c.m / 100) : Math.round(c.m / 10)));
async function poll() {
  clearTimeout(L.timer); if (!L.on) return; const before = JSON.stringify(L.data);
  try { const r = await fetch(local() ? '/live' : 'http://127.0.0.1:8787/live', { signal: AbortSignal.timeout(3000), cache: 'no-store' }); if (!r.ok) throw 0; L.data = await r.json(); L.seen = Date.now(); if (L.data.now) L.skew = L.data.now - Date.now() / 1000; }
  catch { if (Date.now() - (L.seen || 0) > 8000) L.data = null; } // one lost Wi-Fi packet changes nothing on the screen
  if (L.data && L.data.lang && L.data.lang !== L.lang) { L.lang = lang = L.data.lang; store.set('lang', lang); draw(true); }
  const show = JSON.stringify(L.data && L.data.show); if (show !== L.show) { L.show = show; draw(true); }
  if (L.data && L.data.build !== undefined) { if (L.build !== undefined && L.build !== L.data.build && local()) return location.reload(); L.build = L.data.build; } // the program was updated: take the new page too
  if (L.data && ['done', 'sending', 'sent'].includes(L.data.check) && !['done', 'sending', 'sent'].includes(L.check)) L.snap = Date.now(); L.check = L.data && L.data.check;
  if (local() && L.data && (L.mined !== L.data.mined || (S.tab === 'history' && Date.now() - (L.histAt || 0) > 30000))) { L.mined = L.data.mined; L.histAt = Date.now(); loadHistory(); }
  const d = L.data, m = !!(d && d.mining), typing = document.activeElement && document.activeElement.matches('input,select');
  const news = d ? [fresh(d.signal, 120) && 's' + d.signal.at, d.rock && fresh({ at: d.rock.seen || d.rock.at }, 20) && 'r' + d.rock.mass, ...(on('signal') ? (d.contacts || []).map(c => 'c-' + c.k) : [])].filter(Boolean).join() : '';
  const wake = on('auto') && ready() && !typing && ((m && !L.wasMining) || (news && news !== L.news && news.split(',').some(x => !(L.news || '').includes(x))));
  if (wake && S.tab !== 'live') go({ tab: 'live', ore: null, loc: null });
  else if (S.tab === 'live' && !typing) { const strip = o => JSON.stringify(o, (k, v) => k === 'seen' || k === 'at' || k === 'took' ? 0 : k === 'eyes' && v !== 'ok' && !/^error/.test(v) ? 'x' : v), a = d && strip({ ...d, at: 0, now: 0, mined: 0, read: 0, volatile: 0, contacts: near(d) }), b = before !== 'null' && strip({ ...JSON.parse(before), at: 0, now: 0, mined: 0, read: 0, volatile: 0, contacts: near(JSON.parse(before)) }); if (a !== b || news !== L.news) draw(!wake); }
  if (news && news !== L.news && S.tab === 'live') animate();
  L.news = news;
  L.wasMining = m; L.timer = setTimeout(poll, L.seen && Date.now() - L.seen > 1500 ? 250 : 250);
}
const ACT = { tab: v => go({ tab: v, ore: null, loc: null }), ore: v => go({ tab: 'rocks', ore: v }), loc: v => go({ tab: 'places', loc: v }), back: () => history.state && history.state.root ? go({ tab: 'rocks', ore: null, loc: null }) : history.back(),
  more: v => { S.all[v] = 1; draw(true); }, method: v => { S.method = v; draw(true); }, rsrc: v => { S.rsrc = v; draw(true); }, rsys: v => { S.rsys = v; draw(true); }, rmethod: v => { store.set('rmethod', v); draw(true); }, sys: v => { S.sys = v; draw(true); }, ct: v => { S.ct = v; draw(true); }, gear: v => { S.gear = v; draw(true); },
  calcore: v => { const o = oreOf(v); C.res = o.res === null ? '' : String(Math.max(0, Math.round(o.res * 100))); C.inst = String(o.inst ?? ''); C.parts = [{ k: v, pct: '', scu: '' }]; C.rk = v; store.set('calc', C); go({ tab: 'calc', ct: 'crack', ore: null }); },
  apply: v => { const z = recs[v]; C.laser = z.laser.n; C.mods = [0, 1, 2].map(i => z.mods[i] ? z.mods[i].n : ''); C.gad = z.gad ? z.gad.n : ''; store.set('calc', C); draw(true); }, addbuild: () => { const r = rig(), b = { ship: r.ship.name, heads: r.heads, laser: r.laser.n, mods: r.mods.map(m => m.n), gad: r.gad ? r.gad.n : '' }, l = store.get('builds', []).filter(x => JSON.stringify(x) !== JSON.stringify(b)); store.set('builds', [...l, b].slice(-4)); draw(true); },
  delbuild: v => { store.set('builds', store.get('builds', []).filter((_, i) => i !== +v)); draw(true); }, mygear: () => { store.set('gearsig', ''); draw(true); }, addpart: () => { C.parts.push({ k: '', pct: '', scu: '' }); draw(true); },
  hist: v => { S.hist = v; draw(true); }, mined: async () => { const o = handOres(), sign = handSign(); if (!o || S.sending) return; if (!C.gid || C.gidFor !== sign) { C.gid = Date.now().toString(36) + Math.random().toString(36).slice(2, 8); C.gidFor = sign; store.set('calc', C); } if (await sendMined('/mined', JSON.stringify({ id: C.gid, ores: o }))) { setC('gdone', sign); draw(true); } },
  unmined: async () => { if (!S.sending && await sendMined('/undo', '')) { setC('gdone', ''); setC('gidFor', ''); draw(true); } },
  lnadd: () => { const L = rockList(), x = db.mining.rocks[+C.gk]; if (L.length < 10) L.push({ k: x.k, p: '', q: '' }); store.set('calc', C); draw(true); const e = document.querySelectorAll('.ln select'); if (e.length) e[e.length - 1].focus({ preventScroll: true }); }, lndel: v => { rockList().splice(+v, 1); store.set('calc', C); draw(true); },
  gpick: v => { setC('gk', v); draw(true); const h = document.querySelector('.hand'); if (h) h.scrollIntoView({ block: 'start', behavior: 'smooth' }); }, geff: () => { setC('ge', !C.ge); draw(true); }, gclear: () => { if (C.gd) C.gd[C.gk] = {}; C.gdone = ''; C.gidFor = ''; store.set('calc', C); draw(true); },
  snap: async () => { try { await fetch('/check', { method: 'POST' }); } catch {} poll(); }, connect: () => { L.on = true; store.set('live', true); draw(); poll(); }, disconnect: () => { L.on = false; L.data = null; store.set('live', false); draw(); },
  share: async () => { const url = (L.data && L.data.site) || location.origin + location.pathname; try { if (navigator.share) await navigator.share({ title: 'Star Miner', url }); else { await navigator.clipboard.writeText(url); message = t('copied'); draw(true); } } catch (e) { if (e.name !== 'AbortError') { message = url; draw(true); } } },
  install: () => { if (installEvt) { installEvt.prompt(); installEvt = null; } else { installHelp = true; draw(true); } } };
document.addEventListener('click', e => { const b = e.target.closest('[data-act]'); if (b) ACT[b.dataset.act](b.dataset.v); });
document.addEventListener('click', e => { const c = e.target.closest('.belt canvas'); if (!c) return; const k = Art.rockAt(c, e.clientX, e.clientY), x = k && JSON.parse(c.dataset.scope).find(o => o[0] === k); if (x && x[4] >= 0) ACT.gpick(String(x[4])); });
document.addEventListener('input', e => {
  const x = e.target; if (x.id === 'q') { S.q = x.value; $('#res').innerHTML = rockResults(); } else if (x.id === 'locq') { S.locq = x.value; $('#res').innerHTML = placeResults(); }
  else if (x.dataset.c && x.tagName === 'INPUT') { setC(x.dataset.c, x.value); if ($('#gout') && /^g/.test(x.dataset.c)) { clearTimeout(S.deb); S.deb = setTimeout(() => { if ($('#gout')) { $('#gout').innerHTML = handOut(); syncRows(); if ($('#gmore')) $('#gmore').innerHTML = handMore(); if ($('#gdone')) $('#gdone').innerHTML = doneBox(); } }, 120); return; } const o = $('#out'); if (o) { clearTimeout(S.deb); S.deb = setTimeout(() => { if ($('#out')) $('#out').innerHTML = ({ crack: outCrack, worth: outWorth, refine: outRefine, trip: outTrip }[S.ct] || (() => ''))(); }, 150); } }
});
document.addEventListener('change', e => { const x = e.target; if (x.id === 'locore') { S.locore = x.value; draw(true); } else if (x.dataset.c && (x.tagName === 'SELECT' || S.tab === 'refinery')) { setC(x.dataset.c, x.value); draw(true); } });
// one touch is needed before a browser lets the clip run: ask for it plainly, on tablets and phones
const touchy = navigator.maxTouchPoints > 0 && !matchMedia('(hover: hover) and (pointer: fine)').matches;
const askWake = () => { const b = $('#tapwake'); b.textContent = t('tapWake'); b.hidden = !touchy || S.tab !== 'live' || Awake.on; };
window.onAwake = askWake; setInterval(askWake, 1000); $('#tapwake').onclick = () => { Awake.want = true; };
$('#lang').onclick = () => { lang = lang === 'uk' ? 'en' : 'uk'; store.set('lang', lang); draw(true); }; $('#refresh').onclick = load; $('#awake').onclick = () => { if (Awake.on) { Awake.want = false; } else Awake.want = true; };
document.addEventListener('visibilitychange', () => { if (!document.hidden) { L.seen = Date.now(); poll(); } }); $('#menu').onclick = () => { message = ''; go({ tab: 'menu' }); };
addEventListener('popstate', e => { if (e.state) { const { deb, ...s } = e.state; Object.assign(S, s); draw(); } }); addEventListener('beforeinstallprompt', e => { e.preventDefault(); installEvt = e; });
if (local()) { L.on = true; S.tab = 'live'; }
history.replaceState({ ...S, root: true }, ''); draw(); load().then(poll); setInterval(load, 30 * 60e3);
if ('serviceWorker' in navigator && isSecureContext) navigator.serviceWorker.register('sw.js').catch(() => {});

/**
 * Приём заявок с сайта Technivex в Google Таблицу.
 *
 * Установка (один раз):
 * 1. Создайте таблицу → Расширения → Apps Script → вставьте этот файл целиком.
 * 2. Ниже в TOKEN впишите любой длинный секрет (тот же пойдёт в .env сайта как LEADS_SHEET_TOKEN).
 * 3. «Начать развертывание» → «Новое развертывание» → тип «Веб-приложение»:
 *    «Запуск от имени» = я, «У кого есть доступ» = все. Разрешите доступ.
 * 4. Скопируйте адрес веб-приложения (…/exec) в .env сайта как LEADS_SHEET_URL.
 * Каждая заявка станет строкой на листе «Заявки»; колонку «Статус» менеджер ведёт сам.
 */
const TOKEN = 'ЗАМЕНИТЕ-НА-СВОЙ-СЕКРЕТ';
const SHEET = 'Заявки';
const STATUSES = ['Новая', 'В работе', 'КП отправлено', 'Закрыта', 'Спам'];
const WIDE = {'Параметры': 320, 'Сообщение': 360, 'Ссылка в админке': 200, 'Откуда': 190, 'Тема': 200};

function doPost(e) {
  const data = JSON.parse(e.postData.contents);
  if (data.token !== TOKEN) return reply({ok: false, error: 'token'});
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);  // две заявки одновременно не перепишут одну строку
  try {
    const sheet = prepare(Object.keys(data.row));
    const head = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
    const row = head.map(h => h === 'Статус' ? 'Новая' : (data.row[h] ?? ''));
    sheet.appendRow(row);
    const r = sheet.getLastRow();
    sheet.getRange(r, 1, 1, head.length).setVerticalAlignment('top').setWrap(true);
    if (r % 2 === 0) sheet.getRange(r, 1, 1, head.length).setBackground('#f5f8fb');
    return reply({ok: true, row: r});
  } finally {
    lock.releaseLock();
  }
}

// Лист с шапкой: создаётся при первой заявке, новые поля сайта дописываются колонками справа
function prepare(keys) {
  const book = SpreadsheetApp.getActive();
  let sheet = book.getSheetByName(SHEET);
  if (!sheet) {
    sheet = book.insertSheet(SHEET, 0);
    const head = ['Статус', ...keys];
    sheet.getRange(1, 1, 1, head.length).setValues([head])
      .setFontWeight('bold').setBackground('#132c45').setFontColor('#ffffff').setVerticalAlignment('middle');
    sheet.setFrozenRows(1);
    sheet.setRowHeight(1, 34);
    head.forEach((h, i) => sheet.setColumnWidth(i + 1, WIDE[h] || 140));
    const rule = SpreadsheetApp.newDataValidation().requireValueInList(STATUSES, true).build();
    sheet.getRange(2, 1, sheet.getMaxRows() - 1, 1).setDataValidation(rule);
    return sheet;
  }
  const have = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
  const extra = keys.filter(k => !have.includes(k));
  if (extra.length) {
    sheet.getRange(1, have.length + 1, 1, extra.length).setValues([extra])
      .setFontWeight('bold').setBackground('#132c45').setFontColor('#ffffff');
  }
  return sheet;
}

function reply(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

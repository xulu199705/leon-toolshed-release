'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const { randomUUID, createHash } = require('node:crypto');
const { DatabaseSync } = require('node:sqlite');

const WEEK = 7 * 24 * 60 * 60 * 1000;
const APP = 0x444c4d31; // DLM1
const DIR = '.dev-lifecycle';
const FILE = 'state.sqlite3';

function projectRoot(cwd, override = process.env.DEV_LIFECYCLE_ROOT) {
  if (override && !path.isAbsolute(override)) throw Error('显式项目根目录须为绝对路径');
  const base = fs.realpathSync(override || cwd);
  if (!fs.statSync(base).isDirectory()) throw Error('项目根目录无效');
  if (override) return base;
  for (let dir = base; ; dir = path.dirname(dir)) {
    if (fs.existsSync(path.join(dir, '.git')) ||
        fs.existsSync(path.join(dir, DIR, FILE))) return dir;
    if (dir === path.dirname(dir)) return base;
  }
}

// The suffix binds an injected turn to its project even if a shell changes directory.
function rootTag(root) {
  const canonical = process.platform === 'win32' ? root.toLowerCase() : root;
  return '@' + createHash('sha256').update(canonical).digest('hex').slice(0, 12);
}

function inspect(file, directory = false) {
  const s = fs.lstatSync(file, { throwIfNoEntry: false });
  if (s && (directory ? !s.isDirectory() : !s.isFile() || s.nlink !== 1))
    throw Error('拒绝通过链接或特殊文件访问管理数据');
  return !!s;
}

// Keep the private ignore rule inside the managed directory; never rewrite an existing rule.
function prepareFolder(root, dir, exists) {
  const ignore = path.join(dir, '.gitignore');
  if (!exists && fs.readdirSync(dir).some(n => ![FILE, '.gitignore', FILE+'-journal'].includes(n)))
    throw Error('管理目录已有其他内容，请核实目录归属');
  if (!exists && !inspect(ignore)) {
    try { fs.writeFileSync(ignore, '*\n', { flag: 'wx' }); }
    catch (e) { if (e.code !== 'EEXIST') throw e; }
  }
  if (fs.existsSync(path.join(root,'.git'))) {
    const check = spawnSync('git', ['check-ignore','--quiet','--',DIR+'/'+FILE],
      {cwd:root, windowsHide:true, timeout:3000});
    if (check.status !== 0) throw Error('无法确认 Git 忽略管理库，请核对项目根与忽略规则');
  }
}

// Only track may initialize storage. Never adopt unrelated SQLite files.
function open(root, write, create) {
  const dir = path.join(root, DIR);
  const file = path.join(dir, FILE);
  if (!inspect(dir, true)) {
    if (!create) return null;
    fs.mkdirSync(dir, { recursive: true, mode: 0o700 });
    inspect(dir, true);
  }
  const exists = inspect(file);
  if (!exists && !create) return null;
  for (const ext of ['-journal', '-wal', '-shm']) inspect(file + ext);
  if (create) prepareFolder(root, dir, exists);
  // Leave process startup and teardown room inside the 3-second Interrupt budget.
  const db = new DatabaseSync(file, { readOnly: !write, timeout: write ? 1900 : 250 });
  try {
    db.exec('PRAGMA trusted_schema=OFF');
    if (write) db.exec('BEGIN IMMEDIATE');
    const tag = db.prepare('PRAGMA application_id').get().application_id;
    if (tag !== APP) {
      if (!create || tag || db.prepare('SELECT 1 FROM sqlite_schema LIMIT 1').get())
        throw Error('管理库格式不匹配，已保留原文件');
      db.exec('PRAGMA application_id=' + APP);
      db.exec(SCHEMA);
    }
    return db;
  } catch (e) { db.close(); throw e; }
}

const SCHEMA = `
  CREATE TABLE work(
    id TEXT PRIMARY KEY, rev INTEGER NOT NULL DEFAULT 1,
    title TEXT NOT NULL, progress TEXT NOT NULL, pending TEXT NOT NULL,
    state TEXT NOT NULL CHECK(state IN ('active','waiting','review','paused','kept')),
    session TEXT NOT NULL, turn TEXT NOT NULL,
    updated INTEGER NOT NULL, paused INTEGER, estimated INTEGER NOT NULL DEFAULT 0
  ) STRICT;
  CREATE TABLE reminder(singleton INTEGER PRIMARY KEY CHECK(singleton=1), day TEXT NOT NULL) STRICT;
`;

// Interruption age is elapsed time. Daily notification uses the user's calendar.
function day(now) {
  const d = new Date(now);
  return [d.getFullYear(), d.getMonth() + 1, d.getDate()].map(x => String(x).padStart(2,'0')).join('-');
}

function view(row) {
  return {
    key: row.id + '.' + row.rev, title: row.title, state: row.state,
    progress: row.progress, pending: row.pending,
    updated: new Date(row.updated).toISOString(),
    ...(row.paused === null ? {} : {
      interrupted: new Date(row.paused).toISOString(), localDate: day(row.paused),
      estimated: !!row.estimated
    })
  };
}

function line(s, max = 240) {
  if (typeof s !== 'string' || !s.trim() || s.length > max || /[\x00-\x1f\x7f]/.test(s))
    throw Error('请提供非空单行文字，最多 ' + max + ' 个字符');
  return s.trim();
}

function binding(value) {
  if (!/^[\w.-]{1,128}\/[\w.-]{1,128}$/.test(value || ''))
    throw Error('需要 Hook 给出的本轮 --turn TOKEN');
  return value.split('/');
}

function apply(db, op, p, now) {
  const all = (sql, ...args) => db ? db.prepare(sql).all(...args) : [];
  const select = (sql, ...args) => all('SELECT * FROM work WHERE ' + sql + ' ORDER BY updated,id', ...args);
  const run = (sql, ...args) => db.prepare(sql).run(...args);
  const today = day(now);
  const due = "state='paused' AND paused <= ? AND NOT EXISTS (SELECT 1 FROM reminder WHERE day=?)";

  switch (op) {
    case 'list':
      return select(p.state ? 'state=?' : '1', ...(p.state ? [p.state] : [])).map(view);
    case 'signals':
      return {
        due: all("SELECT 1 FROM work WHERE " + due + " LIMIT 1", now - WEEK, today).length > 0,
        review: p.start && all("SELECT 1 FROM work WHERE state IN ('review','active') LIMIT 1").length > 0
      };
    case 'claim': {
      const rows = select(due, now - WEEK, today);
      if (rows.length) run('INSERT OR REPLACE INTO reminder VALUES (1,?)', today);
      return rows.map(view);
    }
    case 'stop':
      return select("state='active' AND session=? AND turn=?", p.session, p.turn).map(view);
    case 'interrupt':
      if (db) run("UPDATE work SET state='paused',paused=?,rev=rev+1 WHERE state='active' AND session=? AND turn=?", now, p.session, p.turn);
      return;
    case 'end':
      if (db) run("UPDATE work SET state='review',rev=rev+1 WHERE state='active' AND session=?", p.session);
      return;
    case 'track': {
      const [session, turn] = binding(p.turn);
      const id = randomUUID().replaceAll('-', '').slice(0, 12);
      run("INSERT INTO work(id,title,progress,pending,state,session,turn,updated) VALUES(?,?,?,?,'active',?,?,?)",
        id, line(p.arg,100), line(p.progress ?? '已登记'), line(p.pending), session, turn, now);
      return view(select('id=?', id)[0]);
    }
  }

  const row = select('id=?', p.arg.split('.')[0])[0];
  if (!row) throw Error('找不到记录，请核对项目和 KEY');
  if (p.arg !== row.id + '.' + row.rev) throw Error('版本已变化，请用 list 重新核实');
  if (op === 'resolve') {
    if (!['done','keep','cleaned','archived','archived-cleaned'].includes(p.outcome))
      throw Error('请明确 --outcome 及实际处置结果');
    if (row.state === 'paused' && p.outcome === 'done') throw Error('请先恢复或明确处置中断工作');
    if (p.outcome === 'keep') {
      run("UPDATE work SET state='kept',rev=rev+1 WHERE id=?", row.id);
      return view(select('id=?', row.id)[0]);
    }
    run('DELETE FROM work WHERE id=?', row.id);
    return { resolved: p.arg, outcome: p.outcome };
  }

  const progress = p.progress === undefined ? row.progress : line(p.progress);
  const pending = p.pending === undefined ? row.pending : line(p.pending);
  if (op === 'pause') {
    if (row.state === 'paused' || row.state === 'kept') throw Error('请先恢复工作，不能重置计时');
    run("UPDATE work SET state='paused',paused=?,estimated=?,progress=?,pending=?,rev=rev+1 WHERE id=?",
      p.estimated ? row.updated : now, p.estimated ? 1 : 0, progress, pending, row.id);
  } else {
    const [session, turn] = binding(p.turn);
    if (op === 'resume' && ['paused','kept'].includes(row.state) && row.session === session && row.turn === turn)
      throw Error('中断后须使用新的会话或轮次恢复');
    if (op !== 'resume' && (row.state !== 'active' || row.session !== session || row.turn !== turn))
      throw Error('需先核实并用 resume 绑定本轮工作');
    run('UPDATE work SET state=?,session=?,turn=?,progress=?,pending=?,updated=?,paused=NULL,estimated=0,rev=rev+1 WHERE id=?',
      op === 'wait' ? 'waiting' : 'active', session, turn, progress, pending, now, row.id);
  }
  return view(select('id=?', row.id)[0]);
}

function execute(root, op, p = {}, now = Date.now()) {
  if (!['list','signals','stop','interrupt','end','track','claim','resolve','update','wait','pause','resume'].includes(op))
    throw Error('未知生命周期操作');
  const write = !['list','signals','stop'].includes(op);
  // Validate before creating any files.
  if (op === 'track') {
    binding(p.turn);
    line(p.arg, 100);
    line(p.pending);
    if (p.progress !== undefined) line(p.progress);
  }
  const db = open(root, write, op === 'track');
  try {
    const result = apply(db, op, p, now);
    if (write && db) db.exec('COMMIT');
    return result;
  } finally {
    // Closing an uncommitted transaction rolls it back.
    db?.close();
  }
}

module.exports = { projectRoot, rootTag, execute, WEEK };

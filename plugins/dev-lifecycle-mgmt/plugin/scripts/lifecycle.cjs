#!/usr/bin/env node
'use strict';

const { parseArgs } = require('node:util');
const { execute, projectRoot, rootTag } = require('./store.cjs');

const { name, version } = require('../plugin.json');

const help = `${name} ${version}
  track TITLE --pending TEXT --turn TOKEN [--progress TEXT]
  update KEY --turn TOKEN [--progress TEXT] [--pending TEXT]
  wait KEY --turn TOKEN --pending TEXT [--progress TEXT]
  resume KEY --turn TOKEN [--progress TEXT] [--pending TEXT]
  pause KEY [--estimated] [--progress TEXT] [--pending TEXT]
  list [--state active|waiting|review|paused|kept]
  claim
  resolve KEY --outcome done|keep|cleaned|archived|archived-cleaned

全局选项 --root 绝对路径。TOKEN 取本轮 context 第一个 ~ 之前的部分。优先使用 lifecycle_* MCP 工具。
输出 JSON {root,result}，KEY 取最新 result.key，查询列表取 result[i].key。每次修改会更新 KEY。
track 在产生遗留资源前调用，wait 表示已有后续安排。仅确认已停且时间未知时用 --estimated。
先核实并恢复，再用 claim 合并领取到期提醒。resolve 只更新记录，不执行清理归档。keep 保留恢复线索并停止本次提醒。`;

function main() {
  const text = { type: 'string' };
  const { values, positionals: [op, arg, ...extra] } = parseArgs({
    allowPositionals: true, options: {
      turn:text, root:text, progress:text, pending:text, state:text, outcome:text,
      estimated:{type:'boolean'}, help:{type:'boolean', short:'h'}
    }
  });
  if (!op || op==='help' || values.help) return console.log(help);
  const changes = ['turn','progress','pending'];
  const flags = {
    track: changes, update: changes, wait: changes, resume: changes,
    pause: ['progress','pending','estimated'], list: ['state'], claim: [], resolve: ['outcome']
  };
  const needsArgument = !['list','claim'].includes(op);
  if (!Object.hasOwn(flags, op) || extra.length ||
      (arg !== undefined) !== needsArgument ||
      Object.keys(values).some(k => k!=='root' && !flags[op].includes(k)))
    throw Error('命令或参数不匹配，请查看 help');
  if (values.root === '') throw Error('请明确项目根目录');
  if (values.state !== undefined && !['active','waiting','review','paused','kept'].includes(values.state))
    throw Error('未知状态');
  if (op==='wait' && !values.pending) throw Error('请用 --pending 说明后续安排');
  if (op==='update' && !values.pending && !values.progress) throw Error('缺少更新内容');
  const root = projectRoot(process.cwd(), values.root);
  if (values.turn !== undefined) {
    const tag = rootTag(root);
    if (!values.turn.endsWith(tag)) throw Error('本轮标识与项目不符，请核对目标根目录和 Hook 原始 --turn');
    values.turn = values.turn.slice(0,-tag.length);
  }
  const result = execute(root, op, { ...values, arg });
  console.log(JSON.stringify({root, result}));
}

try { main(); }
catch (e) { console.error('dev-lifecycle: ' + e.message); process.exitCode=1; }

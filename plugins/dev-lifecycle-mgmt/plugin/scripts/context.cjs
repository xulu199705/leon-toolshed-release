'use strict';

// Codex starts the stdio server in its plugin cache. Only a Hook knows the
// workspace for this turn. Bind that canonical path without a thread registry.
const fs = require('node:fs');
const path = require('node:path');
const { randomBytes, createHmac, timingSafeEqual } = require('node:crypto');
const { rootTag } = require('./store.cjs');

function instanceKey(create) {
  const dir = process.env.PLUGIN_DATA;
  if (!dir || !path.isAbsolute(dir)) throw Error('缺少插件私有数据目录');
  const file = path.join(dir, 'context.key');
  if (create && !fs.existsSync(file)) {
    fs.mkdirSync(dir, {recursive:true, mode:0o700});
    try { fs.writeFileSync(file, randomBytes(32), {flag:'wx',mode:0o600}); }
    catch (e) { if (e.code !== 'EEXIST') throw e; }
  }
  const stat = fs.lstatSync(file);
  if (!stat.isFile() || stat.nlink !== 1 || stat.size !== 32) throw Error('插件校验密钥不可用');
  return fs.readFileSync(file);
}

function sign(body, create) {
  return createHmac('sha256', instanceKey(create)).update(body).digest('base64url');
}

function issue(root, session, turn) {
  const body = session + '/' + turn + rootTag(root) + '~' + Buffer.from(root).toString('base64url');
  return body + '~' + sign(body, true);
}

function verify(token, meta = {}) {
  const [ref, encoded, sig, ...extra] = token.split('~');
  if (extra.length || !ref || !encoded || !sig || !/^[\w-]{43}$/.test(sig))
    throw Error('请完整复制当前 UserPromptSubmit 提供的 context');
  const expected = sign(ref + '~' + encoded, false);
  if (!timingSafeEqual(Buffer.from(sig), Buffer.from(expected))) throw Error('项目或轮次校验失败');
  const root = Buffer.from(encoded,'base64url').toString();
  const [binding, tag] = ref.split('@');
  const [session, turn] = binding.split('/');
  if (!session || !turn || (meta.threadId && meta.threadId !== session) ||
      (meta.turnId && meta.turnId !== turn)) throw Error('本次请求与 Hook 会话或轮次不符');
  if (!path.isAbsolute(root) || fs.realpathSync(root) !== root || rootTag(root) !== '@'+tag)
    throw Error('项目根目录已变更，请重新进入项目');
  return {root, binding};
}

module.exports = {issue, verify};

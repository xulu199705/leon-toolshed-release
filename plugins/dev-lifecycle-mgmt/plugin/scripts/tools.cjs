'use strict';

const { verify } = require('./context.cjs');
const { execute } = require('./store.cjs');

const text = (description, maxLength = 240) => ({type:'string', description, minLength:1, maxLength});
const context = text('完整复制当前轮次 Hook 的 context，不沿用上一轮。', 65536);
const key = text('最近一次返回的 key，含版本号。', 64);
const progress = text('已核实的最后进展，单行。');
const pending = text('待办、作业号或资源引用，单行，不含凭据。');
const state = {type:'string', enum:['active','waiting','review','paused','kept']};
const outcome = {type:'string', enum:['done','keep','cleaned','archived','archived-cleaned']};
const estimated = {type:'boolean', description:'已确认中断但时间未知时，取最后进展时间并标注为估算。'};

function tool(op, description, fields={}, required=[]) {
  const inputSchema = {
    type:'object', properties:{context, ...fields},
    required:['context', ...required], additionalProperties:false
  };
  return {
    name:'lifecycle_' + op, description, inputSchema,
    annotations:{readOnlyHint:op==='list', destructiveHint:['resolve','update','wait','pause','resume'].includes(op), openWorldHint:false}
  };
}

const tools = [
  tool('track','在跨会话工作产生遗留资源前登记目标。普通任务不建档。',
    {title:text('可独立继续的工作目标。',100), pending, progress},['title','pending']),
  tool('update','更新本轮进展或待办，至少提供一项。',{key,progress,pending},['key']),
  tool('wait','已有后续安排，例如等待构建。不会触发中断提醒。',{key,pending,progress},['key','pending']),
  tool('pause','明确暂停、被替代或经核实已中断。不会终止作业。',{key,estimated,progress,pending},['key']),
  tool('resume','核实源码与作业后将旧工作绑定到本轮，清除本次中断时间。',{key,progress,pending},['key']),
  tool('list','只读查询当前项目状态及最新 key。可按状态筛选。',{state}),
  tool('claim','处理恢复和处置请求后领取到期项。非空即占用当天唯一一次提醒机会。'),
  tool('resolve','明确保留用 keep。完成或按用户决定处置并核实后移除记录。此工具不删除文件或归档。',{key,outcome},['key','outcome'])
];

function validate(schema, args) {
  if (!args || typeof args !== 'object' || Array.isArray(args)) throw Error('参数须为对象');
  for (const name of schema.required)
    if (!Object.hasOwn(args,name)) throw Error('缺少参数 ' + name);
  for (const [name, value] of Object.entries(args)) {
    if (!Object.hasOwn(schema.properties,name)) throw Error('存在未声明的参数');
    const field = schema.properties[name];
    if (typeof value !== field.type || (field.enum && !field.enum.includes(value)) ||
        (field.maxLength && (!value.trim() || value.length > field.maxLength || /[\x00-\x1f\x7f]/.test(value))))
      throw Error('参数无效 ' + name);
  }
}

function call(spec, args, meta) {
  validate(spec.inputSchema, args);
  const op = spec.name.slice('lifecycle_'.length);
  if (op === 'update' && !args.pending && !args.progress) throw Error('请提供 progress 或 pending');
  const {root, binding} = verify(args.context, meta);
  const {title, key, progress, pending, estimated, state, outcome} = args;
  const result = execute(root, op, {
    arg:title ?? key, turn:binding, progress, pending, estimated, state, outcome
  });
  return {result};
}

module.exports = {tools, call};

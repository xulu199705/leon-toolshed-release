'use strict';

// Local, tools-only stdio transport. stdout is reserved for JSON-RPC frames.
const { createInterface } = require('node:readline');
const { name, version } = require('../plugin.json');
const { tools, call } = require('./tools.cjs');

const protocols = ['2025-11-25','2025-06-18'];
let phase = 'new';

function dispatch(msg) {
  const {id, method, params = {}} = msg ?? {};
  const error = (code, message) => ({jsonrpc:'2.0', id:id ?? null, error:{code,message}});
  const ok = result => ({jsonrpc:'2.0',id,result});
  if (msg?.jsonrpc !== '2.0' || typeof method !== 'string' ||
      (id !== undefined && typeof id !== 'string' && !Number.isSafeInteger(id)))
    return {jsonrpc:'2.0',id:null,error:{code:-32600,message:'Invalid request'}};
  if (id === undefined) {
    if (method === 'notifications/initialized' && phase === 'initializing') phase='ready';
    return;
  }
  if (!params || typeof params !== 'object' || Array.isArray(params)) return error(-32602,'Invalid params');
  if (method === 'ping') return ok({});
  if (method === 'initialize') {
    if (phase !== 'new' || typeof params.protocolVersion !== 'string') return error(-32602,'Invalid initialization');
    phase='initializing';
    return ok({
      protocolVersion:protocols.includes(params.protocolVersion) ? params.protocolVersion : protocols[0],
      capabilities:{tools:{listChanged:false}}, serverInfo:{name,version}
    });
  }
  if (phase !== 'ready') return error(-32002,'Server not initialized');
  if (method === 'tools/list') return ok({tools});
  if (method !== 'tools/call') return error(-32601,'Method not found');
  const spec=tools.find(t=>t.name===params.name);
  if (!spec) return error(-32602,'Unknown lifecycle tool');
  try {
    const data = call(spec, params.arguments ?? {}, params._meta);
    return ok({content:[{type:'text',text:JSON.stringify(data)}],structuredContent:data});
  } catch (e) {
    const message = e.code ? '本地状态访问失败，请核实项目目录和数据库状态后重试。' : e.message;
    return ok({isError:true,content:[{type:'text',text:message}]});
  }
}

createInterface({input:process.stdin,crlfDelay:Infinity}).on('line', line=>{
  let response;
  try { response=dispatch(JSON.parse(line)); }
  catch (e) {
    const parse = e instanceof SyntaxError;
    response={jsonrpc:'2.0',id:null,error:{code:parse?-32700:-32603,message:parse?'Parse error':'Internal error'}};
  }
  if (response) process.stdout.write(JSON.stringify(response)+'\n');
});

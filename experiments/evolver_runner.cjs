// Optional, offline component check against a pinned EvoMap/Evolver clone.
'use strict';
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const path = require('node:path');
const {assess} = require('./evolver_probe.cjs');
const pin = 'db8a47701a831edc97b70e1541dd6d2b79609dae';

async function main() {
  const root = path.resolve(process.argv[2] || '');
  const modulePath = 'src/gep/validator/sandboxExecutor.js';
  const git = (...arg) => execFileSync('git', ['-C',root,...arg], {encoding:'utf8'}).trim();
  assert.equal(git('rev-parse','HEAD'),pin,'unexpected Evolver revision');
  assert.equal(git('status','--porcelain','--',modulePath),'','modified runner');
  const {runInSandbox} = require(path.join(root,modulePath));
  const cases = JSON.parse(execFileSync('python3',
    [path.join(__dirname,'evolver_fixtures.py')], {encoding:'utf8'}));
  const cmdPath = path.join(__dirname,'evolver_probe.cjs');
  assert(!cmdPath.includes('"'), 'quote not supported in probe path');
  const rows = [];
  for (const x of cases) {
    const prior = assess(x.initial,x.before,true);
    const invoke = async (claim) => {
      const arg = Buffer.from(JSON.stringify({
        fact:x.final,context:x.after,intact:x.intact,claim
      })).toString('base64url');
      const r = await runInSandbox(['node "'+cmdPath+'" '+arg], {});
      assert.equal(r.results.length,1);
      assert(!r.results[0].timedOut);
      assert([0,12].includes(r.results[0].exitCode),
        'runner did not execute the fixed local probe: '+r.results[0].stderr);
      assert.equal(r.overallOk,r.results[0].exitCode===0);
      return r.overallOk;
    };
    const oldOnCurrent = await invoke(prior);
    const expectedOnCurrent = await invoke(x.expected);
    assert.equal(oldOnCurrent,JSON.stringify(prior)===JSON.stringify(x.expected));
    assert.equal(expectedOnCurrent,true);
    rows.push({scenario:x.scenario,old_decision_passes_current_probe:oldOnCurrent,
               current_fixture_decision_passes_current_probe:expectedOnCurrent});
  }
  console.log(JSON.stringify({upstream:pin, native_component:modulePath, rows},null,2));
}
main().catch(e=>{console.error(e);process.exitCode=1;});

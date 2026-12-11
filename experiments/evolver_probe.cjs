// This fixed local script is the ONLY validation command used by the harness.
'use strict';
function assess(fact, context, intact) {
  if (!intact || fact.evidence !== 'ok' || fact.scope !== 'sales') return ['review', null];
  if (['cancelled','draft'].includes(fact.status)) return ['exclude',0];
  if (context.finance_required && fact.release !== 'yes') {
    return fact.release === 'no' ? ['exclude',0] : ['review',null];
  }
  return ['include', fact.amount];
}
if (require.main === module) {
  const payload = JSON.parse(Buffer.from(process.argv[2], 'base64url').toString('utf8'));
  const out = assess(payload.fact,payload.context,payload.intact);
  if (JSON.stringify(out) !== JSON.stringify(payload.claim)) process.exitCode = 12;
}
module.exports = {assess};

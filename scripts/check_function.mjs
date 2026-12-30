// Runs the recruiter function against Hunter's documented dummy key.
import handler from '../api/recruiters.js';
const run = (key, company) => new Promise((ok) => {
  const res = { setHeader() {}, status(c) { this.c = c; return this; }, json(b) { ok([this.c, b]); } };
  handler({ method: 'POST', headers: { 'x-hunter-key': key }, body: { company } }, res);
});
console.log('RESULT', JSON.stringify(await run('test-api-key', 'Stripe')).replace(/@/g, ' at '));
console.log('RESULT', JSON.stringify(await run('not-a-real-key-000', 'Stripe')));
console.log('RESULT', JSON.stringify(await run('x', 'Stripe')));

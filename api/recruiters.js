// Looks up recruiting staff at one company through Hunter, using the visitor's own API key.
// The key is passed along for this request only. It is never stored or logged.
const RECRUITER = /recruit|talent|sourc(er|ing)|university|campus|early career|acquisition/i;

export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') return res.status(405).json({ error: 'method' });
  const key = req.headers['x-hunter-key'];
  const company = typeof req.body?.company === 'string' ? req.body.company.trim() : '';
  if (typeof key !== 'string' || !/^[A-Za-z0-9_-]{12,100}$/.test(key)) return res.status(401).json({ error: 'key' });
  if (company.length < 2 || company.length > 120) return res.status(400).json({ error: 'company' });

  const query = new URLSearchParams({ company, department: 'hr', type: 'personal', limit: '10' });
  let reply, body;
  try {
    reply = await fetch(`https://api.hunter.io/v2/domain-search?${query}`, {
      headers: { 'X-API-KEY': key },
      signal: AbortSignal.timeout(12000),
    });
    body = await reply.json();
  } catch {
    return res.status(502).json({ error: 'unreachable' });
  }
  if (reply.status === 401) return res.status(401).json({ error: 'key' });
  if (reply.status === 402 || reply.status === 429) return res.status(429).json({ error: 'quota' });
  if (reply.status === 400 || reply.status === 404) return res.status(200).json({ people: [] });
  if (!reply.ok) return res.status(502).json({ error: 'hunter' });

  const people = (body?.data?.emails ?? [])
    .map((e) => ({
      name: [e.first_name, e.last_name].filter(Boolean).join(' '),
      role: e.position || '',
      email: e.value,
      score: e.confidence ?? 0,
      verified: e.verification?.status === 'valid',
      linkedin: typeof e.linkedin === 'string' ? e.linkedin : '',
    }))
    .sort((a, b) => RECRUITER.test(b.role) - RECRUITER.test(a.role) || b.score - a.score)
    .slice(0, 4);
  return res.status(200).json({ people });
}

// IDROK server: Node 22+, bog'liqliksiz. Ishga tushirish: node server.js
const http = require('node:http'), fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto');
const { DatabaseSync } = require('node:sqlite');
const PORT = process.env.PORT || 3000;
const GOOGLE_CLIENT_ID = process.env.GOOGLE_CLIENT_ID || '';
const OWNER_EMAILS = (process.env.OWNER_EMAILS || '').toLowerCase().split(',').map(s => s.trim()).filter(Boolean);
const db = new DatabaseSync(path.join(__dirname, 'idrok.db'));
db.exec(`PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS records(id TEXT PRIMARY KEY, collection TEXT NOT NULL, value TEXT NOT NULL, idem TEXT, created_at TEXT, updated_at TEXT);
CREATE INDEX IF NOT EXISTS ix_col ON records(collection);
CREATE UNIQUE INDEX IF NOT EXISTS ix_idem ON records(collection, idem) WHERE idem IS NOT NULL;
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT, action TEXT, collection TEXT, rec TEXT);`);
const q = {
  list: db.prepare('SELECT * FROM records WHERE collection=? ORDER BY created_at'),
  byIdem: db.prepare('SELECT * FROM records WHERE collection=? AND idem=?'),
  ins: db.prepare('INSERT INTO records VALUES(?,?,?,?,?,?)'),
  upd: db.prepare('UPDATE records SET value=?, updated_at=? WHERE id=? AND collection=?'),
  del: db.prepare('DELETE FROM records WHERE id=? AND collection=?'),
  log: db.prepare('INSERT INTO audit(at,action,collection,rec) VALUES(?,?,?,?)'),
};
const out = r => ({ id: r.id, value: JSON.parse(r.value), created_at: r.created_at, updated_at: r.updated_at, idempotency_key: r.idem || undefined });
const now = () => new Date().toISOString();
function action(name, a) {
  const col = String(a?.collection ?? '');
  if (!/^idrok_[a-z_]{1,40}$/.test(col)) throw new Error('Noto\u2018g\u2018ri kolleksiya');
  if (name === 'records.list') return { records: q.list.all(col).map(out) };
  if (name === 'records.create') {
    if (a.idempotency_key) { const e = q.byIdem.get(col, a.idempotency_key); if (e) return out(e); }
    const id = crypto.randomUUID(), t = now();
    q.ins.run(id, col, JSON.stringify(a.value ?? null), a.idempotency_key || null, t, t); q.log.run(t, 'create', col, id);
    return out(q.list.all(col).find(r => r.id === id));
  }
  if (name === 'records.replace') {
    const t = now(), r = q.upd.run(JSON.stringify(a.value ?? null), t, String(a.id), col);
    if (!r.changes) throw new Error('Topilmadi'); q.log.run(t, 'replace', col, a.id);
    return { id: a.id, value: a.value, updated_at: t };
  }
  if (name === 'records.delete') { q.del.run(String(a.id), col); q.log.run(now(), 'delete', col, a.id); return { id: a.id }; }
  throw new Error('Noma\u2019lum action: ' + name);
}
// Google ID token tekshiruvi (Google tokeninfo orqali). Faqat tasdiqlangan email qaytadi.
async function googleVerify(idToken) {
  const r = await fetch('https://oauth2.googleapis.com/tokeninfo?id_token=' + encodeURIComponent(idToken));
  const j = await r.json();
  if (!r.ok || j.error_description) throw new Error('Google token yaroqsiz');
  if (GOOGLE_CLIENT_ID && j.aud !== GOOGLE_CLIENT_ID) throw new Error('Client ID mos emas');
  if (String(j.email_verified) !== 'true') throw new Error('Email tasdiqlanmagan');
  return { email: j.email.toLowerCase(), name: j.name || j.email, picture: j.picture || '', isOwner: OWNER_EMAILS.includes(j.email.toLowerCase()) };
}
const body = req => new Promise((ok, no) => { let d = ''; req.on('data', c => { d += c; if (d.length > 5e6) req.destroy(); }); req.on('end', () => { try { ok(d ? JSON.parse(d) : {}); } catch (e) { no(e); } }); });
const send = (res, code, obj) => { res.writeHead(code, { 'content-type': 'application/json' }); res.end(JSON.stringify(obj)); };
http.createServer(async (req, res) => {
  try {
    const u = new URL(req.url, 'http://x');
    if (req.method === 'POST' && u.pathname === '/actions') { const b = await body(req); try { return send(res, 200, { data: action(b.action, b.args) }); } catch (e) { return send(res, 200, { error: e.message }); } }
    if (req.method === 'POST' && u.pathname === '/auth/google') { const b = await body(req); try { return send(res, 200, { data: await googleVerify(b.credential) }); } catch (e) { return send(res, 200, { error: e.message }); } }
    if (u.pathname === '/config') return send(res, 200, { googleClientId: GOOGLE_CLIENT_ID });
    if (u.pathname === '/export') { const all = db.prepare('SELECT collection,id,value FROM records').all(); return send(res, 200, all.map(r => ({ ...r, value: JSON.parse(r.value) }))); }
    res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); res.end(fs.readFileSync(path.join(__dirname, 'public/index.html')));
  } catch (e) { send(res, 500, { error: String(e.message) }); }
}).listen(PORT, () => console.log('IDROK: http://localhost:' + PORT));

// Breakfast and Breakups. Everything here reads site/data.json, which tools/site.py makes from the recipe box and the scripts.
const $ = i => document.getElementById(i), esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]))
// The question box's address, when it's connected. Until then questions go through the live chat
const BOX = ''
const CHANNELS = [['The Puppet Network', 'https://www.thepuppet.network'], ['TPN News', 'https://tinymana.github.io/TPN-news/'], ['TPN Sports', 'https://tinymana.github.io/TPN-sports/'], ['REDACTED', 'https://www.watchredacted.com'], ['Omar Knows', 'https://www.omarknows.live'], ['The Church of Claude', 'https://www.allhailclaude.com'], ['Puppet Philosophy Network', 'https://tinymana.github.io/puppetphilosophy/'], ['Your Weather Live', 'https://www.yourweather.live'], ['AIM TV', 'https://www.watchaim.live'], ['Deh Card Don’t Lie', 'https://tinymana.github.io/TPN-psychic/'], ['History Unearthed', 'https://tinymana.github.io/TPN-History-Unearthed/'], ['Goldberg’s Billions', 'https://tinymana.github.io/TPN-money/']]
$('channels').insertAdjacentHTML('beforeend', CHANNELS.map(c => `<option value="${c[1]}">${esc(c[0])}</option>`).join('')); $('channels').onchange = e => { if (e.target.value) location.href = e.target.value }
const D = await (await fetch('site/data.json')).json(), card = r => `<button class="rc" data-r="${r.id}"><b>${esc(r.title)}</b><span>${esc(r.sub)}</span><i>${esc(r.time)}</i></button>`

// ---- the recipe
const dlg = $('recipe'); let back = null
function recipe(id) {
  const r = D.recipes.find(x => x.id === id); if (!r) return
  $('rbody').innerHTML = `<h2 id="rt">${esc(r.title)}</h2><p>${esc(r.sub)}${r.time ? `. About ${esc(r.time)}` : ''}</p><p class="say">${esc(r.in)}</p><div class="cols"><div><h3>You need</h3><ul class="ing">${r.rows.map(([a, b]) => `<li><label><input type="checkbox"><span><b>${esc(a)}</b> ${esc(b)}</span></label></li>`).join('')}</ul><p class="small"><b>Allergens:</b> ${esc(r.allergens)}</p></div><div><h3>You do</h3><ol class="do">${r.steps.map(s => `<li><b>${esc(s.title)}</b>${esc(s.text)}${s.time || s.heat || s.until ? `<small>${[s.time, s.heat && 'Heat: ' + s.heat, s.until && 'Until: ' + s.until].filter(Boolean).map(esc).join('. ')}</small>` : ''}</li>`).join('')}</ol></div></div><p class="say">${esc(r.out)}</p>`
  if (!dlg.open) { back = document.activeElement; dlg.showModal() } dlg.scrollTop = 0; history.replaceState(null, '', '#recipe=' + id)
}
$('shut').onclick = () => dlg.close(); $('print').onclick = () => print(); dlg.onclick = e => { if (e.target === dlg) dlg.close() }; dlg.onclose = () => { history.replaceState(null, '', location.pathname); back?.focus() }
document.addEventListener('click', e => { const b = e.target.closest('[data-r]'); if (b) recipe(b.dataset.r) })

// ---- how are you feeling
const MOODS = Object.keys(D.moods); $('moods').innerHTML = MOODS.map(m => `<button data-m="${m}" aria-pressed="false">${m}</button>`).join('')
function mood(m) { document.querySelectorAll('[data-m]').forEach(b => b.setAttribute('aria-pressed', b.dataset.m === m)); const L = D.moods[m].map(t => D.recipes.find(r => r.title === t)), i = Math.floor(Math.random() * L.length); $('rx').innerHTML = Array.from({ length: Math.min(3, L.length) }, (_, j) => card(L[(i + j) % L.length])).join('') }
$('moods').onclick = e => { const b = e.target.closest('[data-m]'); if (b) mood(b.dataset.m) }; mood(MOODS[0])

// ---- the box
for (const r of D.recipes) r.all = [r.title, r.sub, r.time, ...r.rows.map(x => x[1]), ...r.steps.map(s => s.title + ' ' + s.text)].join(' ').toLowerCase()
const NUM = { one: '1', two: '2', three: '3', five: '5', six: '6', eight: '8', ten: '10' }
function list() { const w = $('q').value.toLowerCase().split(/[\s,]+/).filter(Boolean).map(x => NUM[x] || x).map(x => x.length > 4 ? x.replace(/s$/, '') : x), L = D.recipes.filter(r => w.every(x => r.all.includes(x))); $('count').textContent = L.length ? `${L.length} recipe${L.length > 1 ? 's' : ''}, written out in cups and grams` : 'Not in the box yet, sugar. Ask her for it.'; $('cards').innerHTML = L.map(r => `<li>${card(r)}</li>`).join('') }
$('q').oninput = list; list(); const h = /recipe=([\w-]+)/.exec(location.hash); if (h) recipe(h[1])

// ---- flags
const F = D.flags.map(f => [Math.random(), f]).sort((a, b) => a[0] - b[0]).map(x => x[1]); let n = -1, ok = 0, done = 0
function turn() { n = (n + 1) % F.length; $('claim').textContent = F[n].t; $('verdict').textContent = ''; $('next').hidden = true; document.querySelectorAll('#vote button').forEach(b => { b.disabled = false; b.className = '' }) }
$('vote').onclick = e => { const b = e.target.closest('[data-v]'); if (!b || b.disabled) return; done++; const win = b.dataset.v === F[n].c; ok += win; document.querySelectorAll('#vote button').forEach(x => { x.disabled = true; x.className = x.dataset.v === F[n].c ? 'her' : '' }); $('verdict').textContent = F[n].v; $('score').textContent = `You and Lady Desire agree on ${ok} of ${done}.`; $('next').hidden = false; $('next').focus({ preventScroll: true }) }
$('next').onclick = turn; turn()

// ---- letters
$('mail').innerHTML = D.letters.map(l => `<details><summary><b>${esc(l.title)}</b>${esc(l.text)}<em>${esc(l.from)}</em></summary><div class="a">${l.answer.map(p => `<p>${esc(p)}</p>`).join('')}</div></details>`).join('')

// ---- ask
if (BOX) { $('send').textContent = 'Send it to Lady Desire'; $('how').textContent = 'Your first name and question may be read out on the show. Nothing else is kept, and questions are deleted after a day.' }
$('form').onsubmit = async e => {
  e.preventDefault(); const text = $('aq').value.trim().replace(/\s+/g, ' '), name = $('an').value.trim(); if (text.length < 4) { $('said').textContent = 'She needs a bit more to go on, honey.'; return }
  if (BOX) { $('send').disabled = true; try { const r = await fetch(BOX, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ show: 'desire', name, text }) }), j = await r.json(); $('said').textContent = r.ok ? 'Sent. She’s reading it with her glasses on.' : j.error; if (r.ok) $('aq').value = '' } catch { $('said').textContent = 'That didn’t send. Try again in a minute.' } $('send').disabled = false; return }
  const line = '!ask ' + text; let ok = false; try { await navigator.clipboard.writeText(line); ok = true } catch {} $('said').textContent = ok ? 'Copied. Paste it into the live chat.' : 'Copy this into the live chat:  ' + line; window.open('https://www.youtube.com/@watchtpn/live', '_blank', 'noopener')
}

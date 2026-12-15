const $ = id => document.getElementById(id);
let current = null;      // last OCR result
let originalURL = null;  // object URL of uploaded image

// ---------- helpers
function toast(msg, err = false) {
  const t = $('toast');
  t.textContent = msg;
  t.className = 'toast show' + (err ? ' err' : '');
  clearTimeout(toast._t);
  toast._t = setTimeout(() => t.className = 'toast', 2600);
}
const level = c => c >= 90 ? 'hi' : c >= 70 ? 'mid' : 'lo';
const esc = s => s.replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

// ---------- upload
const drop = $('drop'), fileInput = $('file');
drop.onclick = () => fileInput.click();
drop.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') fileInput.click(); };
fileInput.onchange = () => fileInput.files[0] && scan(fileInput.files[0]);
['dragenter', 'dragover'].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.add('over'); }));
['dragleave', 'drop'].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.remove('over'); }));
drop.addEventListener('drop', e => { const f = e.dataTransfer.files[0]; f && scan(f); });
document.addEventListener('paste', e => {
  const item = [...(e.clipboardData?.items || [])].find(i => i.type.startsWith('image/'));
  if (item) scan(item.getAsFile());
});

async function scan(file) {
  if (!file.type.startsWith('image/')) return toast('Please choose an image file.', true);
  if (originalURL) URL.revokeObjectURL(originalURL);
  originalURL = URL.createObjectURL(file);

  $('hero').classList.add('hidden');
  $('results').classList.add('hidden');
  $('loadingImg').src = originalURL;
  $('loading').classList.remove('hidden');

  const fd = new FormData();
  fd.append('image', file, file.name || 'pasted.png');
  for (const k of ['deskew', 'contrast', 'denoise', 'binarize', 'sharpen'])
    fd.append(k, $('o_' + k).checked);

  try {
    const res = await fetch('/api/ocr', { method: 'POST', body: fd });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Something went wrong');
    current = data;
    render(data);
  } catch (err) {
    toast(err.message, true);
    $('loading').classList.add('hidden');
    $('hero').classList.remove('hidden');
  } finally {
    fileInput.value = '';
  }
}

// ---------- render results
function render(d) {
  $('loading').classList.add('hidden');
  $('results').classList.remove('hidden');

  const s = d.stats;
  $('stats').innerHTML = [
    ['Words', s.words, ''], ['Lines', s.lines, ''], ['Characters', s.chars, ''],
    ['Avg. confidence', s.avg_confidence + '%', 'acc'], ['Time', s.time_sec + 's', '']
  ].map(([l, v, c]) => `<div class="stat ${c}"><small>${l}</small><b>${v}</b></div>`).join('');

  $('textOut').value = d.text;
  $('steps').innerHTML = d.steps.length ? d.steps.map(x => `<span>${esc(x)}</span>`).join('')
                                         : '<span>No enhancement applied</span>';

  // Boxes are positioned on the ENHANCED image coordinates; show matching image for accuracy.
  setView('processed');

  $('linesOut').innerHTML = d.lines.length ? d.lines.map(l => `
    <div class="line ${level(l.confidence)}" data-id="${l.id}">
      <div class="t">${esc(l.text)}</div>
      <div class="bar"><i style="width:${l.confidence}%"></i></div>
      <div class="c">${l.confidence}% confident</div>
    </div>`).join('') : '<div class="empty">No text detected in this image.</div>';

  document.querySelectorAll('.line').forEach(el => {
    el.onmouseenter = () => highlight(+el.dataset.id, false);
    el.onclick = () => highlight(+el.dataset.id, true);
  });
  if (!d.lines.length) toast('No text found. Try "Black & white" or a clearer image.', true);
}

function setView(v) {
  document.querySelectorAll('#viewSeg button').forEach(b => b.classList.toggle('on', b.dataset.v === v));
  const img = $('stageImg');
  // original image has different pixel size; boxes only make sense on the enhanced one
  img.src = v === 'processed' ? current.processed_image : originalURL;
  $('boxLayer').style.display = (v === 'processed' && $('showBoxes').checked) ? 'block' : 'none';
  if (v === 'processed') img.onload = drawBoxes; else img.onload = null;
}

function drawBoxes() {
  const [W, H] = current.stats.image_size;
  const layer = $('boxLayer');
  layer.innerHTML = current.lines.map(l => {
    const [x1, y1, x2, y2] = l.box;
    const lv = level(l.confidence);
    return `<div class="box ${lv === 'hi' ? '' : lv}" data-id="${l.id}"
      style="left:${x1 / W * 100}%;top:${y1 / H * 100}%;width:${(x2 - x1) / W * 100}%;height:${(y2 - y1) / H * 100}%"
      title="${esc(l.text)} (${l.confidence}%)"></div>`;
  }).join('');
  layer.querySelectorAll('.box').forEach(b => b.onclick = () => highlight(+b.dataset.id, true, true));
}

function highlight(id, scroll, fromBox) {
  document.querySelectorAll('.box.active,.line.active').forEach(e => e.classList.remove('active'));
  const box = document.querySelector(`.box[data-id="${id}"]`);
  const line = document.querySelector(`.line[data-id="${id}"]`);
  box && box.classList.add('active');
  if (line) {
    line.classList.add('active');
    if (fromBox) {
      switchTab('lines');
      line.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    }
  }
}

// ---------- controls
document.querySelectorAll('#viewSeg button').forEach(b => b.onclick = () => current && setView(b.dataset.v));
$('showBoxes').onchange = () => {
  const onProcessed = document.querySelector('#viewSeg .on').dataset.v === 'processed';
  $('boxLayer').style.display = (onProcessed && $('showBoxes').checked) ? 'block' : 'none';
};
function switchTab(t) {
  document.querySelectorAll('#tabs button').forEach(b => b.classList.toggle('on', b.dataset.t === t));
  $('textOut').classList.toggle('hidden', t !== 'text');
  $('linesOut').classList.toggle('hidden', t !== 'lines');
}
document.querySelectorAll('#tabs button').forEach(b => b.onclick = () => switchTab(b.dataset.t));

$('copyBtn').onclick = async () => {
  try { await navigator.clipboard.writeText($('textOut').value); toast('Copied to clipboard'); }
  catch { $('textOut').select(); document.execCommand('copy'); toast('Copied to clipboard'); }
};

$('dlBtn').onclick = e => { e.stopPropagation(); $('dlMenu').classList.toggle('hidden'); };
document.addEventListener('click', () => $('dlMenu').classList.add('hidden'));
$('dlMenu').querySelectorAll('button').forEach(b => b.onclick = async () => {
  const fmt = b.dataset.f;
  const body = { text: $('textOut').value, lines: current.lines, stats: current.stats, steps: current.steps };
  const res = await fetch('/api/export/' + fmt, {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body)
  });
  if (!res.ok) return toast('Export failed', true);
  const url = URL.createObjectURL(await res.blob());
  const a = Object.assign(document.createElement('a'), { href: url, download: 'extracted_text.' + fmt });
  a.click(); URL.revokeObjectURL(url);
  toast('Downloaded .' + fmt);
});

$('againBtn').onclick = () => {
  $('results').classList.add('hidden');
  $('hero').classList.remove('hidden');
  window.scrollTo({ top: 0, behavior: 'smooth' });
};

// ---------- history
async function loadHistory() {
  const rows = await (await fetch('/api/history')).json();
  $('historyList').innerHTML = rows.length ? rows.map(r => `
    <div class="hist" data-id="${r.id}">
      <button class="del" data-del="${r.id}" title="Delete">✕</button>
      <b>${esc(r.filename)}</b>
      <small>${r.words} words · ${r.confidence}% · ${new Date(r.created * 1000).toLocaleString()}</small>
    </div>`).join('') : '<div class="empty">No scans yet.</div>';

  $('historyList').querySelectorAll('.hist').forEach(el => el.onclick = async e => {
    if (e.target.dataset.del) {
      await fetch('/api/history/' + e.target.dataset.del, { method: 'DELETE' });
      return loadHistory();
    }
    const item = await (await fetch('/api/history/' + el.dataset.id)).json();
    current = { text: item.text, lines: [], stats: { words: item.words, lines: 0, chars: item.text.length,
      avg_confidence: item.confidence, time_sec: 0, image_size: [1, 1] }, steps: [], processed_image: '' };
    $('hero').classList.add('hidden'); $('loading').classList.add('hidden');
    $('results').classList.remove('hidden');
    $('stats').innerHTML = `<div class="stat acc"><small>Saved scan</small><b>${esc(item.filename)}</b></div>`;
    $('textOut').value = item.text; $('stageImg').removeAttribute('src');
    $('boxLayer').innerHTML = ''; $('steps').innerHTML = '<span>Loaded from history (image not stored)</span>';
    $('linesOut').innerHTML = ''; switchTab('text');
    $('drawer').classList.add('hidden');
  });
}
$('historyBtn').onclick = () => { $('drawer').classList.remove('hidden'); loadHistory(); };
$('closeDrawer').onclick = () => $('drawer').classList.add('hidden');

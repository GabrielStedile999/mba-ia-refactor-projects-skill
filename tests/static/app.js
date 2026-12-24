const $ = (id) => document.getElementById(id);
const icons = {
  download: 'M12 4v11m-4-4 4 4 4-4M4 16v4h16v-4',
  play: 'M6 4.5v15L19 12Z',
  refresh: 'M20 10a8 8 0 1 0-1.6 7M20 4v6h-6',
  check: 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M8 12l3 3 5-6',
  bag: 'M4.5 7h15l1.5 14H3zM9 10V6a3 3 0 0 1 6 0v4',
  learn: 'M2 9l10-5 10 5-10 5zM6 11v6q6 5 12 0v-6m4-2v8',
  list: 'M8 5H5a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-3M8 3h8v4H8zM7 12l1 1 2-2m3 1h4M7 17l1 1 2-2m3 1h4',
  search: 'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 6 6',
  copy: 'M9 9h11v12H9zM5 16H3V3h12v2',
  database: 'M20 5c0 4-16 4-16 0s16-4 16 0v14c0 4-16 4-16 0V5m0 7c0 4 16 4 16 0',
  right: 'M9 6l6 6-6 6',
};
const icon = (key, size = 17) =>
  '<svg aria-hidden="true" width="' +
  size +
  '" height="' +
  size +
  '" viewBox="0 0 24 24" fill="' +
  (key === 'play' ? 'currentColor' : 'none') +
  '" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="' +
  icons[key] +
  '"/></svg>';
document.querySelectorAll('[data-icon]').forEach((el) => (el.innerHTML = icon(el.dataset.icon)));
const labels = [
  ['Loja virtual', 'Python · Flask', 'bag'],
  ['Cursos e checkout', 'Node.js · Express', 'learn'],
  ['Gestão de tarefas', 'Python · Flask', 'list'],
];
let results,
  project = 0,
  selected,
  tab = 'response',
  content;
function card(item, index) {
  const [name, stack, key] = labels[index];
  const button = document.createElement('button');
  button.className = 'project';
  button.setAttribute('aria-pressed', project === index);
  button.innerHTML =
    '<span class="projectTop"><span class="appIcon">' +
    icon(key, 24) +
    '</span><span><strong>' +
    name +
    '</strong><small>' +
    stack +
    '</small></span>' +
    icon('check', 20) +
    '</span>' +
    '<span class="projectBottom"><b>' +
    item.routes +
    '/' +
    item.routes +
    ' rotas</b><span>' +
    item.requests.length +
    ' requisições</span></span>' +
    '<span class="meter" aria-hidden="true">' +
    '<i></i>'.repeat(item.routes) +
    '</span>';
  button.onclick = () => {
    project = index;
    $('search').value = '';
    $('status').value = '';
    document
      .querySelectorAll('.project')
      .forEach((btn, i) => btn.setAttribute('aria-pressed', i === index));
    renderList();
  };
  return button;
}

function renderList() {
  const query = $('search').value.toLowerCase().trim();
  const rows = results.projects[project].requests.filter(
    (r) =>
      (r.method + ' ' + r.path).toLowerCase().includes(query) &&
      String(r.status).startsWith($('status').value),
  );
  $('amount').textContent = rows.length;
  $('rows').replaceChildren();
  $('rows').scrollTop = 0;
  $('detail').hidden = !rows.length;
  $('empty').hidden = !!rows.length;
  const initial = rows.find((r) => r.status < 300) || rows[0];
  rows.forEach((entry) => {
    const row = document.createElement('button');
    row.className = 'row';
    row.innerHTML =
      '<span class="verb ' +
      entry.method +
      '">' +
      entry.method +
      '</span><span class="route"></span><span class="status ' +
      (entry.status >= 400 ? 'expected' : '') +
      '">' +
      entry.status +
      '</span>' +
      icon('right', 14);
    row.querySelector('.route').textContent = entry.path;
    row.title = entry.method + ' ' + entry.path;
    row.onclick = () => {
      document
        .querySelectorAll('.row')
        .forEach((el) => el.setAttribute('aria-pressed', el === row));
      selected = entry;
      $('method').className = 'verb ' + entry.method;
      $('method').textContent = entry.method;
      $('path').textContent = entry.path;
      $('meta').innerHTML =
        '<b>' +
        icon('check') +
        'Status ' +
        entry.status +
        '</b><em>•</em>Esperado ' +
        entry.expected +
        '<em>•</em>' +
        entry.ms.toLocaleString('pt-BR') +
        ' ms';
      show(tab);
    };
    $('rows').append(row);
    if (entry === initial) row.click();
  });
}

function show(which) {
  tab = which;
  for (const id of ['response', 'request']) $(id).setAttribute('aria-pressed', id === tab);
  content =
    typeof selected[tab] === 'string' ? selected[tab] : JSON.stringify(selected[tab], null, 2);
  $('code').replaceChildren();
  for (const line of content.split('\n')) {
    const el = document.createElement('span');
    el.className = 'line';
    let start = 0;
    for (const match of line.matchAll(
      /"(?:\\.|[^"\\])*"(?::)?|\b(?:true|false|null|-?\d+(?:\.\d+)?)\b/g,
    )) {
      const part = document.createElement('span');
      part.textContent = match[0];
      part.className = match[0].endsWith(':') ? 'key' : match[0][0] === '"' ? 'str' : 'num';
      el.append(line.slice(start, match.index), part);
      start = match.index + match[0].length;
    }
    el.append(line.slice(start));
    $('code').append(el);
  }
  $('code').parentElement.scrollTop = 0;
}

async function load(run = false) {
  $('alert').hidden = true;
  $('run').disabled = $('export').disabled = true;
  $('run').innerHTML = '<span class="busy">' + icon('refresh') + '</span>Executando…';
  $('stats').textContent = 'Testando as três APIs em bancos temporários…';
  try {
    const res = await fetch(
      run ? '/run' : '/results',
      run ? { method: 'POST', headers: { 'X-Run-Tests': '1' } } : {},
    );
    const data = await res.json();
    if (!res.ok) throw new Error(data.error);
    results = data;
    const routes = results.projects.reduce((n, p) => n + p.routes, 0);
    const requests = results.projects.reduce((n, p) => n + p.requests.length, 0);
    $('stats').innerHTML =
      '<b>' +
      icon('check') +
      routes +
      ' rotas validadas</b><em>•</em>' +
      requests +
      ' requisições<em>•</em>' +
      data.duration.toLocaleString('pt-BR') +
      ' s<em>•</em>Última execução às ' +
      new Date(data.time).toLocaleTimeString('pt-BR');
    $('projects').replaceChildren(...results.projects.map(card));
    $('inspector').hidden = false;
    renderList();
  } catch (error) {
    $('alert').textContent = error.message;
    $('alert').hidden = false;
    $('stats').textContent = results
      ? 'Falha na nova execução. Exibindo o último resultado válido.'
      : 'Não foi possível validar as APIs.';
  } finally {
    $('loading').hidden = true;
    $('run').innerHTML = icon('play') + 'Executar testes';
    $('run').disabled = false;
    $('export').disabled = !results;
  }
}
$('search').oninput = renderList;
$('status').onchange = renderList;
$('run').onclick = () => load(true);
$('response').onclick = () => show('response');
$('request').onclick = () => show('request');
$('export').onclick = () => {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(
    new Blob([JSON.stringify(results, null, 2)], { type: 'application/json' }),
  );
  a.download = 'refactor-arch.json';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
};
$('copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText(content);
    $('copy').innerHTML = icon('check') + ' Copiado';
  } catch {
    const range = document.createRange();
    range.selectNodeContents($('code'));
    const sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(range);
    $('copy').textContent = 'Selecionado';
  }
  setTimeout(() => ($('copy').innerHTML = icon('copy') + ' Copiar'), 1800);
};
load();

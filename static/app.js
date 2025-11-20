const el = id => document.getElementById(id);

async function fetchTransactions() {
  const month = el('filter-month') ? el('filter-month').value : '';
  const query = month ? `?month=${month}` : '';
  const res = await fetch('/api/transactions' + query);
  const data = await res.json();
  return data;
}

async function fetchSummary(month) {
  const q = month ? `?month=${month}` : '';
  const res = await fetch('/api/summary' + q);
  return await res.json();
}

async function fetchTargets() {
  const res = await fetch('/api/targets');
  return await res.json();
}

async function createTarget(date, target){
  const res = await fetch('/api/targets', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({date, target})
  });
  return res;
}

function renderSummary(items) {
  const actual = items.filter(t => t.completed == 1).reduce((s, t) => s + Number(t.amount) * (t.type === 'Income' ? 1 : -1), 0);
  const pending = items.filter(t => t.completed == 0).reduce((s, t) => s + Number(t.amount) * (t.type === 'Income' ? 1 : -1), 0);
  el('summary').textContent = `Actual: ${actual}c — Pending delta: ${pending}c — Projected: ${actual + pending}c`;
}

function rowHtml(t) {
  return `
    <tr class="border-b">
      <td class="py-2">${t.transaction_date}</td>
      <td class="py-2">${t.description || ''}</td>
      <td class="py-2">${t.type}</td>
      <td class="py-2">${t.amount}</td>
      <td class="py-2">${t.method || ''}</td>
          <td class="py-2">${t.completed ? 'Yes' : 'No'}</td>
          <td class="py-2">
            <button data-id="${t.id}" class="edit px-2 py-1 bg-yellow-500 text-white rounded mr-2">Edit</button>
            <button data-id="${t.id}" class="del px-2 py-1 bg-red-500 text-white rounded">Del</button>
          </td>
    </tr>
  `;
}

async function refresh() {
  const items = await fetchTransactions();
  const body = el('tx-body');
  body.innerHTML = items.map(rowHtml).join('');
  renderSummary(items);
  document.querySelectorAll('.del').forEach(b => b.addEventListener('click', async ev => {
    const id = ev.target.dataset.id;
    await fetch(`/api/transactions/${id}`, { method: 'DELETE' });
    refresh();
  }));

  document.querySelectorAll('.edit').forEach(b => b.addEventListener('click', ev => {
    const id = ev.target.dataset.id;
    const row = ev.target.closest('tr');
    const t = items.find(x => String(x.id) === String(id));
    makeEditable(row, t);
  }));
}


async function refreshHeader(){
  const month = el('filter-month').value || '';
  const s = await fetchSummary(month);
  el('actual').textContent = (s.actual_balance_cents/100).toFixed(2);
  el('projected').textContent = (s.projected_balance_cents/100).toFixed(2);

  const targets = await fetchTargets();
  // find target for month or year
  let varianceText = '--';
  if(month){
    const m = month;
    const found = targets.find(t => t.date === m);
    if(found){
      const varc = s.actual_balance_cents - found.target;
      varianceText = (varc/100).toFixed(2);
    }
  } else {
    // try year
    const y = new Date().getFullYear().toString();
    const found = targets.find(t => t.date === y);
    if(found){
      const varc = s.actual_balance_cents - found.target;
      varianceText = (varc/100).toFixed(2);
    }
  }
  el('variance').textContent = varianceText;
}


async function renderTargets(){
  const list = el('targets-list');
  if(!list) return;
  const targets = await fetchTargets();
  list.innerHTML = targets.map(t => `<li class="flex items-center justify-between"><div>${t.date} — ${(t.target/100).toFixed(2)}</div><div class="flex gap-2"><button data-id="${t.id}" class="t-edit px-2 py-1 bg-yellow-500 text-white rounded">Edit</button><button data-id="${t.id}" class="t-del px-2 py-1 bg-red-500 text-white rounded">Del</button></div></li>`).join('');
  list.querySelectorAll('.t-del').forEach(b => b.addEventListener('click', async ev => {
    const id = ev.target.dataset.id;
    await fetch(`/api/targets/${id}`, { method: 'DELETE' });
    renderTargets();
    refreshHeader();
  }));

  list.querySelectorAll('.t-edit').forEach(b => b.addEventListener('click', ev => {
    const id = ev.target.dataset.id;
    const t = targets.find(x => String(x.id) === String(id));
    if(!t) return;
    el('target-date').value = t.date;
    el('target-amount').value = t.target;
    el('target-form').dataset.editId = id;
  }));
}


function makeEditable(rowElement, t) {
  rowElement.innerHTML = `
    <td class="py-2"><input class="p-1 border rounded" name="transaction_date" value="${t.transaction_date}"/></td>
    <td class="py-2"><input class="p-1 border rounded" name="description" value="${t.description || ''}"/></td>
    <td class="py-2"><select name="type" class="p-1 border rounded"><option value="Expense">Expense</option><option value="Income">Income</option></select></td>
    <td class="py-2"><input class="p-1 border rounded" name="amount" value="${t.amount}"/></td>
    <td class="py-2"><input class="p-1 border rounded" name="method" value="${t.method || ''}"/></td>
    <td class="py-2"><input type="checkbox" name="completed" ${t.completed ? 'checked' : ''}/></td>
    <td class="py-2"><button class="save px-2 py-1 bg-green-600 text-white rounded mr-2">Save</button><button class="cancel px-2 py-1 bg-gray-400 text-white rounded">Cancel</button></td>
  `;

  // Set the select to current value
  const sel = rowElement.querySelector('select[name="type"]');
  if (sel) sel.value = t.type;

  rowElement.querySelector('.cancel').addEventListener('click', () => {
    refresh();
  });

  rowElement.querySelector('.save').addEventListener('click', async () => {
    const payload = {};
    payload.transaction_date = rowElement.querySelector('input[name="transaction_date"]').value;
    payload.description = rowElement.querySelector('input[name="description"]').value;
    payload.type = rowElement.querySelector('select[name="type"]').value;
    payload.amount = Number(rowElement.querySelector('input[name="amount"]').value);
    payload.method = rowElement.querySelector('input[name="method"]').value;
    payload.completed = rowElement.querySelector('input[name="completed"]').checked;

    await fetch(`/api/transactions/${t.id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    refresh();
  });
}

document.addEventListener('DOMContentLoaded', () => {
  refresh();
  refreshHeader();
  // filter controls
  const apply = el('filter-apply');
  const clear = el('filter-clear');
  if(apply){
    apply.addEventListener('click', (e)=>{e.preventDefault(); refresh(); refreshHeader();});
  }
  if(clear){
    clear.addEventListener('click', (e)=>{e.preventDefault(); el('filter-month').value=''; refresh(); refreshHeader();});
  }
  el('tx-form').addEventListener('submit', async e => {
    e.preventDefault();
    const payload = {
      transaction_date: el('transaction_date').value,
      description: el('description').value,
      location: el('location').value,
      amount: el('amount').value,
      type: el('type').value,
      method: el('method').value,
      completed: el('completed').checked,
    };
    const res = await fetch('/api/transactions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (res.ok) {
      el('tx-form').reset();
      refresh();
      refreshHeader();
    } else {
      const err = await res.json();
      alert('Error: ' + (err.error || 'unknown'));
    }
  });
  // targets form
  const tform = el('target-form');
  if(tform){
    tform.addEventListener('submit', async e => {
      e.preventDefault();
      const date = el('target-date').value;
      const amount = Number(el('target-amount').value);
      const editId = tform.dataset.editId;
      if(editId){
        await fetch(`/api/targets/${editId}`, { method: 'PUT', headers: {'Content-Type':'application/json'}, body: JSON.stringify({date, target: amount})});
        delete tform.dataset.editId;
      } else {
        await createTarget(date, amount);
      }
      el('target-date').value=''; el('target-amount').value='';
      renderTargets();
      refreshHeader();
    });
    renderTargets();
  }
});

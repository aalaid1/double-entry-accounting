"use strict";
const get = id => document.getElementById(id);

function add(parent, tag, text) {
  const element = document.createElement(tag);
  element.textContent = text;
  parent.append(element);
  return element;
}

function download(name, text) {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([text], {type:"application/json"}));
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

let report;
async function request(payload) {
  get("status").textContent = "Calculating…";
  const response = await fetch("/report", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(payload)});
  const result = await response.json();
  if (!response.ok) throw Error(result.error);
  return result;
}

function renderCards(entries) {
  get("metrics").replaceChildren();
  for (const [label,value] of Object.entries(entries)) {
    add(add(get("metrics"), "article", label), "strong", value);
  }
}

get("export").onclick = () => {
  if (report) download("report.json", JSON.stringify(report,null,2));
};

function draw() {
  const t = report.totals;
  const views = [
    [["Date","Memo","Debit","DR","Credit","CR"], report.rows],
    [["Date","Memo","Net debit"],report.ledger[get("account").value]],
    [["Account","Debit","Credit"],report.trial],
    [["Income statement","USD"],[["Revenue",t.revenue],["Expenses",t.expenses],["Net income",t.income]]],
    [["Balance sheet","USD"],[["Assets",t.assets],["Liabilities",t.liabilities],["Closing equity",t["closing equity"]]]]
  ];
  const index = get("view").selectedIndex;
  get("account").disabled = index !== 1;
  const [columns,rows] = views[index];
  const table = get("table");
  table.replaceChildren();
  const head = table.insertRow();
  for (const name of columns) add(head,"th",name);
  rows.forEach((row,i) => {
    const line = table.insertRow();
    row.forEach((value,j) => { add(line,"td",value).dataset.label = columns[j]; });
    if (!index) {
      const remove = add(add(line,"td",""),"button","Remove");
      remove.setAttribute("aria-label", "Remove " + row[1] + " on " + row[0]);
      remove.onclick = () => update(report.rows.filter((_,j) => j !== i));
    }
  });
  if (!rows.length) add(table.insertRow(),"td","No postings.");
}

async function update(rows) {
  // Every request replaces the journal. Prevent overlapping writes from losing entries.
  if (get("entry").inert) return;
  get("entry").inert = true;
  get("table").inert = true;
  get("export").disabled = true;
  try {
    report = await request({rows});
    const t = report.totals;
    renderCards({"Net income":t.income, Assets:t.assets, Liabilities:t.liabilities, Equity:t["closing equity"]});
    if (!rows) {
      for (const id of ["dr","cr","account"])
        for (const name of Object.keys(report.chart)) add(get(id),"option",name);
      get("cr").value = "Service fees";
    }
    draw();
    get("status").textContent = "Balanced · Assets equal liabilities plus closing equity. Changes last until reload.";
  } catch {
    get("status").textContent = "Cannot post. Check the date, memo, distinct accounts and positive amount.";
  } finally {
    get("entry").inert = false;
    get("table").inert = false;
    get("export").disabled = false;
  }
}
get("entry").onsubmit = event => {
  event.preventDefault();
  if (!report) return;
  const f = Object.fromEntries(new FormData(event.target));
  update([...report.rows,[f.day,f.memo,f.dr,f.amount,f.cr,f.amount]]);
};
get("account").onchange = get("view").onchange = draw;
update();

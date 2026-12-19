"""Authenticated customer-facing account dashboard for the FastAPI application."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Callable

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.responses import HTMLResponse

from bank_account import DataSource
from banking_connector import BankingConnectorError


DASHBOARD_HTML = r'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#101a32"><title>Northstar — Accounts</title>
  <script src="https://cdn.plaid.com/link/v2/stable/link-initialize.js"></script>
  <style>
    :root{color-scheme:light;--ink:#17243d;--muted:#758198;--line:#e7ebf2;--nav:#111b34;--blue:#4169e1;--bg:#f5f7fb;--green:#16885b}
    *{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}
    .layout{min-height:100vh;display:grid;grid-template-columns:240px 1fr}.sidebar{background:var(--nav);color:white;padding:28px 18px;display:flex;flex-direction:column;gap:34px}.brand{font-weight:750;font-size:20px;letter-spacing:.2px;padding:0 12px}.brand span{color:#8ba5ff}.nav-label{padding:0 12px;color:#93a0ba;font-size:11px;text-transform:uppercase;letter-spacing:1.2px}.nav-item{padding:12px;border-radius:10px;color:#dbe2f1}.nav-item.active{background:#263556;color:#fff}.sidebar-note{margin-top:auto;color:#aab5cb;font-size:12px;padding:12px}
    main{max-width:1440px;width:100%;margin:auto;padding:36px 46px 56px}.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:30px}.eyebrow{color:var(--muted);font-size:13px}.top h1{font-size:27px;margin:3px 0 0}.user-pill{background:white;border:1px solid var(--line);border-radius:24px;padding:9px 14px;font-size:13px}
    .welcome{display:flex;justify-content:space-between;align-items:center;margin:0 0 22px}.welcome h2{font-size:19px;margin:0 0 4px}.welcome p{color:var(--muted);margin:0;font-size:13px}.button{border:0;border-radius:10px;background:var(--blue);color:white;padding:12px 17px;font-weight:650;cursor:pointer}.button:hover{background:#3457c3}.button:disabled{opacity:.55;cursor:wait}.button.secondary{color:var(--ink);background:white;border:1px solid var(--line)}
    .summary{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-bottom:22px}.card{background:white;border:1px solid var(--line);border-radius:15px;padding:20px;box-shadow:0 3px 12px rgba(28,45,82,.025)}.summary-card .label{font-size:13px;color:var(--muted)}.summary-card strong{display:block;font-size:25px;margin:9px 0 3px;letter-spacing:-.4px}.summary-card small{color:var(--muted)}
    .grid{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(320px,.85fr);gap:18px}.section-title{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px}.section-title h2{font-size:17px;margin:0}.section-title small{color:var(--muted)}.account-list{display:grid;gap:12px}.account{border:1px solid var(--line);border-radius:12px;padding:16px;display:flex;align-items:center;justify-content:space-between;gap:12px}.account-left{display:flex;align-items:center;gap:12px;min-width:0}.bank-icon{width:42px;height:42px;border-radius:12px;background:#edf1ff;color:var(--blue);display:grid;place-items:center;font-size:18px}.bank-name{font-weight:650}.sub{color:var(--muted);font-size:12px}.account-balance{text-align:right;white-space:nowrap}.account-balance strong{display:block;font-size:17px}.badge{display:inline-block;border-radius:20px;background:#e8f7f0;color:var(--green);font-size:10px;padding:3px 8px;text-transform:uppercase;letter-spacing:.4px;margin-top:3px}.badge.mock{background:#f0f2f6;color:#677286}
    .filters{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:15px 0}.filters input,.filters select{min-width:0;border:1px solid var(--line);background:#fff;border-radius:9px;padding:9px 10px;color:var(--ink)}.filters input[type=search]{flex:1;min-width:150px}.transactions{overflow:auto}.tx{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;padding:13px 0;border-bottom:1px solid #eef0f5}.tx:last-child{border:0}.tx-name{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.tx-date{font-size:12px;color:var(--muted)}.tx-amount{font-weight:650;white-space:nowrap}.positive{color:var(--green)}.empty{padding:28px 14px;text-align:center;color:var(--muted);font-size:13px}.status{min-height:20px;color:#a34530;font-size:13px;margin:8px 0}.status.ok{color:var(--green)}.notice{color:var(--muted);font-size:12px;margin-top:14px}.footer{color:var(--muted);font-size:11px;margin-top:20px}.skeleton{height:65px;background:#f1f3f8;border-radius:12px;margin-bottom:10px;animation:pulse 1.2s ease-in-out infinite alternate}@keyframes pulse{to{opacity:.55}}
    @media(max-width:900px){.layout{grid-template-columns:76px 1fr}.sidebar{padding:24px 10px;align-items:center}.brand{font-size:0;padding:0}.brand:first-letter{font-size:22px}.nav-label,.nav-item span,.sidebar-note{display:none}.nav-item{font-size:20px;width:48px;text-align:center;padding:11px 0}.grid{grid-template-columns:1fr}main{padding:28px 24px}}
    @media(max-width:600px){.layout{display:block}.sidebar{display:none}main{padding:22px 15px 38px}.top{margin-bottom:22px}.top h1{font-size:23px}.welcome{align-items:flex-start;gap:12px}.welcome .button{padding:10px 12px;white-space:nowrap;font-size:12px}.summary{grid-template-columns:1fr 1fr;gap:10px}.summary-card{padding:15px}.summary-card:first-child{grid-column:1/-1}.summary-card strong{font-size:21px}.grid{gap:12px}.card{padding:16px}.account{padding:13px}.filters{display:grid;grid-template-columns:1fr 1fr}.filters input[type=search]{grid-column:1/-1}.filters select{grid-column:1/-1}}
  </style>
</head>
<body><div class="layout">
  <aside class="sidebar"><div class="brand">north<span>star</span></div><div><div class="nav-label">Banking</div><div class="nav-item active">▦ <span>Overview</span></div></div><div class="sidebar-note">Your accounts, together.<br>Protected connection via Plaid.</div></aside>
  <main><header class="top"><div><div class="eyebrow">PERSONAL BANKING</div><h1>Account overview</h1></div><div class="user-pill">◉ &nbsp; <span id="customer-name">Customer</span></div></header>
    <section class="welcome"><div><h2>Good to see you</h2><p>Your linked accounts and recent activity in one place.</p></div><button class="button" id="connect-button">＋ &nbsp; Connect a bank</button></section>
    <div id="status" class="status" role="status" aria-live="polite"></div>
    <section class="summary"><article class="card summary-card"><span class="label">Total available balance</span><strong id="total-balance">—</strong><small>Across your connected accounts</small></article><article class="card summary-card"><span class="label">Accounts</span><strong id="account-count">—</strong><small>Connected and ready</small></article><article class="card summary-card"><span class="label">Live connections</span><strong id="live-count">—</strong><small>Securely linked with Plaid</small></article></section>
    <div class="grid"><section class="card"><div class="section-title"><h2>Your accounts</h2><small id="account-updated">Balances from your connected accounts</small></div><div id="accounts" class="account-list"><div class="skeleton"></div><div class="skeleton"></div></div><p class="notice">Account numbers are masked. Balances reflect the most recently available provider data.</p></section>
      <section class="card"><div class="section-title"><h2>Transactions</h2><small id="transaction-count"></small></div><div class="filters"><input id="search" type="search" placeholder="Search transactions" aria-label="Search transactions"><input id="from-date" type="date" aria-label="From date"><input id="to-date" type="date" aria-label="To date"><select id="account-filter" aria-label="Filter by account"><option value="all">All accounts</option></select></div><div id="transactions" class="transactions"><div class="empty">Loading account activity…</div></div></section>
    </div><p class="footer">Bank connections are handled through Plaid Link. Never share your online banking password with this app.</p>
  </main></div>
<script>
(() => {
  const $ = id => document.getElementById(id);
  const state = {accounts: [], transactions: []};
  const today = new Date();
  const dateInput = d => { const x = new Date(d); return `${x.getFullYear()}-${String(x.getMonth()+1).padStart(2,'0')}-${String(x.getDate()).padStart(2,'0')}`; };
  $('from-date').value = dateInput(new Date(today.getFullYear(), today.getMonth(), today.getDate()-30));
  $('to-date').value = dateInput(today);
  $('customer-name').textContent = document.querySelector('.user-pill').textContent.trim().replace(/^◉\s*/, '') || 'Customer';
  function money(value, currency='USD') { const number=Number(value); return new Intl.NumberFormat(undefined,{style:'currency',currency:currency||'USD'}).format(Number.isFinite(number)?number:0); }
  function node(tag, className, text) { const el=document.createElement(tag); if(className)el.className=className; if(text!==undefined)el.textContent=text; return el; }
  async function request(url, options={}) { const response=await fetch(url,{...options,headers:{'Accept':'application/json',...(options.headers||{})}}); if(!response.ok){let msg=`Request failed (${response.status})`;try{msg=(await response.json()).detail||msg}catch{} throw new Error(msg)} return response.json(); }
  function renderAccounts() {
    const host=$('accounts');host.replaceChildren();let total=0,live=0;
    if(!state.accounts.length){host.append(node('div','empty','No accounts connected yet. Use “Connect a bank” to get started.'))}
    state.accounts.forEach(a=>{total+=Number(a.balance||0);if(a.data_source==='live')live++;
      const row=node('article','account'),left=node('div','account-left'),icon=node('div','bank-icon','▤'),detail=node('div'),name=node('div','bank-name',a.bank_name||'Bank account'),sub=node('div','sub',`${a.account_type||'Account'} · •••• ${a.account_last4||'—'}`),right=node('div','account-balance'),amount=node('strong','',money(a.balance,a.currency)),badge=node('span',`badge ${a.data_source==='live'?'':'mock'}`,a.data_source==='live'?'Live':'Mock');detail.append(name,sub);left.append(icon,detail);right.append(amount,badge);row.append(left,right);host.append(row);
      const option=node('option','',`${a.bank_name||'Bank'} · •••• ${a.account_last4||'—'}`);option.value=a.account_number; $('account-filter').append(option);
    });
    $('total-balance').textContent=money(total);$('account-count').textContent=state.accounts.length;$('live-count').textContent=live;
  }
  function renderTransactions() {
    const host=$('transactions');host.replaceChildren();const q=$('search').value.trim().toLowerCase(),from=$('from-date').value,to=$('to-date').value,account=$('account-filter').value;
    const filtered=state.transactions.filter(t=>{const name=(t.name||t.transaction_type||'Transaction').toLowerCase(),date=t.posted_on||t.created_at?.slice(0,10)||'';return (!q||name.includes(q))&&(!from||date>=from)&&(!to||date<=to)&&(account==='all'||t.account_number===account)}).sort((a,b)=>(b.posted_on||b.created_at||'').localeCompare(a.posted_on||a.created_at||''));
    $('transaction-count').textContent=filtered.length?`${filtered.length} shown`:'';
    if(!filtered.length){host.append(node('div','empty',state.transactions.length?'No transactions match these filters.':'No transaction history is available for this date range.'));return}
    filtered.forEach(t=>{const row=node('div','tx'),detail=node('div'),title=node('div','tx-name',t.name||t.transaction_type||'Transaction'),when=node('div','tx-date',`${t.posted_on||t.created_at?.slice(0,10)||'Date unavailable'}${t.pending?' · Pending':''}`),value=Number(t.amount||0),amount=node('div',`tx-amount ${t.transaction_type==='deposit'||value<0?'positive':''}`,money(Math.abs(value),t.iso_currency_code||'USD'));detail.append(title,when);row.append(detail,amount);host.append(row)});
  }
  async function load() {
    $('status').textContent='';
    try {const params=new URLSearchParams({start_date:$('from-date').value,end_date:$('to-date').value});const data=await request(`/dashboard/data?${params}`);state.accounts=data.accounts||[];state.transactions=data.transactions||[];renderAccounts();renderTransactions();if(data.transaction_warning)$('status').textContent=data.transaction_warning;}
    catch(e){$('accounts').replaceChildren(node('div','empty',e.message));$('transactions').replaceChildren(node('div','empty','Sign in to load account activity.'));$('status').textContent=e.message;}
  }
  ['search','from-date','to-date','account-filter'].forEach(id=>$(id).addEventListener(id==='search'?'input':'change',()=>{if(id==='from-date'||id==='to-date')load();else renderTransactions()}));
  $('connect-button').addEventListener('click',async()=>{const button=$('connect-button');button.disabled=true;$('status').textContent='Preparing secure bank connection…';try{const {link_token}=await request('/banking/link-token',{method:'POST'});if(!window.Plaid){throw new Error('Plaid Link could not load. Check your connection and try again.')};const handler=window.Plaid.create({token:link_token,onSuccess:async(publicToken)=>{try{$('status').textContent='Securely connecting your account…';await request('/banking/accounts',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({public_token:publicToken})});$('status').className='status ok';$('status').textContent='Bank connected successfully.';await load()}catch(e){$('status').textContent=e.message}finally{button.disabled=false}},onExit:()=>{button.disabled=false;$('status').textContent='Bank connection cancelled.'}});handler.open()}catch(e){$('status').textContent=e.message;button.disabled=false}});
  load();
})();
</script></body></html>'''


def register_dashboard(
    application: FastAPI,
    authenticated_user: Callable[..., Any],
    connector_factory: Callable[[FastAPI], Any],
    unavailable_error: type[Exception],
) -> None:
    """Install the dashboard routes without changing the existing API surface."""

    @application.get("/dashboard", response_class=HTMLResponse, include_in_schema=False)
    def dashboard_page(user_id: str = Depends(authenticated_user)) -> HTMLResponse:
        return HTMLResponse(
            DASHBOARD_HTML,
            headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
        )

    @application.get("/dashboard/data", include_in_schema=False)
    def dashboard_data(
        start_date: date | None = Query(default=None),
        end_date: date | None = Query(default=None),
        user_id: str = Depends(authenticated_user),
    ) -> dict[str, Any]:
        end = end_date or date.today()
        start = start_date or (end - timedelta(days=30))
        if start > end:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="start_date must be on or before end_date")

        records = application.state.store.list_accounts(user_id)
        accounts: list[dict[str, Any]] = []
        transactions: list[dict[str, Any]] = []
        warning: str | None = None
        for record in records:
            number = record.account_number
            accounts.append({
                "account_number": number,
                "account_last4": number[-4:],
                "account_type": record.account_type,
                "balance": f"{record.balance:.2f}",
                "currency": "USD",
                "bank_name": record.bank_name,
                "status": record.status.value,
                "data_source": record.data_source.value,
            })
            if record.data_source == DataSource.LIVE:
                try:
                    connector = connector_factory(application)
                    results = connector.get_transaction_history(
                        record.provider_item_id or "",
                        start_date=start,
                        end_date=end,
                        account_id=record.provider_account_id,
                    )
                    transactions.extend({
                        "transaction_id": item.transaction_id,
                        "account_number": number,
                        "name": item.merchant_name or item.name,
                        "amount": f"{item.amount:.2f}",
                        "posted_on": item.posted_on.isoformat(),
                        "pending": item.pending,
                        "iso_currency_code": item.iso_currency_code or "USD",
                    } for item in results)
                except unavailable_error:
                    warning = "Live transaction history is temporarily unavailable; showing available local activity."
                except BankingConnectorError:
                    warning = "A bank could not return transaction history right now. Try again shortly."
            else:
                for item in application.state.store.list_transactions(user_id, number):
                    if start <= item.created_at.date() <= end:
                        transactions.append({
                            "transaction_id": item.transaction_id,
                            "account_number": number,
                            "transaction_type": item.transaction_type,
                            "amount": f"{item.amount:.2f}",
                            "created_at": item.created_at.isoformat(),
                        })
        transactions.sort(key=lambda item: item.get("posted_on") or item.get("created_at", ""), reverse=True)
        return {"accounts": accounts, "transactions": transactions, "transaction_warning": warning}

const fmt = (n) => n == null || n === '' ? '—' : Number(n).toLocaleString('id-ID', {maximumFractionDigits:2});
let rows = [];
const colors = ['#315c46','#66866a','#c49a5b','#9a7652','#a9b99a','#6d8c82','#d5bd8a'];

async function loadData(){
  try {
    const res = await fetch('./data.json');
    if(!res.ok) throw new Error('data.json belum dapat dibaca');
    const json = await res.json();
    rows = json.data || [];
    const note = json.metadata?.catatan || 'Data dimuat dari data.json.';
    document.getElementById('dataNote').textContent = note;
  } catch(err) {
    document.getElementById('dataNote').textContent = 'Data belum berhasil dimuat. Pastikan data.json ikut diunggah ke repository GitHub.';
    rows = [];
  }
  renderDashboard();
}
function renderDashboard(){
  const districts = rows.filter(r => r.level_data === 'KABUPATEN');
  const total = key => districts.reduce((s,r)=>s+(Number(r[key])||0),0);
  document.getElementById('totalArea').innerHTML = `${fmt(total('luas_total_ha'))} <small>ha</small>`;
  document.getElementById('totalTM').innerHTML = `${fmt(total('luas_tm_ha'))} <small>ha</small>`;
  document.getElementById('totalProd').innerHTML = `${fmt(total('produksi_ton'))} <small>ton</small>`;
  drawCharts(districts); renderTable();
}
function drawCharts(d){
  const labels=d.map(x=>x.kabupaten);
  const base={responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:{backgroundColor:'#17392f',padding:12,titleFont:{family:'DM Sans'},bodyFont:{family:'DM Sans'}}}};
  new Chart(document.getElementById('productionChart'),{type:'bar',data:{labels,datasets:[{data:d.map(x=>x.produksi_ton),backgroundColor:colors.slice(0,d.length),borderRadius:5,maxBarThickness:42}]},options:{...base,indexAxis:'y',scales:{x:{grid:{color:'#eeece4'},border:{display:false},ticks:{font:{size:10},callback:v=>fmt(v)}},y:{grid:{display:false},border:{display:false},ticks:{font:{size:10}}}}}});
  new Chart(document.getElementById('areaChart'),{type:'bar',data:{labels,datasets:[{label:'Luas total',data:d.map(x=>x.luas_total_ha),backgroundColor:'#66866a',borderRadius:3},{label:'Luas TM',data:d.map(x=>x.luas_tm_ha),backgroundColor:'#c9a15e',borderRadius:3}]},options:{...base,scales:{x:{grid:{display:false},border:{display:false},ticks:{font:{size:9}}},y:{grid:{color:'#eeece4'},border:{display:false},ticks:{font:{size:9},callback:v=>fmt(v)}}},plugins:{...base.plugins,legend:{display:true,position:'bottom',labels:{usePointStyle:true,boxWidth:7,font:{size:9},color:'#788176'}}}}});
  new Chart(document.getElementById('shareChart'),{type:'doughnut',data:{labels,datasets:[{data:d.map(x=>x.produksi_ton),backgroundColor:colors,borderWidth:3,borderColor:'#fffefa',hoverOffset:6}]},options:{responsive:true,maintainAspectRatio:false,cutout:'73%',plugins:{legend:{position:'bottom',labels:{usePointStyle:true,boxWidth:7,padding:14,font:{size:9},color:'#788176'}},tooltip:base.plugins.tooltip}}});
}
function renderTable(){
 const q=document.getElementById('searchInput').value.toLowerCase();const level=document.getElementById('levelFilter').value;
 const filtered=rows.filter(r=>(level==='ALL'||r.level_data===level)&&[r.kabupaten,r.kecamatan,r.level_data].filter(Boolean).join(' ').toLowerCase().includes(q));
 document.getElementById('rowCount').textContent=`${filtered.length} baris`;
 document.getElementById('dataRows').innerHTML=filtered.map(r=>`<tr><td>${r.kecamatan?`${r.kecamatan}, `:''}${r.kabupaten||'—'}</td><td><span class="level-tag">${r.level_data||'—'}</span></td><td>${r.tahun??'—'}</td><td>${fmt(r.luas_total_ha)}</td><td>${fmt(r.luas_tm_ha)}</td><td>${fmt(r.produksi_ton)}</td></tr>`).join('')||'<tr><td colspan="6">Tidak ada data yang cocok.</td></tr>';
}
document.getElementById('searchInput').addEventListener('input',renderTable);
document.getElementById('levelFilter').addEventListener('change',renderTable);
loadData();

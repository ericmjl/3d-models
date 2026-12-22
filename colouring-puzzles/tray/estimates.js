const estimates=[[16428,178.73],[9827,134.75],[7750,111.04]];
function duration(seconds){
 const minutes=Math.round(seconds/60);
 return Math.floor(minutes/60)+' h '+String(minutes%60).padStart(2,'0')+' min';
}
estimates.forEach(([s,g],i)=>document.getElementById('est'+i).textContent=duration(s)+' · '+Math.round(g)+' g');
function summary(){
 const n=Number(document.getElementById('qty').value);
 const lid=Number(document.getElementById('cover').checked);
 const qty=[1,n-1,lid];
 const total=j=>estimates.reduce((a,b,i)=>a+b[j]*qty[i],0);
 const height=12.4+(n-1)*8.8+(lid?4:2.2);
 document.getElementById('summary').textContent='1 bottom + '+(n-1)+' middle '+(n===2?'tray':'trays')+(lid?' + 1 lid':'')+' · '+height.toFixed(1)+' mm high · '+duration(total(0))+' · '+Math.round(total(1))+' g PLA';
}
for(const id of ['qty','cover'])document.getElementById(id).addEventListener('input',summary);
summary();

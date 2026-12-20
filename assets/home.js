const tones=[
 ['#e1f0e8','#17665c'],['#e3edf8','#365f8b'],['#f4ead5','#876128'],
 ['#eee7f6','#654a82'],['#e1eef3','#31677d'],['#f6e5df','#8a4f3c'],
 ['#e5eedb','#496a37'],['#e3e9f5','#435d88'],['#f6e8d9','#87552e'],
 ['#e3f0e8','#28664a'],['#ebe5f8','#604c88'],['#f3e9cf','#825d1e']
];
loadLibrary().then(({rows,groups,paths})=>{
 const host=$('tiles');
 groups.forEach((g,i)=>{
  const a=link('', 'domain.html?category='+i,'domain-tile');
  const [tint,tone]=tones[i%tones.length];
  a.style.setProperty('--tint',tint);a.style.setProperty('--tone',tone);
  const symbol=make('span',undefined,'domain-icon');symbol.setAttribute('aria-hidden','true');symbol.append(icon(paths[i]));
  const arrow=make('span','‹','mini-arrow');arrow.setAttribute('aria-hidden','true');
  a.append(symbol,make('strong',g),make('small',rows.filter(r=>r.cat===i).length+' مرجع'),arrow);
  host.append(a);
 });
}).catch(e=>$('tiles').textContent=e.message);

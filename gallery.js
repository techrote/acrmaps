"use strict";
(() => {
  const catalogue=window.ACR_CATALOGUE, all=catalogue.entries, $=id=>document.getElementById(id);
  const fields=["category","batch","tag","stage"], stageLabel={reference:"Reference",concept:"Concept",commissioned:"Commissioned",wip:"Work in progress",complete:"Completed"};
  let activeId=null, visible=[];
  const el=(tag,cls,txt)=>{let node=document.createElement(tag);if(cls)node.className=cls;if(txt!=null)node.textContent=txt;return node;};
  const link=(label,url,newTab=false,download=false)=>{let a=el("a","",label);a.href=url;if(newTab){a.target="_blank";a.rel="noopener";}if(download)a.download="";return a;};
  const match=(v,q)=>String(v??"").toLowerCase().includes(q);
  function setOptions(field, values){for(const v of [...new Set(values)].sort()){let op=el("option","",field==="stage"?(stageLabel[v]||v):v);op.value=v;$(field).append(op);}}
  setOptions("category",all.map(x=>x.category));setOptions("batch",all.map(x=>x.batch));setOptions("tag",all.flatMap(x=>x.tags));setOptions("stage",all.map(x=>x.stage));
  $("total-count").textContent=all.length.toLocaleString();
  function render(){
    const terms=$("search").value.trim().toLowerCase().split(/\s+/).filter(Boolean), category=$("category").value,batch=$("batch").value,tag=$("tag").value,stage=$("stage").value,order=$("sort").value;
    visible=all.filter(v=>(!category||v.category===category)&&(!batch||v.batch===batch)&&(!tag||v.tags.includes(tag))&&(!stage||v.stage===stage)&&terms.every(q=>[v.id,v.title,v.description,v.category,v.batch,v.stage,v.date,...v.tags].some(x=>match(x,q))));
    visible.sort(order==="title"?((a,b)=>a.title.localeCompare(b.title)):order==="id"?((a,b)=>a.id.localeCompare(b.id)):((a,b)=>b.date.localeCompare(a.date)||b.id.localeCompare(a.id)));
    const grid=$("gallery");grid.replaceChildren();$("results").textContent=visible.length+" of "+all.length+" images";$("empty").hidden=visible.length!==0;
    for(const v of visible){
      const card=el("article","card");card.dataset.id=v.id;
      const photo=el("button","card-photo");photo.type="button";photo.setAttribute("aria-label","View "+v.title);photo.addEventListener("click",()=>show(v.id));const img=el("img");img.loading="lazy";img.src=v.thumbnail;img.alt=v.title;img.width=v.width;img.height=v.height;photo.append(img);card.append(photo);
      const content=el("section","card-content"), head=el("div","card-top");head.append(el("span","id",v.id),el("span","stage "+v.stage,stageLabel[v.stage]||v.stage));content.append(head,el("h2","",v.title),el("p","",v.description));
      const tags=el("div","tags");for(const tag of v.tags){let b=el("button","tag",tag);b.type="button";b.addEventListener("click",()=>{$("tag").value=tag;render();});tags.append(b);}
      content.append(tags);card.append(content);const meta=el("div","card-meta");meta.append(el("span","",v.width+"×"+v.height),link("Original ↗",v.image,true));if(v.prompt)meta.append(link("Prompt ↗",v.prompt,true));for(const w of v.work??[])meta.append(link(w.label,w.path,true));card.append(meta);grid.append(card);
    }
    if(activeId&&$("detail").open&&!visible.some(x=>x.id===activeId)) $("detail").close();
  }
  function show(id){
    const v=all.find(x=>x.id===id);if(!v)return;
    activeId=id;$("detail-id").textContent=v.id+" · "+v.category+" · "+(stageLabel[v.stage]||v.stage);$("detail-title").textContent=v.title;$("detail-img").src=v.image;$("detail-img").alt=v.title;$("detail-img-link").href=v.image;$("detail-description").textContent=v.description;
    $("detail-meta").textContent=v.width+" × "+v.height+" native · "+(v.bytes/(1024*1024)).toFixed(2)+" MiB · "+v.date+" · "+v.batch;
    const actions=$("detail-links");actions.replaceChildren(link("Open original ↗",v.image,true),link("Download PNG",v.image,false,true));
    if(v.prompt)actions.append(link("Generation receipt ↗",v.prompt,true));else actions.append(el("span","micro","Original reference; exact prompt not recovered"));
    for(const w of v.work??[])actions.append(link(w.label,w.path,true));for(const r of v.reference_ids??[]){const b=el("button","", "Reference "+r);b.type="button";b.onclick=()=>show(r);actions.append(b);}
    $("detail-caption").textContent="SHA-256: "+v.sha256;const i=visible.findIndex(x=>x.id===id);$("prev").disabled=i<=0;$("next").disabled=i<0||i>=visible.length-1;
    if(!$("detail").open)$("detail").showModal();history.replaceState(null,"","#"+id);
  }
  function step(n){const i=visible.findIndex(x=>x.id===activeId);if(i+n>=0&&i+n<visible.length)show(visible[i+n].id);}
  for(const field of fields.concat("sort"))$(field).addEventListener("change",render);$("search").addEventListener("input",render);
  $("size").addEventListener("input",()=>document.documentElement.style.setProperty("--size",$("size").value+"px"));
  $("reset").onclick=()=>{$("search").value="";for(const field of fields)$(field).value="";$("sort").value="newest";render();};
  $("close").onclick=()=>$("detail").close();$("next").onclick=()=>step(1);$("prev").onclick=()=>step(-1);$("detail").addEventListener("close",()=>{activeId=null;history.replaceState(null,"",location.pathname+location.search);});
  $("detail").addEventListener("click",e=>{if(e.target===$("detail")){const a=$("detail").getBoundingClientRect();if(e.clientX<a.left||e.clientX>a.right||e.clientY<a.top||e.clientY>a.bottom)$("detail").close();}});
  $("detail").addEventListener("keydown",e=>{if(e.key==="ArrowLeft"){e.preventDefault();step(-1);}if(e.key==="ArrowRight"){e.preventDefault();step(1);}});
  function openHash(){const id=location.hash.slice(1);if(all.some(x=>x.id===id))show(id);}
  window.addEventListener("hashchange",openHash);render();openHash();
})();

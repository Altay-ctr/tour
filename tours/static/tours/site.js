document.addEventListener('DOMContentLoaded',()=>{
  const filters=[...document.querySelectorAll('.filter')];
  const cards=[...document.querySelectorAll('.tour-card')];
  filters.forEach(button=>button.addEventListener('click',()=>{
    filters.forEach(item=>item.classList.toggle('active',item===button));
    const selected=button.dataset.filter;
    cards.forEach(card=>card.hidden=selected!=='all'&&!card.dataset.categories.trim().split(/\s+/).includes(selected));
  }));
  document.querySelectorAll('.tour-book').forEach(button=>button.addEventListener('click',()=>{
    const select=document.querySelector('#tour-select');
    if(select){select.value=button.dataset.tour;document.querySelector('#booking').scrollIntoView({behavior:'smooth'});}
  }));
  document.querySelectorAll('.save-tour').forEach(button=>button.addEventListener('click',()=>{
    const saved=button.classList.toggle('saved');button.textContent=saved?'♥':'♡';button.setAttribute('aria-pressed',String(saved));
  }));
});

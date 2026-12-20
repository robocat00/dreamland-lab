'use strict';
const cards=[...document.querySelectorAll('.card')], chips=[...document.querySelectorAll('.chip')], search=document.querySelector('#search'),count=document.querySelector('#visible-count'),empty=document.querySelector('#empty');
let category='전체';
function update(){
  const q=search.value.trim().toLocaleLowerCase();let visible=0;
  for(const card of cards){const ok=(category==='전체'||card.dataset.category===category)&&(!q||card.textContent.toLocaleLowerCase().includes(q));card.hidden=!ok;if(ok)visible++;}
  count.textContent=visible+'개 작품';empty.hidden=visible!==0;
}
for(const button of chips)button.addEventListener('click',()=>{category=button.dataset.category;for(const chip of chips)chip.setAttribute('aria-pressed',String(chip===button));update()});
search.addEventListener('input',update);update();

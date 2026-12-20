'use strict';
const area=document.getElementById('stage'),frame=document.getElementById('frame'),btn=document.getElementById('fullscreen'),open=document.getElementById('open-app');
btn.addEventListener('click',async()=>{
  try {if(document.fullscreenElement){await document.exitFullscreen();return;}if(!area.requestFullscreen){location.href=open.href;return;}await area.requestFullscreen();frame.focus();}
  catch{location.href=open.href;}
});
document.addEventListener('fullscreenchange',()=>{btn.textContent=document.fullscreenElement?'전체화면 종료':'전체화면'});

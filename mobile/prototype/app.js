const lines=[
  "¿Ya terminaste de mirarme o qué?",
  "Sistema estable. Qué aburrimiento.",
  "No estoy perdido. Estoy explorando.",
  "Te vi tocar la pantalla. No disimules.",
  "CRX:// anomalía detectada... ah, eras tú.",
  "Puedo ayudarte. No prometo hacerlo con entusiasmo."
];
let index=0;let alt=false;
const bubble=document.querySelector("#bubble");
const message=document.querySelector("#message");
const pet=document.querySelector("#pet");
function speak(){
  index=(index+1)%lines.length;
  bubble.textContent=lines[index];
  message.textContent=lines[index];
  pet.classList.remove("glitch");void pet.offsetWidth;pet.classList.add("glitch");
}
pet.addEventListener("click",speak);
document.querySelector("#talk").addEventListener("click",speak);
document.querySelector("#theme").addEventListener("click",()=>{
  alt=!alt;document.body.classList.toggle("alt",alt);
  bubble.textContent=alt?"VIGILIA // protocolo verde activo.":"GLITCH // volví a mi configuración original.";
});
document.querySelector("#assistant").addEventListener("click",()=>{
  bubble.textContent="Módulo asistente: en desarrollo. Primero necesito aprender a vivir aquí.";
  message.textContent=bubble.textContent;
});
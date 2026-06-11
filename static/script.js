function sendMessage(){

let msg =
document.getElementById("message").value;

if(msg.trim()==""){
return;
}

let box =
document.getElementById("chat-box");

box.innerHTML +=
`<div class="user">${msg}</div>`;

fetch('/chat',{

method:'POST',

headers:{
'Content-Type':'application/json'
},

body:JSON.stringify({
message:msg
})

})

.then(response=>response.json())

.then(data=>{

box.innerHTML +=
`<div class="bot">${data.response}</div>`;

box.scrollTop =
box.scrollHeight;

});

document.getElementById("message").value="";
}
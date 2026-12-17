const longurl=document.getElementById("long-url");
const shorten=document.getElementById("shorten-btn");
const result=document.getElementById("result");

shorten.addEventListener("click",async function()
{

    const response=await fetch("/shorten",{
        method:"POST",
        headers:{
            "Content-Type":"application/json"
        },
        body:JSON.stringify({
            long_url:longurl.value
        })
    });
    const data=await response.json();
        if (!response.ok) {
        if (typeof data.detail === "string") {
            result.textContent = data.detail;
        } else {
            result.textContent = "Please enter a valid URL";
        }
        return;
    }
    const link = document.createElement("a");
    link.href = data.shorten_url;
    link.textContent = data.shorten_url;
    link.target = "_blank";
    result.textContent = "";
    result.appendChild(link);
    
});
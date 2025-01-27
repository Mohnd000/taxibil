//test
let sequence = [1, 4, 7, 5, 2, 4, 6, 3]; // Ordning att följa
let currentIndex = 0;
let intervalId; // Store the interval ID to manage it
//video
let socket;
const raspberryPiIP = '10.42.0.1';
const port = 9001; 
let speed = 0;
let distance = 0;
let angle = 0;
let acceleration = 0;
let drive = 0;
let theta = 0;
let control = 0;
let currentposition = "";
const slider = document.querySelector("#switch input");

//Skickar route från textraden och submitknapp
const path = document.getElementById("inputText");
const submit_button = document.getElementById("submitButton");


socket = new WebSocket(`ws://${raspberryPiIP}:${port}`);

socket.onopen = function () {
   console.log("Connected to WebSocket server");
};

socket.onmessage = function (event) {
   try {
       let data;
       try {
           data = JSON.parse(event.data);
           if (data.id == "data_packet") {
               drive = data.drive
               if (drive == 0) {
                   slider.checked = false;
               }
               else {
                   slider.checked = true;
               }
               currentposition = data.currentposition
               document.getElementById("speed").innerHTML = `<b>Speed:</b> ${data.speed}`;
               document.getElementById("distance").innerHTML = `<b>Distance:</b> ${data.distance}`;
               document.getElementById("angle").innerHTML = `<b>Angle:</b> ${data.angle}`;
               document.getElementById("acceleration").innerHTML = `<b>Acceleration:</b> ${data.acceleration}`;
               document.getElementById("drive").innerHTML = `<b>Drive:</b> ${data.drive}`;
               document.getElementById("theta").innerHTML = `<b>Theta:</b> ${data.theta}`;
               document.getElementById("control").innerHTML = `<b>Control:</b> ${data.control}`;

           }
       }
       catch (e) {
       let image_blob = new Blob([event.data], {type:'image/jpeg'});
       let buffer = document.getElementById("image_buffer");
       buffer.src = URL.createObjectURL(image_blob);

       buffer.onload = function () {
           requestAnimationFrame(() => {
               let current_image = document.getElementById("image_current");
               current_image.src = buffer.src;
               buffer.src = ""; // Clear the buffer
           });
       };
   }
   } 
   catch (error) {
       console.error("Error parsing message:", error);
   }
};

socket.onclose = function () {
   console.log("WebSocket connection closed");
};

socket.onerror = function (error) {
   console.error("WebSocket error:", error);
};


function send_command(command) {
   if (socket && socket.readyState === WebSocket.OPEN) {
       socket.send(command);
       console.log(`Command sent: ${command}`);
   } else {
       console.warn("WebSocket is not open. Unable to send command.");
   }
}

function loopAndChangeColor() {

   slider.addEventListener("change", () => {
       if (slider.checked) {
           // Reset index and start the sequence
           currentIndex = 0;
           send_command("auto");
           startSequence();
       } else {
           // Stop the sequence
           send_command("manual");
           stopSequence();
           console.log("manual sent")
           resetColors();
       }
   });
}

function startSequence() {
   intervalId = setInterval(() => {
       //const kommodul = sequence[currentIndex]; // Get the current value from the sequence
       changeColor(currentposition); // Call the function with the current value
       currentIndex++;
       if (currentIndex >= sequence.length) currentIndex = 0; // Reset to the start
   }, 500); // Change color every 500 milliseconds
}

function stopSequence() {
   clearInterval(intervalId); // Clear the interval
}

function resetColors() {
   const boxes = document.querySelectorAll(".boxes div");
   boxes.forEach(box => (box.style.backgroundColor = "#ffffff")); // Reset box colors
}

function changeColor(currentposition) {
    resetColors(); // Reset colors first
    currentposition=currentposition.slice(0,2)
    // Change color based on kommodul
    const box = document.getElementById(`box${currentposition}`);
    if (box) box.style.backgroundColor = "#00ff00";
}

const keyboard_handler = (event) => {
   switch (event.key.toLowerCase()) {
       case "w": 
           send_command("forward");
           console.log("forward");
           break;
       case "s":
           send_command("brake");
           console.log("brake");
           break;
       case "n":
           send_command("neutral");
           console.log("neutral");
           break;
       case "q": 
           send_command("forward_left");
           console.log("forward_left");
           break;
       case "e":
           send_command("forward_right");
           console.log("forward_right");
           break;
       default:
           console.log(`Unhandled key: ${event.key}`);
   }
};

path.addEventListener('focus', document.removeEventListener("keydown", keyboard_handler));

path.addEventListener('blur', document.addEventListener("keydown", keyboard_handler));

submit_button.addEventListener("click", () => {
   string_to_send = "JSON>" + path.value;
   send_command(string_to_send)
});

// Initialize when the page loads
window.onload = loopAndChangeColor;




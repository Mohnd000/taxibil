let socket;
const raspberryPiIP = '10.255.196.194';
const port = 9001; 
socket = new WebSocket(`ws://${raspberryPiIP}:${port}`);

socket.onopen = function () {
    console.log("Connected to WebSocket server");
};

socket.onmessage = function (event) {
    try {
        const data = JSON.parse(event.data);
        console.log("Data received:", data);

        document.getElementById("speed").innerText = `Speed: ${data.speed}`;
        document.getElementById("distance").innerText = `Distance: ${data.distance}`;
        document.getElementById("angle").innerText = `Angle: ${data.angle}`;
        document.getElementById("acceleration").innerText = `Acceleration: ${data.acceleration}`;
        document.getElementById("drive").innerText = `Drive: ${data.drive}`;
        document.getElementById("theta").innerText = `Theta: ${data.theta}`;
        document.getElementById("control").innerText = `Control: ${data.control}`;
        
        if (data.image) {
            document.getElementById("image").src = `data:image/jpeg;base64,${data.image}`;
        }
    } catch (error) {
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

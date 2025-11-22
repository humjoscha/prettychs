<?php
// Replace these with your actual credentials
$host = 'mysql-prettybooking.prettychs.com;
$dbname = 'prettybooking';
$username = 'hchavez59';
$password = 'Gemelas-1001';

// Connect to MySQL
$conn = new mysqli($host, $username, $password, $dbname);

// Check connection
if ($conn->connect_error) {
  die("Connection failed: " . $conn->connect_error);
}

// Sanitize and collect form data
$name = $_POST['name'];
$email = $_POST['email'];
$service = $_POST['service'];
$date = $_POST['appointment_date'];
$time = $_POST['appointment_time'];
$notes = $_POST['notes'];

// Prepare SQL statement
$stmt = $conn->prepare("INSERT INTO bookings (name, email, service, appointment_date, appointment_time, notes) VALUES (?, ?, ?, ?, ?, ?)");
$stmt->bind_param("ssssss", $name, $email, $service, $date, $time, $notes);

// Execute and confirm
if ($stmt->execute()) {
  echo "✅ Appointment booked successfully!";
} else {
  echo "❌ Error: " . $stmt->error;
}

$stmt->close();
$conn->close();
?>
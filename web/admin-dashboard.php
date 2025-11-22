<?php
// Database credentials
$host = 'mysql-prettybooking.prettychs.com';
$dbname = 'prettybooking';
$username = 'hchavez11';
$password = 'Gemelas-1000';

// Connect to MySQL
$conn = new mysqli($host, $username, $password, $dbname);
if ($conn->connect_error) {
  die("Connection failed: " . $conn->connect_error);
}

// Fetch bookings
$sql = "SELECT * FROM bookings ORDER BY appointment_date, appointment_time";
$result = $conn->query($sql);

// Display results
echo "<h2>PrettyCHS Booking Dashboard</h2>";
echo "<table border='1' cellpadding='8'>";
echo "<tr><th>Name</th><th>Email</th><th>Service</th><th>Date</th><th>Time</th><th>Notes</th><th>Submitted</th></tr>";

while ($row = $result->fetch_assoc()) {
  echo "<tr>";
  echo "<td>" . htmlspecialchars($row['name']) . "</td>";
  echo "<td>" . htmlspecialchars($row['email']) . "</td>";
  echo "<td>" . htmlspecialchars($row['service']) . "</td>";
  echo "<td>" . $row['appointment_date'] . "</td>";
  echo "<td>" . $row['appointment_time'] . "</td>";
  echo "<td>" . htmlspecialchars($row['notes']) . "</td>";
  echo "<td>" . $row['created_at'] . "</td>";
  echo "</tr>";
}

echo "</table>";
$conn->close();
?>
<?php
$host = "ldb3003-vip.lsh.tampa.hostway";
$db   = "prettychs";
$user = "prettychs01db";
$pass = "S1mpL3@gooD";

$conn = new mysqli($host, $user, $pass, $db);
if ($conn->connect_error) {
    die("Connection failed: " . $conn->connect_error);
}
?>
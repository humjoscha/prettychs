<?php
session_start();
if (!isset($_SESSION["client_id"])) {
    header("Location: login.html");
    exit;
}
?>

<h2>Welcome, <?php echo htmlspecialchars($_SESSION["fullname"]); ?>!</h2>
<p>This is your client dashboard.</p>
<a href="logout.php">Logout</a>
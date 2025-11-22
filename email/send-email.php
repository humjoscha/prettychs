<?php
ini_set('display_errors', 1);
ini_set('display_startup_errors', 1);
error_reporting(E_ALL);
use PHPMailer\PHPMailer\PHPMailer;
use PHPMailer\PHPMailer\Exception;

require 'PHPMailer.php';
require 'SMTP.php';
require 'Exception.php';

if ($_SERVER["REQUEST_METHOD"] === "POST") {
    $name    = htmlspecialchars($_POST["name"]);
    $email   = filter_var($_POST["email"], FILTER_SANITIZE_EMAIL);
    $message = htmlspecialchars($_POST["message"]);

    $file     = $_FILES["attachment"];
    $filename = basename($file["name"]);
    $filetype = mime_content_type($file["tmp_name"]);
    $filesize = $file["size"];

    if ($filesize > 5 * 1024 * 1024) {
        die("File too large. Max size is 5MB.");
    }

    $allowed = ["application/pdf", "image/jpeg", "image/png"];
    if (!in_array($filetype, $allowed)) {
        die("Invalid file type. Only PDF, JPG, and PNG allowed.");
    }

    $mail = new PHPMailer(true);

    try {
        // SMTP settings
        $mail->isSMTP();
        $mail->Host = 'mobile.charter.net';
        $mail->SMTPAuth   = true;
        $mail->Username   = 'admin@prettychs.com';
		$mail->Password   = '1Mpo$$ibl3Pass'; // Actual email password
        $mail->SMTPSecure = PHPMailer::ENCRYPTION_SMTPS;
        $mail->Port       = 465;
		$mail->SMTPOptions = [
          'ssl' => [
            'verify_peer'       => false,
            'verify_peer_name'  => false,
            'allow_self_signed' => true
          ]
        ];

        // Email headers
        $mail->setFrom('admin@prettychs.com', 'PrettyCHS');
        $mail->addAddress('admin@prettychs.com');
        $mail->addReplyTo($email, $name);

        // Email content
        $mail->Subject = "New Contact Form Submission from $name";
        $mail->Body    = "Name: $name\nEmail: $email\nMessage:\n$message";

        // Attachment
        $mail->addAttachment($file["tmp_name"], $filename);

        $mail->send();
        echo "Message sent successfully!";
    } catch (Exception $e) {
        echo "Message could not be sent. Mailer Error: {$mail->ErrorInfo}";
    }
} else {
    echo "Invalid request.";
}
?>
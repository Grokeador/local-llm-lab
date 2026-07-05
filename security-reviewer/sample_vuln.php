<?php
// File di TEST con vulnerabilita' piantate apposta (NON usare in produzione).
// Serve solo a verificare che il revisore le riconosca.

$db_password = "SuperSecret123";                       // credenziale hardcoded

$conn = mysqli_connect("localhost", "root", $db_password, "hamburgueria");

// input utente NON sanificato
$id = $_GET['id'];
$result = mysqli_query($conn, "SELECT * FROM pedidos WHERE id = " . $id);   // SQL injection

echo "Bem-vindo, " . $_GET['nome'];                    // XSS (output non escapato)

$page = $_GET['page'];
include($page . ".php");                                // file inclusion

system("ping -c 1 " . $_GET['host']);                   // command injection

$senha_hash = md5($_POST['senha']);                     // crypto debole per password

ini_set('display_errors', 1);                           // errori esposti all'utente
?>

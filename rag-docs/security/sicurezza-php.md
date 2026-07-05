# PHP sicuro — pattern corretti per i compiti comuni

## Query SQL — SQL injection
Sempre PDO con prepared statement. Mai concatenare `$_GET`/`$_POST` nella query.

```php
$pdo = new PDO('mysql:host=localhost;dbname=app;charset=utf8mb4', $user, $pass, [
    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
]);
$stmt = $pdo->prepare('SELECT * FROM users WHERE name = :name');
$stmt->execute(['name' => $nome]);
$user = $stmt->fetch(PDO::FETCH_ASSOC);
// MAI: $pdo->query("SELECT * FROM users WHERE name = '$nome'");
```

## Password — hash e verifica
Mai in chiaro, mai md5()/sha1(). Funzioni native:

```php
$hash = password_hash($password, PASSWORD_DEFAULT);   // registrazione
if (password_verify($password, $hash)) { /* login ok */ }
```

## Output HTML — XSS (cross-site scripting)
Ogni dato dell'utente stampato in pagina va escapato:

```php
echo htmlspecialchars($commento, ENT_QUOTES, 'UTF-8');
```

## CSRF — form protetti da token
```php
// generazione (in sessione)
$_SESSION['csrf'] = bin2hex(random_bytes(32));
// verifica al submit
if (!hash_equals($_SESSION['csrf'], $_POST['csrf'] ?? '')) { http_response_code(403); exit; }
```

## Upload di file
- Whitelist delle estensioni/tipi consentiti, mai blacklist.
- Rinominare il file (mai usare il nome originale per il percorso).
- Salvare FUORI dalla web root o impedire l'esecuzione.

```php
$ok = ['jpg', 'png', 'pdf'];
$ext = strtolower(pathinfo($_FILES['f']['name'], PATHINFO_EXTENSION));
if (!in_array($ext, $ok, true)) { exit('tipo non consentito'); }
$dest = __DIR__ . '/../storage/' . bin2hex(random_bytes(16)) . '.' . $ext;
move_uploaded_file($_FILES['f']['tmp_name'], $dest);
```

## Include dinamici — LFI/RFI
MAI `include $_GET['page']`. Usare una mappa fissa:

```php
$pagine = ['home' => 'home.php', 'contatti' => 'contatti.php'];
include $pagine[$_GET['p'] ?? 'home'] ?? 'home.php';
```

## Comandi di sistema
Evitarli. Se indispensabili: `escapeshellarg()` su OGNI argomento; mai input utente diretto in `exec()`/`system()`/`shell_exec()`.

## Configurazione di produzione
- `display_errors = Off` (gli errori vanno nei log, non in pagina).
- Segreti in variabili d'ambiente o file fuori dalla web root, mai hardcoded.
- Sessioni: `session_regenerate_id(true)` dopo il login.

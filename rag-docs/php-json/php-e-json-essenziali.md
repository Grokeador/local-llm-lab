# PHP moderno e JSON — riferimento essenziale

## Regole del formato JSON (valide ovunque)
- Chiavi e stringhe SOLO tra virgolette doppie `"` (mai singole).
- Niente virgola dopo l'ultimo elemento (trailing comma = errore).
- Niente commenti dentro il JSON.
- Tipi: string, number, boolean (`true`/`false` minuscoli), `null`, array `[]`, object `{}`.

```json
{
  "nome": "Jorge",
  "attivo": true,
  "punteggi": [10, 9, 8],
  "indirizzo": { "citta": "João Pessoa", "paese": "Brasile" }
}
```

## JSON in PHP
```php
// oggetto/array → stringa JSON
$json = json_encode($dati, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);

// stringa JSON → array associativo (true = array, non oggetto)
$dati = json_decode($json, true, 512, JSON_THROW_ON_ERROR);   // lancia JsonException se malformato

// leggere/scrivere file JSON
$dati = json_decode(file_get_contents('config.json'), true, 512, JSON_THROW_ON_ERROR);
file_put_contents('out.json', json_encode($dati, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
```

## API JSON in PHP — ricevere e rispondere
```php
// ricevere un body JSON (POST)
$input = json_decode(file_get_contents('php://input'), true, 512, JSON_THROW_ON_ERROR);

// rispondere in JSON
header('Content-Type: application/json; charset=utf-8');
echo json_encode(['ok' => true, 'dati' => $risultato], JSON_UNESCAPED_UNICODE);
```

## PHP 8 — sintassi moderna essenziale
```php
declare(strict_types=1);

function saluta(string $nome, int $volte = 1): string {
    return str_repeat("Ciao $nome! ", $volte);
}

// null-safe e null coalescing
$citta = $utente?->indirizzo?->citta ?? 'sconosciuta';

// match (switch moderno)
$label = match($stato) {
    'ok'    => 'Attivo',
    'ko'    => 'Errore',
    default => 'Ignoto',
};

// arrow function
$quadrati = array_map(fn($n) => $n * $n, [1, 2, 3]);
```

## Array in PHP — funzioni chiave
```php
array_map($fn, $arr);  array_filter($arr, $fn);  array_reduce($arr, $fn, $init);
in_array($x, $arr, true);   // true = confronto stretto, usarlo sempre
array_keys($arr);  array_values($arr);  count($arr);
usort($arr, fn($a, $b) => $a['eta'] <=> $b['eta']);
```

## Form e input utente
```php
$nome = trim($_POST['nome'] ?? '');
$eta  = filter_input(INPUT_POST, 'eta', FILTER_VALIDATE_INT);      // false/null se non valido
$mail = filter_input(INPUT_POST, 'mail', FILTER_VALIDATE_EMAIL);
```
Poi: query con prepared statement, output con `htmlspecialchars` (vedi scheda sicurezza-php).

# OWASP Top 10 (2021) — riassunto con difese

Le 10 categorie di vulnerabilità più critiche nelle applicazioni web secondo OWASP.

## A01 — Broken Access Control (controllo accessi rotto)
Utenti che accedono a dati/funzioni non loro (es. cambiare l'id nell'URL: `?user_id=2`).
**Difesa:** verificare i permessi SUL SERVER a ogni richiesta; negare per default; mai fidarsi di controlli solo lato client.

## A02 — Cryptographic Failures (crittografia debole o assente)
Dati sensibili in chiaro (password, carte) in transito o a riposo.
**Difesa:** HTTPS/TLS ovunque; password con hash lento e salt (bcrypt, PBKDF2, scrypt) — MAI MD5/SHA1, MAI in chiaro.

## A03 — Injection (SQL, comandi, XSS)
Input dell'utente eseguito come codice: SQL injection, command injection, cross-site scripting.
**Difesa:** query parametrizzate (mai concatenare SQL); niente shell su input utente; escape dell'output HTML.

## A04 — Insecure Design (progettazione insicura)
Mancano controlli fin dal progetto (es. nessun limite ai tentativi di login).
**Difesa:** pensare agli abusi in fase di design: rate limiting, limiti, casi malevoli.

## A05 — Security Misconfiguration (configurazione errata)
Password di default, messaggi d'errore dettagliati in produzione, servizi esposti inutilmente.
**Difesa:** disattivare ciò che non serve; errori generici in produzione; niente credenziali di default.

## A06 — Vulnerable and Outdated Components (componenti vecchi)
Librerie/framework con vulnerabilità note.
**Difesa:** aggiornare le dipendenze; usare `pip list --outdated`, `composer outdated`; rimuovere librerie non usate.

## A07 — Identification and Authentication Failures (autenticazione debole)
Password deboli permesse, sessioni che non scadono, niente protezione brute-force.
**Difesa:** password robuste, blocco dopo N tentativi, timeout di sessione, MFA dove possibile.

## A08 — Software and Data Integrity Failures (integrità non verificata)
Aggiornamenti o dati caricati senza verifica (es. deserializzare dati non fidati).
**Difesa:** mai `pickle`/`unserialize()` su dati esterni; verificare firme/checksum.

## A09 — Security Logging and Monitoring Failures (log assenti)
Attacchi non rilevati perché nessuno logga o guarda i log.
**Difesa:** loggare login falliti e accessi anomali; MAI loggare password o token.

## A10 — SSRF (Server-Side Request Forgery)
Il server fa richieste verso URL forniti dall'utente, raggiungendo reti interne.
**Difesa:** whitelist degli host consentiti; bloccare IP privati/localhost negli URL utente.

-- Einfaches Onlineshop-Schema für MySQL 8
CREATE DATABASE IF NOT EXISTS onlineshop CHARACTER SET utf8mb4;
USE onlineshop;

CREATE TABLE kunden (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    adresse VARCHAR(255) NOT NULL
);

CREATE TABLE produkte (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    preis DECIMAL(10,2) NOT NULL CHECK (preis >= 0),
    lagerbestand INT NOT NULL DEFAULT 0 CHECK (lagerbestand >= 0)
);

CREATE TABLE bestellungen (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kunden_id INT NOT NULL,
    bestelldatum TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(30) NOT NULL DEFAULT 'offen',
    FOREIGN KEY (kunden_id) REFERENCES kunden(id)
);

CREATE TABLE bestellpositionen (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bestellung_id INT NOT NULL,
    produkt_id INT NOT NULL,
    menge INT NOT NULL CHECK (menge > 0),
    einzelpreis DECIMAL(10,2) NOT NULL CHECK (einzelpreis >= 0),
    FOREIGN KEY (bestellung_id) REFERENCES bestellungen(id),
    FOREIGN KEY (produkt_id) REFERENCES produkte(id)
);

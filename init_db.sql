CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(255) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    address VARCHAR(255),
    password VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    category VARCHAR(255),
    image_url VARCHAR(255),
    description TEXT,
    price DECIMAL(10, 2) NOT NULL
);

-- Optional: Insert some initial product data
INSERT IGNORE INTO products (name, category, image_url, description, price) VALUES
("Kue Molen Coklat", "coklat", "/static/img/molen_coklat.jpg", "Kue molen dengan isian coklat lezat dan renyah.", 15000.00),
("Kue Molen Keju", "keju", "/static/img/molen_keju.jpg", "Kue molen gurih dengan keju yang meleleh di mulut.", 15000.00),
("Kue Molen Pisang", "pisang", "/static/img/molen_pisang.jpg", "Kue molen manis dengan isian pisang segar.", 15000.00),
("Kue Molen Pandan", "pandan", "/static/img/molen_pandan.jpg", "Kue molen harum dengan aroma pandan yang khas.", 15000.00),
("Kue Molen Skriyaka", "skriyaka", "/static/img/molen_srikaya.jpg", "Kue molen unik dengan rasa skriyaka yang spesial.", 15000.00);

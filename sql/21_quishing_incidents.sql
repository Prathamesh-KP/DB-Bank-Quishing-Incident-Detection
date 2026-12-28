USE finwatch_db;

-- QR evidence is stored as text, never fetched or visited by the server.
CREATE TABLE IF NOT EXISTS quishing_incidents (
    incident_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    source_type VARCHAR(20) NOT NULL,
    payload TEXT NOT NULL,
    risk_score INT NOT NULL,
    reasons TEXT NOT NULL,
    CONSTRAINT fk_quishing_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    INDEX idx_quishing_customer_time (customer_id, created_at)
) ENGINE=InnoDB;

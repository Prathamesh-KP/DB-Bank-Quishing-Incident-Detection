USE finwatch_db;

CREATE TABLE IF NOT EXISTS quishing_evidence (
    evidence_id INT AUTO_INCREMENT PRIMARY KEY,
    incident_id INT NOT NULL,
    source_type VARCHAR(20) NOT NULL,
    payload TEXT NOT NULL,
    risk_score INT NOT NULL,
    reasons TEXT NOT NULL,
    FOREIGN KEY (incident_id) REFERENCES quishing_incidents(incident_id),
    INDEX (incident_id)
) ENGINE=InnoDB;

-- Decisions are append-only, preserving the analyst audit history.
CREATE TABLE IF NOT EXISTS quishing_decisions (
    decision_id INT AUTO_INCREMENT PRIMARY KEY,
    incident_id INT NOT NULL,
    analyst_name VARCHAR(100) NOT NULL,
    decision ENUM('Under Review','Confirmed Suspicious','False Positive','Closed') NOT NULL,
    notes VARCHAR(500) NOT NULL DEFAULT '',
    decided_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (incident_id) REFERENCES quishing_incidents(incident_id),
    INDEX (incident_id, decided_at)
) ENGINE=InnoDB;

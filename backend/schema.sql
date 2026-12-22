CREATE DATABASE IF NOT EXISTS phishguard
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE phishguard;

CREATE TABLE IF NOT EXISTS users (
    id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('user', 'admin') NOT NULL DEFAULT 'user',
    theme_preference VARCHAR(20) NOT NULL DEFAULT 'dark',
    notifications_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_users_role (role),
    INDEX idx_users_created_at (created_at)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS scans (
    id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT UNSIGNED NOT NULL,
    submitted_url TEXT NOT NULL,
    normalized_url TEXT NOT NULL,
    classification ENUM('safe', 'suspicious', 'phishing') NOT NULL,
    risk_score TINYINT UNSIGNED NOT NULL,
    model_confidence DECIMAL(5,4) NOT NULL,
    model_version_id BIGINT UNSIGNED NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'completed',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_scans_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_scans_user_created (user_id, created_at),
    INDEX idx_scans_classification (classification)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS scan_features (
    id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    scan_id BIGINT UNSIGNED NOT NULL,
    feature_name VARCHAR(100) NOT NULL,
    feature_value DECIMAL(20,6) NULL,
    feature_text TEXT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_features_scan FOREIGN KEY (scan_id) REFERENCES scans(id) ON DELETE CASCADE,
    UNIQUE KEY uq_scan_feature (scan_id, feature_name),
    INDEX idx_features_scan (scan_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS scan_explanations (
    id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    scan_id BIGINT UNSIGNED NOT NULL,
    feature_name VARCHAR(100) NOT NULL,
    contribution DECIMAL(12,6) NOT NULL,
    direction ENUM('risk_increasing', 'risk_decreasing') NOT NULL,
    explanation TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_explanations_scan FOREIGN KEY (scan_id) REFERENCES scans(id) ON DELETE CASCADE,
    INDEX idx_explanations_scan (scan_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS security_reports (
    id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    scan_id BIGINT UNSIGNED NOT NULL,
    report_type VARCHAR(30) NOT NULL DEFAULT 'pdf',
    file_path VARCHAR(500) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_reports_scan FOREIGN KEY (scan_id) REFERENCES scans(id) ON DELETE CASCADE,
    INDEX idx_reports_scan_created (scan_id, created_at)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS model_versions (
    id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    algorithm VARCHAR(100) NOT NULL,
    version VARCHAR(50) NOT NULL,
    dataset_source VARCHAR(500) NOT NULL,
    metrics_json JSON NULL,
    artifact_path VARCHAR(500) NULL,
    is_active BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_model_version (name, version),
    INDEX idx_model_active (is_active)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS audit_logs (
    id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT UNSIGNED NULL,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100) NULL,
    resource_id VARCHAR(100) NULL,
    ip_address VARCHAR(45) NULL,
    details_json JSON NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_audit_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_audit_user_created (user_id, created_at),
    INDEX idx_audit_action_created (action, created_at)
) ENGINE=InnoDB;

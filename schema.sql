CREATE DATABASE IF NOT EXISTS hotel_ai_chatbot CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE hotel_ai_chatbot;

CREATE TABLE IF NOT EXISTS guests (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  phone_number VARCHAR(32) NOT NULL UNIQUE,
  name VARCHAR(150) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS conversations (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  guest_id BIGINT UNSIGNED NOT NULL,
  status ENUM('active','closed') NOT NULL DEFAULT 'active',
  conversation_state JSON NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_conversation_guest_status (guest_id,status),
  CONSTRAINT fk_conversations_guest FOREIGN KEY (guest_id) REFERENCES guests(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS messages (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  conversation_id BIGINT UNSIGNED NOT NULL,
  whatsapp_message_id VARCHAR(160) NULL UNIQUE,
  direction ENUM('incoming','outgoing') NOT NULL,
  message TEXT NOT NULL,
  intent VARCHAR(40) NULL,
  status ENUM('received','pending','sent','delivered','read','failed') NOT NULL DEFAULT 'received',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_messages_conversation (conversation_id,created_at),
  CONSTRAINT fk_messages_conversation FOREIGN KEY (conversation_id) REFERENCES conversations(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS booking_leads (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  conversation_id BIGINT UNSIGNED NOT NULL,
  check_in DATE NOT NULL,
  check_out DATE NOT NULL,
  guests INT UNSIGNED NOT NULL,
  room_type VARCHAR(80) NOT NULL,
  status ENUM('new','contacted','confirmed','cancelled') NOT NULL DEFAULT 'new',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_booking_conversation FOREIGN KEY (conversation_id) REFERENCES conversations(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS departments (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(80) NOT NULL UNIQUE,
  contact_number VARCHAR(32) NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS guest_requests (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  conversation_id BIGINT UNSIGNED NOT NULL,
  department_id BIGINT UNSIGNED NOT NULL,
  room_number VARCHAR(20) NOT NULL,
  request_message TEXT NOT NULL,
  status ENUM('pending','in_progress','completed','cancelled') NOT NULL DEFAULT 'pending',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_request_conversation FOREIGN KEY (conversation_id) REFERENCES conversations(id),
  CONSTRAINT fk_request_department FOREIGN KEY (department_id) REFERENCES departments(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS notifications (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  department_id BIGINT UNSIGNED NOT NULL,
  guest_request_id BIGINT UNSIGNED NULL,
  booking_lead_id BIGINT UNSIGNED NULL,
  recipient_number VARCHAR(32) NULL,
  message TEXT NOT NULL,
  whatsapp_message_id VARCHAR(160) NULL UNIQUE,
  status ENUM('pending','sent','delivered','read','failed') NOT NULL DEFAULT 'pending',
  error_message TEXT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT chk_notification_source CHECK (
    (guest_request_id IS NOT NULL AND booking_lead_id IS NULL) OR
    (guest_request_id IS NULL AND booking_lead_id IS NOT NULL)
  ),
  CONSTRAINT fk_notification_department FOREIGN KEY (department_id) REFERENCES departments(id),
  CONSTRAINT fk_notification_request FOREIGN KEY (guest_request_id) REFERENCES guest_requests(id),
  CONSTRAINT fk_notification_booking FOREIGN KEY (booking_lead_id) REFERENCES booking_leads(id)
) ENGINE=InnoDB;

INSERT INTO departments (name) VALUES
 ('Housekeeping'),('Maintenance'),('Food & Beverage'),('Front Desk'),('IT Support'),('Reservations')
ON DUPLICATE KEY UPDATE name=VALUES(name);

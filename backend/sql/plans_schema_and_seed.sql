-- OG UTILITIES: Users ID Migration + Plans Management DDL & Sample Seed Data
-- Target: MySQL 8.0+

-- 1. Migrate existing users.id -> users.user_id (VARCHAR(20), format: OG-XXXXXX)
-- Note: Run only if users.id exists and users.user_id does not yet exist.
-- ALTER TABLE users
--     MODIFY COLUMN id INT NOT NULL,
--     DROP PRIMARY KEY,
--     CHANGE COLUMN id user_id VARCHAR(20) NOT NULL,
--     ADD PRIMARY KEY (user_id);
-- UPDATE users SET user_id = CONCAT('OG-', LPAD(FLOOR(100000 + RAND() * 899999), 6, '0'))
-- WHERE user_id NOT LIKE 'OG-%';

-- 2. Utility Plans Master Table
CREATE TABLE IF NOT EXISTS utility_plans (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    plan_code VARCHAR(50) NOT NULL UNIQUE,
    plan_name VARCHAR(150) NOT NULL,
    utility_type ENUM('ELECTRICITY', 'NATURAL_GAS') NOT NULL,
    description TEXT,
    rate_amount DECIMAL(12,4) NOT NULL,
    rate_currency CHAR(3) NOT NULL DEFAULT 'USD',
    rate_unit VARCHAR(20) NOT NULL,
    contract_duration_months INT DEFAULT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_utility_type_active (utility_type, is_active)
);

-- 3. User Plan Subscriptions Table
CREATE TABLE IF NOT EXISTS user_plan_subscriptions (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(20) NOT NULL,
    utility_plan_id BIGINT NOT NULL,
    status ENUM('ACTIVE', 'CANCELLED', 'EXPIRED') NOT NULL DEFAULT 'ACTIVE',
    start_date DATE NOT NULL,
    end_date DATE DEFAULT NULL,
    opted_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    cancelled_at DATETIME DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT fk_subscription_user
        FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT fk_subscription_plan
        FOREIGN KEY (utility_plan_id) REFERENCES utility_plans(id),

    INDEX idx_user_id (user_id),
    INDEX idx_utility_plan_id (utility_plan_id),
    INDEX idx_user_status (user_id, status)
);

-- 4. Sample Electricity and Natural Gas Plans
INSERT INTO utility_plans (
    plan_code, plan_name, utility_type, description,
    rate_amount, rate_currency, rate_unit, contract_duration_months, is_active
) VALUES
(
    'ELEC-STD-12',
    'Standard Electricity Plan',
    'ELECTRICITY',
    'Reliable fixed-rate residential and small-business grid power with 24/7 smart meter telemetry.',
    0.1020, 'USD', 'kWh', 12, TRUE
),
(
    'ELEC-GREEN-24',
    'Clean Grid Solar & Wind 24',
    'ELECTRICITY',
    '100% renewable-backed electricity supply with locked-in 24-month rate protection.',
    0.1180, 'USD', 'kWh', 24, TRUE
),
(
    'ELEC-FLEX-00',
    'Flex Saver Electricity',
    'ELECTRICITY',
    'Month-to-month flexible electricity plan with zero early-termination fees.',
    0.1290, 'USD', 'kWh', NULL, TRUE
),
(
    'GAS-STD-12',
    'Standard Natural Gas Plan',
    'NATURAL_GAS',
    'Steady fixed-rate piped natural gas supply with automated pressure & safety monitoring.',
    0.1020, 'USD', 'CCF', 12, TRUE
),
(
    'GAS-HOME-24',
    'Home Comfort Gas 24',
    'NATURAL_GAS',
    'Two-year price-locked natural gas plan ideal for year-round heating and cooking.',
    0.0950, 'USD', 'CCF', 24, TRUE
),
(
    'GAS-FLEX-00',
    'Flex Natural Gas Plan',
    'NATURAL_GAS',
    'No-commitment monthly natural gas service with transparent per-CCF billing.',
    0.1140, 'USD', 'CCF', NULL, TRUE
)
ON DUPLICATE KEY UPDATE
    plan_name = VALUES(plan_name),
    description = VALUES(description),
    rate_amount = VALUES(rate_amount),
    rate_unit = VALUES(rate_unit),
    contract_duration_months = VALUES(contract_duration_months),
    is_active = VALUES(is_active);

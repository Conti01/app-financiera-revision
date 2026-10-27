-- Ampliaciones aditivas: no modifica préstamos ni movimientos existentes.
CREATE TABLE IF NOT EXISTS user_category_settings (
 user_id CHAR(36) NOT NULL, category_id CHAR(36) NOT NULL,
 is_enabled BOOLEAN NOT NULL DEFAULT TRUE,
 PRIMARY KEY(user_id,category_id),
 FOREIGN KEY(user_id) REFERENCES users(id),
 FOREIGN KEY(category_id) REFERENCES categories(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
CREATE TABLE IF NOT EXISTS debt_installments (
 id CHAR(36) PRIMARY KEY, debt_id CHAR(36) NOT NULL,
 installment_number INT NOT NULL, due_on DATE NOT NULL,
 principal_amount DECIMAL(18,2) NOT NULL, interest_amount DECIMAL(18,2) NOT NULL,
 UNIQUE KEY debt_installment_number(debt_id,installment_number),
 FOREIGN KEY(debt_id) REFERENCES debts(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

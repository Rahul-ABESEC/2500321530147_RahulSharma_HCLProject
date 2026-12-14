CREATE TABLE transactions (
    transaction_id VARCHAR2(20) PRIMARY KEY,
    transaction_date DATE NOT NULL,
    description VARCHAR2(250),
    amount NUMBER(12,2) NOT NULL,
    transaction_type VARCHAR2(10) NOT NULL,
    category VARCHAR2(50),
    payment_method VARCHAR2(30),
    merchant VARCHAR2(100),
    CONSTRAINT chk_transaction_amount
        CHECK (amount > 0),
    CONSTRAINT chk_transaction_type
        CHECK (transaction_type IN ('Expense', 'Income', 'Refund'))
);

CREATE TABLE monthly_budgets (
    budget_id VARCHAR2(20) PRIMARY KEY,
    budget_month VARCHAR2(7) NOT NULL,
    category VARCHAR2(50) NOT NULL,
    budget_amount NUMBER(12,2) NOT NULL,
    CONSTRAINT chk_budget_amount
        CHECK (budget_amount >= 0),
    CONSTRAINT uq_month_category
        UNIQUE (budget_month, category)
);

SELECT table_name
FROM user_tables
WHERE table_name IN ('TRANSACTIONS', 'MONTHLY_BUDGETS');

SELECT COUNT(*) AS TOTAL_TRANSACTIONS
FROM TRANSACTIONS;

SELECT *
FROM TRANSACTIONS
FETCH FIRST 10 ROWS ONLY;

SELECT COUNT(*) AS TOTAL_BUDGETS
FROM MONTHLY_BUDGETS;

SELECT *
FROM MONTHLY_BUDGETS
FETCH FIRST 10 ROWS ONLY;

SELECT
    (SELECT COUNT(*) FROM TRANSACTIONS) AS TOTAL_TRANSACTIONS,
    (SELECT COUNT(*) FROM MONTHLY_BUDGETS) AS TOTAL_BUDGETS
FROM DUAL;

SELECT
    transaction_type,
    COUNT(*) AS total_transactions,
    SUM(amount) AS total_amount
FROM transactions
GROUP BY transaction_type;

SELECT
    category,
    COUNT(*) AS total_transactions,
    SUM(amount) AS total_spending
FROM transactions
WHERE transaction_type = 'Expense'
GROUP BY category
ORDER BY total_spending DESC;

SELECT
    TO_CHAR(transaction_date, 'YYYY-MM') AS month,
    SUM(
        CASE
            WHEN transaction_type = 'Expense' THEN amount
            WHEN transaction_type = 'Refund' THEN -amount
            ELSE 0
        END
    ) AS net_spending
FROM transactions
GROUP BY TO_CHAR(transaction_date, 'YYYY-MM')
ORDER BY month;

SELECT *
FROM transactions
WHERE category = 'Uncategorised'
AND transaction_type = 'Expense';

SELECT
    b.budget_month,
    b.category,
    b.budget_amount,
    NVL(SUM(
        CASE
            WHEN t.transaction_type = 'Expense' THEN t.amount
            WHEN t.transaction_type = 'Refund' THEN -t.amount
            ELSE 0
        END
    ), 0) AS actual_spending,
    NVL(SUM(
        CASE
            WHEN t.transaction_type = 'Expense' THEN t.amount
            WHEN t.transaction_type = 'Refund' THEN -t.amount
            ELSE 0
        END
    ), 0) - b.budget_amount AS budget_variance
FROM monthly_budgets b
LEFT JOIN transactions t
    ON t.category = b.category
    AND TO_CHAR(t.transaction_date, 'YYYY-MM') = b.budget_month
    AND t.transaction_type IN ('Expense', 'Refund')
GROUP BY
    b.budget_month,
    b.category,
    b.budget_amount
ORDER BY b.budget_month, b.category;

UPDATE monthly_budgets b
SET budget_amount = (
    SELECT CEIL(
        NVL(SUM(
            CASE
                WHEN t.transaction_type = 'Expense'
                    THEN t.amount
                WHEN t.transaction_type = 'Refund'
                    THEN -t.amount
                ELSE 0
            END
        ), 0) * 1.10
    )
    FROM transactions t
    WHERE t.category = b.category
      AND TO_CHAR(t.transaction_date, 'YYYY-MM') =
          b.budget_month
      AND t.transaction_type IN ('Expense', 'Refund')
)
WHERE EXISTS (
    SELECT 1
    FROM transactions t
    WHERE t.category = b.category
      AND TO_CHAR(t.transaction_date, 'YYYY-MM') =
          b.budget_month
      AND t.transaction_type IN ('Expense', 'Refund')
);

COMMIT;

//creating sql views
//View 1 – Monthly spending
CREATE OR REPLACE VIEW vw_monthly_spending AS
SELECT
    TO_CHAR(transaction_date, 'YYYY-MM') AS month,
    SUM(CASE
        WHEN transaction_type = 'Expense' THEN amount
        ELSE 0
    END) AS gross_expenses,
    SUM(CASE
        WHEN transaction_type = 'Refund' THEN amount
        ELSE 0
    END) AS refunds,
    SUM(CASE
        WHEN transaction_type = 'Income' THEN amount
        ELSE 0
    END) AS income,
    SUM(CASE
        WHEN transaction_type = 'Expense' THEN amount
        WHEN transaction_type = 'Refund' THEN -amount
        ELSE 0
    END) AS net_spending
FROM transactions
GROUP BY TO_CHAR(transaction_date, 'YYYY-MM');

//View 2 – Category spending
CREATE OR REPLACE VIEW vw_category_spending AS
SELECT
    category,
    SUM(amount) AS total_spending,
    COUNT(*) AS total_transactions
FROM transactions
WHERE transaction_type = 'Expense'
GROUP BY category;

//View 3 – Budget performance
CREATE OR REPLACE VIEW vw_budget_performance AS
SELECT
    b.budget_month,
    b.category,
    b.budget_amount,
    NVL(SUM(
        CASE
            WHEN t.transaction_type = 'Expense'
                THEN t.amount
            WHEN t.transaction_type = 'Refund'
                THEN -t.amount
            ELSE 0
        END
    ), 0) AS actual_spending,
    NVL(SUM(
        CASE
            WHEN t.transaction_type = 'Expense'
                THEN t.amount
            WHEN t.transaction_type = 'Refund'
                THEN -t.amount
            ELSE 0
        END
    ), 0) - b.budget_amount AS budget_variance
FROM monthly_budgets b
LEFT JOIN transactions t
    ON t.category = b.category
    AND TO_CHAR(t.transaction_date, 'YYYY-MM') = b.budget_month
    AND t.transaction_type IN ('Expense', 'Refund')
GROUP BY
    b.budget_month,
    b.category,
    b.budget_amount;
    
//Verifying views
SELECT * FROM vw_monthly_spending;

SELECT * FROM vw_category_spending;

SELECT * FROM vw_budget_performance;

//PL/SQL Budget Breach Procedure
//1. Create the procedure

CREATE OR REPLACE PROCEDURE check_monthly_budgets (
    p_month IN VARCHAR2
)
AS
    v_breach_count NUMBER := 0;
BEGIN
    DBMS_OUTPUT.PUT_LINE(
        'Budget Analysis for: ' || p_month
    );

    FOR r IN (
        SELECT
            category,
            budget_amount,
            actual_spending,
            budget_variance
        FROM vw_budget_performance
        WHERE budget_month = p_month
    )
    LOOP
        IF r.budget_variance > 0 THEN

            DBMS_OUTPUT.PUT_LINE(
                'BREACH: ' || r.category ||
                ' | Budget: ' || r.budget_amount ||
                ' | Actual: ' || r.actual_spending ||
                ' | Excess: ' || r.budget_variance
            );

            v_breach_count := v_breach_count + 1;

        ELSE

            DBMS_OUTPUT.PUT_LINE(
                'WITHIN BUDGET: ' || r.category
            );

        END IF;
    END LOOP;

    DBMS_OUTPUT.PUT_LINE(
        'Total Budget Breaches: ' || v_breach_count
    );
END;
 SET SERVEROUTPUT ON;

BEGIN
    check_monthly_budgets('2025-01');
END;

UPDATE monthly_budgets
SET budget_amount = 1000
WHERE budget_month = '2025-01'
AND category = 'Dining';

COMMIT;

BEGIN
    check_monthly_budgets('2025-01');
END;


//We need to restore the original recalibrated budgets before moving to Power BI.
Step 1. Restore all monthly budgets//

UPDATE monthly_budgets b
SET budget_amount = (
    SELECT CEIL(
        NVL(SUM(
            CASE
                WHEN t.transaction_type = 'Expense'
                    THEN t.amount
                WHEN t.transaction_type = 'Refund'
                    THEN -t.amount
                ELSE 0
            END
        ), 0) * 1.10
    )
    FROM transactions t
    WHERE t.category = b.category
      AND TO_CHAR(t.transaction_date, 'YYYY-MM') =
          b.budget_month
      AND t.transaction_type IN ('Expense', 'Refund')
)
WHERE EXISTS (
    SELECT 1
    FROM transactions t
    WHERE t.category = b.category
      AND TO_CHAR(t.transaction_date, 'YYYY-MM') =
          b.budget_month
      AND t.transaction_type IN ('Expense', 'Refund')
);

COMMIT;

//Step 2. Verify restoration
SELECT *
FROM monthly_budgets
WHERE budget_month = '2025-01'
AND category = 'Dining';

//Step 3. Test the procedure again
BEGIN
    check_monthly_budgets('2025-01');
END;
/

SELECT USER FROM DUAL;

SELECT owner, table_name
FROM all_tables
WHERE table_name IN (
    'TRANSACTIONS',
    'MONTHLY_BUDGETS'
)
ORDER BY owner, table_name;

CREATE USER EXPENSE_USER
IDENTIFIED BY "Expense@2026";

GRANT CREATE SESSION TO EXPENSE_USER;

GRANT SELECT ON SYSTEM.TRANSACTIONS
TO EXPENSE_USER;

GRANT SELECT ON SYSTEM.MONTHLY_BUDGETS
TO EXPENSE_USER;

SELECT *
FROM DBA_TAB_PRIVS
WHERE GRANTEE = 'EXPENSE_USER';

SELECT COUNT(*)
FROM SYSTEM.TRANSACTIONS;

SELECT * FROM SYSTEM.TRANSACTIONS

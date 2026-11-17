
import psycopg2
import sys


def connect_to_database():
    return psycopg2.connect(
        host="localhost",
        port=5432,
        database="ecommerce_analytics",
        user="ecommerce_user",
        password="ecommerce_password",
    )


def check_table_counts(cursor):
    tables = [
        "customers",
        "products",
        "orders",
        "order_items",
    ]

    print("\nDatabase table counts")
    print("---------------------")

    passed = True

    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table};")
        count = cursor.fetchone()[0]

        print(f"{table}: {count}")

        if count == 0:
            print(f"FAIL: {table} is empty.")
            passed = False

    return passed


def run_check(cursor, description, query):
    cursor.execute(query)
    result = cursor.fetchone()[0]

    if result == 0:
        print(f"PASS: {description}")
        return True

    print(f"FAIL: {description} ({result} problems found)")
    return False


def main():
    connection = connect_to_database()
    cursor = connection.cursor()

    results = []

    try:
        print("Starting database integrity checks...")

        results.append(check_table_counts(cursor))

        print("\nPrimary key checks")
        print("------------------")

        results.append(run_check(
            cursor,
            "No NULL customer IDs",
            """
            SELECT COUNT(*)
            FROM customers
            WHERE customer_id IS NULL;
            """
        ))

        results.append(run_check(
            cursor,
            "No duplicate customer IDs",
            """
            SELECT COUNT(*)
            FROM (
                SELECT customer_id
                FROM customers
                GROUP BY customer_id
                HAVING COUNT(*) > 1
            ) duplicates;
            """
        ))

        print("\nForeign key checks")
        print("------------------")

        results.append(run_check(
            cursor,
            "All orders reference existing customers",
            """
            SELECT COUNT(*)
            FROM orders o
            LEFT JOIN customers c
                ON o.customer_id = c.customer_id
            WHERE c.customer_id IS NULL;
            """
        ))

        results.append(run_check(
            cursor,
            "All order items reference existing orders",
            """
            SELECT COUNT(*)
            FROM order_items oi
            LEFT JOIN orders o
                ON oi.order_id = o.order_id
            WHERE o.order_id IS NULL;
            """
        ))

        results.append(run_check(
            cursor,
            "All order items reference existing products",
            """
            SELECT COUNT(*)
            FROM order_items oi
            LEFT JOIN products p
                ON oi.product_id = p.product_id
            WHERE p.product_id IS NULL;
            """
        ))

        print("\nRequired field checks")
        print("---------------------")

        results.append(run_check(
            cursor,
            "Customers have required fields",
            """
            SELECT COUNT(*)
            FROM customers
            WHERE first_name IS NULL
                OR last_name IS NULL
                OR email IS NULL
                OR country IS NULL
                OR signup_date IS NULL;
            """
        ))

        results.append(run_check(
            cursor,
            "Products have required fields",
            """
            SELECT COUNT(*)
            FROM products
            WHERE name IS NULL
                OR category IS NULL
                OR price IS NULL
                OR cost IS NULL;
            """
        ))

        results.append(run_check(
            cursor,
            "Orders have required fields",
            """
            SELECT COUNT(*)
            FROM orders
            WHERE customer_id IS NULL
                OR order_date IS NULL
                OR status IS NULL;
            """
        ))

        results.append(run_check(
            cursor,
            "Order items have required fields",
            """
            SELECT COUNT(*)
            FROM order_items
            WHERE order_id IS NULL
                OR product_id IS NULL
                OR quantity IS NULL
                OR unit_price IS NULL;
            """
        ))

        print("\nNumeric validation")
        print("------------------")

        results.append(run_check(
            cursor,
            "Product prices are positive",
            """
            SELECT COUNT(*)
            FROM products
            WHERE price <= 0;
            """
        ))

        results.append(run_check(
            cursor,
            "Product costs are valid",
            """
            SELECT COUNT(*)
            FROM products
            WHERE cost < 0 OR cost > price;
            """
        ))

        results.append(run_check(
            cursor,
            "Order item quantities are positive",
            """
            SELECT COUNT(*)
            FROM order_items
            WHERE quantity <= 0;
            """
        ))

        results.append(run_check(
            cursor,
            "Order item prices are positive",
            """
            SELECT COUNT(*)
            FROM order_items
            WHERE unit_price <= 0;
            """
        ))

        print("\nBusiness rule checks")
        print("--------------------")

        results.append(run_check(
            cursor,
            "Order statuses are recognised",
            """
            SELECT COUNT(*)
            FROM orders
            WHERE status NOT IN (
                'Delivered',
                'Processing',
                'Sent',
                'Cancelled'
            );
            """
        ))

        results.append(run_check(
            cursor,
            "Every order has at least one item",
            """
            SELECT COUNT(*)
            FROM orders o
            LEFT JOIN order_items oi
                ON o.order_id = oi.order_id
            WHERE oi.order_id IS NULL;
            """
        ))

        results.append(run_check(
            cursor,
            "Customer emails are unique",
            """
            SELECT COUNT(*)
            FROM (
                SELECT email
                FROM customers
                GROUP BY email
                HAVING COUNT(*) > 1
            ) duplicates;
            """
        ))

        total_checks = len(results)
        passed_checks = sum(results)
        failed_checks = total_checks - passed_checks

        print("\nDatabase integrity summary")
        print("--------------------------")
        print(f"Total checks:  {total_checks}")
        print(f"Passed:        {passed_checks}")
        print(f"Failed:        {failed_checks}")

        if failed_checks == 0:
            print("\nAll database integrity checks passed!")
        else:
            print("\nSome database integrity checks failed.")

        return failed_checks == 0

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    if not main():
        sys.exit(1)

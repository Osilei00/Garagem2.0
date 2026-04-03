import psycopg2
import sys

pooler_url = "postgresql://postgres.hswmjqsrqzmykctofmpn:YqaILglmv3UGyx4Z@aws-0-sa-east-1.pooler.supabase.com:5432/postgres"

print("Trying pooler with port 5432 (Session mode)...")
try:
    conn = psycopg2.connect(pooler_url)
    print("SUCCESS: Connected to pooler port 5432")
    conn.close()
    sys.exit(0)
except Exception as e:
    print("FAILED pooler port 5432:", e)

pooler_url_6543 = "postgresql://postgres.hswmjqsrqzmykctofmpn:YqaILglmv3UGyx4Z@aws-0-sa-east-1.pooler.supabase.com:6543/postgres"
print("\nTrying pooler with port 6543 (Transaction mode)...")
try:
    conn = psycopg2.connect(pooler_url_6543)
    print("SUCCESS: Connected to pooler port 6543")
    conn.close()
    sys.exit(0)
except Exception as e:
    print("FAILED pooler port 6543:", e)

sys.exit(1)

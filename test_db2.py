import psycopg2
import sys

def test_conn(url):
    print(f"Testing: {url.split('@')[0].split(':')[1]}...")  # Hides password in logs hopefully
    try:
        conn = psycopg2.connect(url)
        print("SUCCESS")
        conn.close()
        return True
    except Exception as e:
        print("FAILED:", str(e).strip())
        return False

# Test original bd_garagem pooler
pooler_1 = "postgresql://postgres.hswmjqsrqzmykctofmpn:YqaILglmv3UGyx4Z@aws-0-sa-east-1.pooler.supabase.com:5432/postgres?sslmode=require"
# Test bd_garagem transaction pooler
pooler_2 = "postgresql://postgres.hswmjqsrqzmykctofmpn:YqaILglmv3UGyx4Z@aws-0-sa-east-1.pooler.supabase.com:6543/postgres?sslmode=require"
# Test the OTHER project just in case (Osilei00's Project) which is in us-east-1
pooler_3 = "postgresql://postgres.ibdfnkvekezfgedbxxzf:YqaILglmv3UGyx4Z@aws-0-us-east-1.pooler.supabase.com:5432/postgres?sslmode=require"

test_conn(pooler_1)
test_conn(pooler_2)
if test_conn(pooler_3):
    print("WARNING: THE PASSWORD WAS ACTUALLY FOR Osilei00's Project!")

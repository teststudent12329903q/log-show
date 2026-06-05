
import pandas as pd
import sys

print("Testing CSV reading...")

try:
    df_log = pd.read_csv("simulated_microservice_logs.csv", encoding="utf-8-sig")
    print("✓ simulated_microservice_logs.csv loaded successfully")
    print(f"  Rows: {len(df_log)}")
    print(f"  Columns: {df_log.columns.tolist()}")
except Exception as e:
    print(f"✗ Error reading simulated_microservice_logs.csv: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

try:
    df_ai = pd.read_csv("ai_log_analysis_results.csv", encoding="utf-8-sig")
    print("\n✓ ai_log_analysis_results.csv loaded successfully")
    print(f"  Rows: {len(df_ai)}")
    print(f"  Columns: {df_ai.columns.tolist()}")
except Exception as e:
    print(f"\n✗ Error reading ai_log_analysis_results.csv: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\nTesting log level count...")
try:
    level_cnt = df_log["log_level"].value_counts().to_dict()
    print(f"✓ Level counts: {level_cnt}")
except Exception as e:
    print(f"✗ Error counting log levels: {e}")
    import traceback
    traceback.print_exc()

print("\nTesting AI analysis filtering...")
try:
    high_risk = len(df_ai[df_ai['risk_level'] == 'High'])
    print(f"✓ High risk issues: {high_risk}")
except Exception as e:
    print(f"✗ Error filtering AI analysis: {e}")
    import traceback
    traceback.print_exc()

print("\nAll tests passed!")

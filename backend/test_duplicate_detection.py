import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath('.'))

from app.services.duplicate_service import detect_duplicate_pipeline, haversine_distance, calculate_text_similarity

def run_tests():
    print("==================================================")
    print("RUNNING DUPLICATE DETECTION TEST SUITE")
    print("==================================================")

    # TEST 1: Same issue + same/nearby location with different wording
    print("\n--- TEST 1: Same issue + nearby location (re-worded) ---")
    p1_desc = "Large pothole near Central Road bus stop causing traffic issues."
    p2_desc = "Huge hole in the road surface near Central Road bus stop."
    # GRV-1001 is at lat 19.0760, lon 72.8777
    res1 = detect_duplicate_pipeline(
        description=p2_desc,
        category="Road",
        lat=19.0761,
        lon=72.8778 # ~14m away
    )
    print(f"Result: {res1['result']}, Score: {res1['score']}, Distance: {res1['distance_meters']}m")
    assert res1['result'] == 'duplicate', f"Expected 'duplicate', got {res1['result']}"
    assert res1['matched_complaint']['id'] == 'GRV-1001'
    print("[OK] TEST 1 PASSED: High confidence duplicate detected correctly.")


    # TEST 2: Different issue + same location
    print("\n--- TEST 2: Different issue + same location ---")
    p2_diff_desc = "Broken streetlight near Central Road bus stop."
    res2 = detect_duplicate_pipeline(
        description=p2_diff_desc,
        category="Electrical",
        lat=19.0760,
        lon=72.8777
    )
    print(f"Result: {res2['result']}, Score: {res2['score']}")
    assert res2['result'] == 'unique', f"Expected 'unique', got {res2['result']}"
    print("[OK] TEST 2 PASSED: Different category & issue at same location allowed as unique.")


    # TEST 3: Same issue + 10m apart
    print("\n--- TEST 3: Same issue + 10m apart ---")
    p2_close = "Large pothole on Central Road near bus stop."
    res3 = detect_duplicate_pipeline(
        description=p2_close,
        category="Road",
        lat=19.07605,
        lon=72.87775 # ~7m away
    )
    print(f"Result: {res3['result']}, Score: {res3['score']}")
    assert res3['result'] == 'duplicate'
    print("[OK] TEST 3 PASSED: Close distance duplicate matched.")

    # TEST 4: Same issue + far distance (> 100m)
    print("\n--- TEST 4: Same issue + far distance (> 100m) ---")
    res4 = detect_duplicate_pipeline(
        description="Pothole near another highway bus stop.",
        category="Road",
        lat=19.1200,
        lon=72.9500 # ~8km away
    )
    print(f"Result: {res4['result']}, Score: {res4['score']}")
    assert res4['result'] == 'unique'
    print("[OK] TEST 4 PASSED: Far distance complaint treated as unique.")

    # TEST 5: Different wording ("Road surface is badly damaged with huge holes")
    print("\n--- TEST 5: Re-worded road damage description ---")
    res5 = detect_duplicate_pipeline(
        description="Road surface is badly damaged with huge holes near Central Road.",
        category="Road",
        lat=19.0760,
        lon=72.8777
    )
    print(f"Result: {res5['result']}, Score: {res5['score']}")
    assert res5['result'] in ['duplicate', 'possible_duplicate']
    print("[OK] TEST 5 PASSED: Re-worded semantic duplicate detected.")

    # TEST 6: Resolved old complaint at same location (Market Area GRV-1002 resolved 70 days ago)
    print("\n--- TEST 6: Old resolved complaint re-occurrence ---")
    res6 = detect_duplicate_pipeline(
        description="Garbage accumulation at Market Area again.",
        category="Waste Management",
        lat=19.0800,
        lon=72.8800
    )
    print(f"Result: {res6['result']}, Score: {res6['score']}")
    assert res6['result'] == 'unique', f"Expected 'unique' for old resolved issue re-occurrence, got {res6['result']}"
    print("[OK] TEST 6 PASSED: Old resolved complaint does not block new occurrence.")


    print("\n==================================================")
    print("ALL 6 ALGORITHM UNIT TESTS PASSED SUCCESSFULLY!")
    print("==================================================")

if __name__ == "__main__":
    run_tests()

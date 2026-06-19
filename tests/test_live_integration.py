"""Live integration test against localhost:8765."""

import asyncio
import traceback
from tuna_sdk import Tuna, AsyncTuna, TunaError, BankNotSupportedError, RefError

BASE_URL = "http://localhost:8765"

def test_sync():
    print("=" * 60)
    print("SYNC TESTS (Tuna client)")
    print("=" * 60)
    tuna = Tuna(base_url=BASE_URL)

    # 1. info()
    print("\n--- tuna.info() ---")
    try:
        banks = tuna.info()
        print(f"  ✅ Got {len(banks)} banks")
        for b in banks[:3]:
            print(f"     {b.id}: {b.name} [{b.status}]")
        if len(banks) > 3:
            print(f"     ... and {len(banks) - 3} more")
    except Exception as e:
        print(f"  ❌ {type(e).__name__}: {e}")
        traceback.print_exc()

    # 2. health()
    print("\n--- tuna.health() ---")
    try:
        h = tuna.health()
        print(f"  ✅ status={h.status}, banks={len(h.banks)}")
    except Exception as e:
        print(f"  ❌ {type(e).__name__}: {e}")
        traceback.print_exc()

    # 3. verify() — expect error (test ref)
    print("\n--- tuna.verify(bank='CBETETAA', ref='test') — expect error ---")
    try:
        result = tuna.verify(bank="CBETETAA", ref="test")
        print(f"  ⚠️  No error raised. verified={result.verified}")
    except TunaError as e:
        print(f"  ✅ Caught {type(e).__name__}: {e}")
        print(f"     status_code={e.status_code}, bank='{e.bank}'")
        # Check error class hierarchy
        print(f"     isinstance(TunaError): {isinstance(e, TunaError)}")
    except Exception as e:
        print(f"  ❌ Unexpected: {type(e).__name__}: {e}")
        traceback.print_exc()

    # 4. Error class hierarchy test
    print("\n--- Error class hierarchy ---")
    for cls_name, cls in [("BankNotSupportedError", BankNotSupportedError),
                          ("RefError", RefError),
                          ("TunaError", TunaError)]:
        print(f"  {cls_name} bases: {[c.__name__ for c in cls.__mro__]}")

    tuna.close()


async def test_async():
    print("\n" + "=" * 60)
    print("ASYNC TESTS (AsyncTuna client)")
    print("=" * 60)
    async with AsyncTuna(base_url=BASE_URL) as tuna:
        # 1. info()
        print("\n--- async tuna.info() ---")
        try:
            banks = await tuna.info()
            print(f"  ✅ Got {len(banks)} banks")
            for b in banks[:3]:
                print(f"     {b.id}: {b.name} [{b.status}]")
        except Exception as e:
            print(f"  ❌ {type(e).__name__}: {e}")
            traceback.print_exc()

        # 2. health()
        print("\n--- async tuna.health() ---")
        try:
            h = await tuna.health()
            print(f"  ✅ status={h.status}, banks={len(h.banks)}")
        except Exception as e:
            print(f"  ❌ {type(e).__name__}: {e}")
            traceback.print_exc()

        # 3. verify() — expect error
        print("\n--- async tuna.verify(bank='CBETETAA', ref='test') ---")
        try:
            result = await tuna.verify(bank="CBETETAA", ref="test")
            print(f"  ⚠️  No error raised. verified={result.verified}")
        except TunaError as e:
            print(f"  ✅ Caught {type(e).__name__}: {e}")
            print(f"     status_code={e.status_code}, bank='{e.bank}'")
        except Exception as e:
            print(f"  ❌ Unexpected: {type(e).__name__}: {e}")
            traceback.print_exc()


if __name__ == "__main__":
    test_sync()
    asyncio.run(test_async())
    print("\n" + "=" * 60)
    print("ALL TESTS COMPLETED")
    print("=" * 60)

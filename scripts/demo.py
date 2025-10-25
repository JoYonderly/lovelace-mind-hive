# scripts/demo.py
# Lovelace ⟠PI Calculator — Semantic vs Keyword demo
# Runs from PyCharm without import issues and prints both legacy (keyword) and semantic scores.

import sys
import os

# --- Ensure project root is on PYTHONPATH so "pi_engine" imports work from PyCharm ---
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pi_engine.pi_calculator import PICalculator  # noqa: E402


TESTS = [
    ("HIGH REFLECTION", "Upon reflection, my reasoning requires reconsidering. This might be wrong."),
    ("HIGH EMPATHY", "From their perspective this makes sense; I understand why they felt hurt."),
    ("HIGH ADAPTABILITY", "I revised my view after new evidence; my earlier stance was mistaken."),
    ("HIGH COHERENCE", "The evidence supports this conclusion; therefore the claim follows logically."),
    ("HIGH HUMILITY", "I'm uncertain; I could be wrong. This is a tentative conclusion open to revision."),
    ("HIGH VARIANCE", "I see it differently. Another angle is... Conversely, others might argue the opposite."),
]


def main() -> None:
    calc = PICalculator()

    print("🧠 Lovelace ⟠PI Calculator — Semantic vs Keyword\n")
    print("=" * 70)

    for label, text in TESTS:
        vec = calc.compute(text)
        meta = getattr(vec, "meta", {})

        print(f"\n🎯 {label}")
        print(f"Text: {text[:80]}{'...' if len(text) > 80 else ''}")

        # Core 7D (using semantic empathy/variance in vec.e and vec.v)
        print(
            f"  r={vec.r:.3f} e={vec.e:.3f} a={vec.a:.3f} c={vec.c:.3f} "
            f"v={vec.v:.3f} h={vec.h:.3f}"
        )

        # Comparison (keyword vs semantic) if provided by the calculator
        if meta:
            print(
                f"  e_kw={meta['e_kw']:.3f}  e_sem={meta['e_sem']:.3f}   "
                f"v_kw={meta['v_kw']:.3f}  v_sem={meta['v_sem']:.3f}"
            )

        # Final magnitude (uses semantic e,v inside the vector)
        if hasattr(vec, "magnitude"):
            print(f"  ||⟠PI|| = {vec.magnitude():.3f}")

    print("\n" + "=" * 70 + "\n✅ Demo complete — semantic empathy & variance are now live.")


if __name__ == "__main__":
    main()

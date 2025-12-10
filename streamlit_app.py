import math
import streamlit as st

# ----- GLOBAL SETTINGS -----

HORIZONS = {
    "1d": 1,   # 1 trading day
    "1w": 5,   # 1 trading week
    "1m": 21,  # 1 trading month
}

# ----- CORE CALC STUBS (no APIs yet) -----


def simple_expected_move_stub(price: float, iv_annual: float, days: int) -> float:
    """
    Placeholder expected-move calc.
    EM = S * IV * sqrt(T/252)  (IV annualized, decimal).
    """
    return price * iv_annual * math.sqrt(days / 252)


def quant_score_stub(expected_move: float, price: float) -> float:
    """
    Turns expected move into a 0–100 'quant score'.
    Bigger relative move => higher score. Just a stub.
    """
    if price <= 0:
        return 0.0
    rel_move = expected_move / price
    return max(0.0, min(100.0, rel_move * 300.0))


def sentiment_stub(horizon_key: str) -> dict:
    """
    Pure placeholder for sentiment.
    We'll later plug in real news + scoring here.
    """
    base = 50
    if horizon_key == "1d":
        base = 55
    elif horizon_key == "1w":
        base = 50
    elif horizon_key == "1m":
        base = 45

    return {
        "sentiment_score": base,
        "sentiment_text": "Stub sentiment only (no news yet).",
    }


def combine_scores(quant_score: float, sentiment_score: float,
                   w_quant: float = 0.6, w_sent: float = 0.4) -> float:
    """Weighted 0–100 score."""
    return w_quant * quant_score + w_sent * sentiment_score


def pick_direction(combined_score: float) -> str:
    """Very simple directional suggestion based only on combined score."""
    if combined_score < 40:
        return "No trade / bearish – stay out or hedge."
    if combined_score < 55:
        return "Neutral – very small position at most."
    if combined_score < 70:
        return "Mild bullish bias – small long call / stock OK."
    return "Strong bullish bias – main candidate horizon."


# ----- STREAMLIT UI -----


def main():
    st.title("Blank Slate – 1D / 1W / 1M Trade Explorer")

    st.markdown("This is a clean starting app. No APIs yet – just structure.")

    # -------- INPUTS --------
    st.header("Inputs")

    ticker = st.text_input("Ticker symbol", value="PLBY").upper().strip()

    current_price = st.number_input(
        "Current stock price ($)",
        min_value=0.01,
        value=2.35,
        step=0.01,
        format="%.2f",
    )

    iv_annual_pct = st.number_input(
        "Implied volatility (annual, %)",
        min_value=1.0,
        max_value=500.0,
        value=120.0,
        step=1.0,
    )
    iv_annual = iv_annual_pct / 100.0

    max_premium = st.number_input(
        "Max premium you would allocate to this idea ($)",
        min_value=10.0,
        value=100.0,
        step=10.0,
    )

    max_risk_pct = st.slider(
        "Max % of that premium you're willing to lose on one trade",
        min_value=1,
        max_value=20,
        value=5,
    )

    if st.button("Run analysis"):
        if not ticker:
            st.error("Enter a ticker.")
            return

        st.subheader(f"Results for {ticker}")

        results = {}

        for h_key, days in HORIZONS.items():
            em = simple_expected_move_stub(current_price, iv_annual, days)
            low = current_price - em
            high = current_price + em
            q_score = quant_score_stub(em, current_price)
            sent = sentiment_stub(h_key)
            s_score = sent["sentiment_score"]
            combo = combine_scores(q_score, s_score)
            direction = pick_direction(combo)

            results[h_key] = {
                "expected_move": em,
                "low": low,
                "high": high,
                "quant_score": q_score,
                "sentiment_score": s_score,
                "combined_score": combo,
                "direction": direction,
                "sentiment_text": sent["sentiment_text"],
            }

            st.markdown(f"### {h_key.upper()} horizon")
            st.write(
                f"Expected move (±): **${em:.2f}** → "
                f"Range: **${low:.2f} – ${high:.2f}**"
            )
            st.write(
                f"Quant score: **{q_score:.1f}/100**, "
                f"Sentiment: **{s_score:.1f}/100**, "
                f"Combined: **{combo:.1f}/100**"
            )
            st.write(f"Direction: {direction}")
            st.write(sent["sentiment_text"])
            st.markdown("---")

        # pick best horizon
        best_key = max(results.keys(), key=lambda k: results[k]["combined_score"])
        best = results[best_key]

        st.subheader("Top horizon (just using combined score)")
        st.write(
            f"Best: **{best_key.upper()}** "
            f"(combined score {best['combined_score']:.1f}/100)"
        )
        st.write(f"Direction: {best['direction']}")
        st.write(
            f"Max premium considered: **${max_premium:.0f}**, "
            f"Max risk: **{max_risk_pct}%** of that."
        )


if __name__ == "__main__":
    main()

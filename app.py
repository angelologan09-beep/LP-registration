import streamlit as st
import pandas as pd
import qrcode
import io
import re

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Student Learning Plan Verification Portal",
    page_icon="🎓",
    layout="centered",
)

# ── QR Code URLs ────────────────────────────────────────────────────────────────
AL_URL  = "https://skills.yourlearning.ibm.com/activity/PLAN-2032F24297C6?ngo-id=0120&utm_campaign=BhCa-JFRaj18126"
ACA_URL = "https://skills.yourlearning.ibm.com/activity/PLAN-48EB3211A34F?ngo-id=0120&utm_campaign=BhCa-RajEC271"

EXCEL_PATH = "AC.xlsx"

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
        /* ── Global ── */
        html, body, [class*="css"] {
            font-family: 'Segoe UI', Arial, sans-serif;
        }

        /* ── Header banner ── */
        .portal-header {
            background: linear-gradient(135deg, #1a56db 0%, #1e3a8a 100%);
            color: white;
            padding: 2rem 1.5rem 1.5rem;
            border-radius: 12px;
            text-align: center;
            margin-bottom: 1.8rem;
        }
        .portal-header h1 { margin: 0; font-size: 1.7rem; font-weight: 700; }
        .portal-header p  { margin: .5rem 0 0; opacity: .88; font-size: 1rem; }

        /* ── Card container ── */
        .card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 1.5rem;
            margin-bottom: 1.2rem;
            box-shadow: 0 2px 8px rgba(0,0,0,.06);
        }

        /* ── Status chips ── */
        .chip {
            display: inline-block;
            padding: .3rem .9rem;
            border-radius: 20px;
            font-size: .85rem;
            font-weight: 600;
            margin: .2rem 0;
        }
        .chip-green  { background:#dcfce7; color:#166534; }
        .chip-blue   { background:#dbeafe; color:#1e3a8a; }
        .chip-orange { background:#ffedd5; color:#9a3412; }
        .chip-red    { background:#fee2e2; color:#991b1b; }

        /* ── Result heading ── */
        .result-name {
            font-size: 1.2rem;
            font-weight: 700;
            color: #1e3a8a;
            margin-bottom: .4rem;
        }

        /* ── QR section ── */
        .qr-label {
            font-size: .95rem;
            font-weight: 600;
            color: #1e3a8a;
            margin-bottom: .3rem;
        }
        .qr-sub {
            font-size: .82rem;
            color: #64748b;
            margin-bottom: .8rem;
        }

        /* ── Divider ── */
        .divider {
            border-top: 1px solid #e2e8f0;
            margin: 1rem 0;
        }

        /* ── Footer ── */
        .footer {
            text-align: center;
            color: #94a3b8;
            font-size: .78rem;
            margin-top: 2.5rem;
            padding-top: 1rem;
            border-top: 1px solid #e2e8f0;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Helper: generate QR code as PNG bytes ──────────────────────────────────────
def make_qr(url: str) -> bytes:
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1a56db", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

# ── Helper: load & cache the Excel workbook ────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_data():
    al_df  = pd.read_excel(EXCEL_PATH, sheet_name="AL",  dtype=str)
    aca_df = pd.read_excel(EXCEL_PATH, sheet_name="ACA", dtype=str)

    # Normalise column names (strip whitespace, lowercase)
    al_df.columns  = [c.strip() for c in al_df.columns]
    aca_df.columns = [c.strip() for c in aca_df.columns]

    # Normalise email column values
    for df in (al_df, aca_df):
        df["Learner - Email"] = df["Learner - Email"].fillna("").str.strip().str.lower()
        df["Transcript status"] = df["Transcript status"].fillna("").str.strip()

    return al_df, aca_df

# ── Helper: validate basic email format ────────────────────────────────────────
def is_valid_email(email: str) -> bool:
    pattern = r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

# ── Helper: look up student ────────────────────────────────────────────────────
def lookup_student(email: str, al_df: pd.DataFrame, aca_df: pd.DataFrame):
    """
    Returns (sheet_name, row_series) or (None, None) if not found.
    sheet_name: 'AL' | 'ACA' | None
    """
    normalised = email.strip().lower()
    # Search AL first
    al_match = al_df[al_df["Learner - Email"] == normalised]
    if not al_match.empty:
        return "AL", al_match.iloc[0]
    # Search ACA
    aca_match = aca_df[aca_df["Learner - Email"] == normalised]
    if not aca_match.empty:
        return "ACA", aca_match.iloc[0]
    return None, None

# ══════════════════════════════════════════════════════════════════════════════
#  UI
# ══════════════════════════════════════════════════════════════════════════════

# Header
st.markdown(
    """
    <div class="portal-header">
        <h1>🎓 Student Learning Plan Verification Portal</h1>
        <p>Enter your registered email address to check your learning plan status.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Input card
with st.container():
    email_input = st.text_input(
        "📧 Your Registered Email ID",
        placeholder="e.g. student@example.com",
        help="Enter the email address you used during registration.",
    )
    verify_btn = st.button("🔍 Verify", use_container_width=True, type="primary")

st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

# ── Verification logic ─────────────────────────────────────────────────────────
if verify_btn:
    email_cleaned = email_input.strip()

    # Guard: empty input
    if not email_cleaned:
        st.warning("⚠️ Please enter your email address before clicking Verify.")

    # Guard: invalid format
    elif not is_valid_email(email_cleaned):
        st.error("❌ The email address you entered does not appear to be valid. Please check and try again.")

    else:
        with st.spinner("Searching records…"):
            try:
                al_df, aca_df = load_data()
                sheet, row = lookup_student(email_cleaned, al_df, aca_df)
            except FileNotFoundError:
                st.error(
                    f"❌ The data file **{EXCEL_PATH}** was not found. "
                    "Please make sure it is placed in the same folder as app.py."
                )
                st.stop()

        # ── CASE 1 & 2: Student found ─────────────────────────────────────────
        if sheet is not None:
            transcript_status = str(row.get("Transcript status", "")).strip()
            learner_name      = str(row.get("Learner - Name", "")).strip()
            is_completed      = transcript_status.lower() == "completed"

            # ── Status card ──────────────────────────────────────────────────
            name_display = f" — {learner_name}" if learner_name else ""
            st.markdown(
                f"""
                <div class="card">
                    <div class="result-name">👤 {email_cleaned}{name_display}</div>
                    <div>
                        <span class="chip chip-green">✅ Registration Status: Registered</span>
                    </div>
                    <div style="margin-top:.5rem">
                        {'<span class="chip chip-green">🏆 Learning Plan Status: Completed</span>'
                          if is_completed else
                          '<span class="chip chip-orange">⏳ Learning Plan Status: In Progress</span>'}
                    </div>
                    <div style="margin-top:.5rem">
                        <span class="chip chip-blue">📚 Stream: {"AL – Non-Technical" if sheet == "AL" else "ACA – Technical (B.Tech)"}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # ── CASE 1: Completed ─────────────────────────────────────────────
            if is_completed:
                st.success(
                    "🎉 **Congratulations!** You have successfully completed your learning plan."
                )

            # ── CASE 2: In Progress ───────────────────────────────────────────
            else:
                st.info(
                    "📖 Your learning plan is still **in progress**. "
                    "Scan the QR codes below to continue your learning journey."
                )

                col_al, col_gap, col_aca = st.columns([4, 2, 4])

                with col_al:
                    st.markdown(
                        '<div class="qr-label">📱 AL – Non-Technical Learning Plan</div>'
                        '<div class="qr-sub">For BBA, BCA, Polytechnic, and ITI students.</div>',
                        unsafe_allow_html=True,
                    )
                    st.image(make_qr(AL_URL), use_container_width=True)
                    st.markdown(
                        f'<div style="text-align:center;font-size:.8rem;color:#64748b;margin-top:.4rem">'
                        f'<a href="{AL_URL}" target="_blank">Open link directly ↗</a></div>',
                        unsafe_allow_html=True,
                    )

                # col_gap is intentionally empty — creates the visual gap

                with col_aca:
                    st.markdown(
                        '<div class="qr-label">📱 ACA – Technical Learning Plan</div>'
                        '<div class="qr-sub">For B.Tech students.</div>',
                        unsafe_allow_html=True,
                    )
                    st.image(make_qr(ACA_URL), use_container_width=True)
                    st.markdown(
                        f'<div style="text-align:center;font-size:.8rem;color:#64748b;margin-top:.4rem">'
                        f'<a href="{ACA_URL}" target="_blank">Open link directly ↗</a></div>',
                        unsafe_allow_html=True,
                    )

        # ── CASE 3: Not registered ────────────────────────────────────────────
        else:
            st.error(
                "❌ **Your email ID is not registered in our records.**\n\n"
                "Please double-check the email you entered. "
                "If you believe this is an error, contact your program coordinator."
            )

            st.markdown(
                """
                <div class="card" style="background:#f0f9ff;border-color:#bae6fd">
                    <div style="font-weight:700;color:#0369a1;margin-bottom:.5rem">
                        📋 Please select the appropriate learning plan based on your academic background.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            col_al, col_aca = st.columns(2)

            with col_al:
                st.markdown(
                    '<div class="qr-label">📱 AL – Non-Technical Learning Plan</div>'
                    '<div class="qr-sub">For BBA, BCA, Polytechnic, and ITI students.</div>',
                    unsafe_allow_html=True,
                )
                st.image(make_qr(AL_URL), use_container_width=True)
                st.markdown(
                    f'<div style="text-align:center;font-size:.8rem;color:#64748b;margin-top:.4rem">'
                    f'<a href="{AL_URL}" target="_blank">Open link directly ↗</a></div>',
                    unsafe_allow_html=True,
                )

            with col_aca:
                st.markdown(
                    '<div class="qr-label">📱 ACA – Technical Learning Plan</div>'
                    '<div class="qr-sub">For B.Tech students.</div>',
                    unsafe_allow_html=True,
                )
                st.image(make_qr(ACA_URL), use_container_width=True)
                st.markdown(
                    f'<div style="text-align:center;font-size:.8rem;color:#64748b;margin-top:.4rem">'
                    f'<a href="{ACA_URL}" target="_blank">Open link directly ↗</a></div>',
                    unsafe_allow_html=True,
                )

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown(
    '<div class="footer">Student Learning Plan Verification Portal &nbsp;|&nbsp; '
    'Powered by IBM SkillsBuild</div>',
    unsafe_allow_html=True,
)

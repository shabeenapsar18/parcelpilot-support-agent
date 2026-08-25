import re
from datetime import datetime
import streamlit as st

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ParcelPilot AI Support",
    page_icon="📦",
    layout="wide"
)


# =========================================================
# DEMO PARCEL DATA
# =========================================================

PARCELS = {
    "PP1001": {
        "customer": "Aisha Khan",
        "status": "Out for delivery",
        "eta": "Today, 6:00–8:00 PM",
        "last_scan": "Hyderabad Delivery Hub — 3:15 PM",
        "destination": "Hyderabad",
        "issue": None
    },

    "PP1002": {
        "customer": "Rahul Verma",
        "status": "Delayed",
        "eta": "Tomorrow",
        "last_scan": "Vijayawada Sorting Center — yesterday, 11:40 PM",
        "destination": "Hyderabad",
        "issue": "Weather-related transportation delay"
    },

    "PP1003": {
        "customer": "Meera Rao",
        "status": "Delivered",
        "eta": "Delivered",
        "last_scan": "Secunderabad — Aug 23, 2:05 PM",
        "destination": "Secunderabad",
        "issue": None
    },

    "PP1004": {
        "customer": "Arjun Singh",
        "status": "Exception",
        "eta": "Pending review",
        "last_scan": "Bengaluru Hub — Aug 23, 8:20 AM",
        "destination": "Hyderabad",
        "issue": "Address verification required"
    }
}


# =========================================================
# FAQ
# =========================================================

FAQ = {
    "delivery": (
        "Standard deliveries usually arrive during the ETA shown "
        "for the parcel. Exact timing can vary because of traffic, "
        "weather, and local delivery conditions."
    ),

    "delay": (
        "A delayed parcel can still be in transit. Provide the "
        "tracking ID and I can check its latest scan."
    ),

    "refund": (
        "Refund requests may require account and payment verification, "
        "so I will escalate this to a support specialist."
    ),

    "change address": (
        "Address changes require verification. I will escalate the "
        "request rather than changing the address directly."
    ),

    "lost": (
        "A parcel with no movement for an extended period should be "
        "investigated by operations. Provide the tracking ID and I "
        "can check its latest scan."
    )
}


# =========================================================
# EXTRACT TRACKING ID
# =========================================================

def extract_tracking(text):

    match = re.search(
        r"\bPP\d{4}\b",
        text.upper()
    )

    if match:
        return match.group(0)

    return None


# =========================================================
# DETECT USER INTENT
# =========================================================

def detect_intent(text):

    t = text.lower().strip()

    # -----------------------------------------------------
    # INTERNAL INVESTIGATION
    # -----------------------------------------------------

    if any(word in t for word in [
        "investigate",
        "investigation",
        "operational summary",
        "internal details",
        "internal investigation",
        "investigate parcel"
    ]):
        return "investigation"

    # -----------------------------------------------------
    # REFUND
    # -----------------------------------------------------

    if any(word in t for word in [
        "refund",
        "money back",
        "chargeback"
    ]):
        return "refund"

    # -----------------------------------------------------
    # ADDRESS CHANGE
    # -----------------------------------------------------

    if any(word in t for word in [
        "change address",
        "change the address",
        "wrong address",
        "update address",
        "modify address"
    ]):
        return "change address"

    # -----------------------------------------------------
    # HUMAN SUPPORT
    # -----------------------------------------------------

    if any(word in t for word in [
        "speak to a human",
        "talk to a human",
        "speak to someone",
        "talk to someone",
        "human",
        "agent",
        "representative",
        "customer support"
    ]):
        return "human"

    # -----------------------------------------------------
    # LOST / MISSING
    # -----------------------------------------------------

    if any(word in t for word in [
        "lost",
        "missing",
        "no update",
        "not moved",
        "not moving",
        "where is my parcel"
    ]):
        return "lost"

    # -----------------------------------------------------
    # DELAY
    # -----------------------------------------------------

    if any(word in t for word in [
        "delay",
        "late",
        "delayed"
    ]):
        return "delay"

    # -----------------------------------------------------
    # DELIVERY / TRACKING
    # -----------------------------------------------------

    if any(word in t for word in [
        "delivery",
        "deliver",
        "when will",
        "eta",
        "where is",
        "track",
        "tracking",
        "status"
    ]):
        return "delivery"

    # -----------------------------------------------------
    # EXCEPTION
    # -----------------------------------------------------

    if any(word in t for word in [
        "exception",
        "why is",
        "what is wrong",
        "issue with"
    ]):
        return "exception"

    return "general"


# =========================================================
# CUSTOMER SUPPORT RESPONSE
# =========================================================

def customer_answer(text):

    tracking_id = extract_tracking(text)
    intent = detect_intent(text)

    # =====================================================
    # INTERNAL INVESTIGATION
    # =====================================================

    if intent == "investigation":

        return (
            "This request requires an authorised internal "
            "operations review. Please switch to **Internal "
            "Operations** mode to investigate the parcel.",
            False,
            tracking_id,
            intent
        )

    # =====================================================
    # SENSITIVE REQUESTS
    # =====================================================

    if intent in {
        "refund",
        "change address",
        "human"
    }:

        return (
            "This request needs human review because it may involve "
            "account, payment, or security-sensitive actions.",
            True,
            tracking_id,
            intent
        )

    # =====================================================
    # TRACKING ID
    # =====================================================

    if tracking_id:

        parcel = PARCELS.get(tracking_id)

        # -------------------------------------------------
        # INVALID TRACKING ID
        # -------------------------------------------------

        if not parcel:

            return (
                f"I couldn't find parcel **{tracking_id}**. "
                "Please verify the tracking ID.",
                False,
                tracking_id,
                intent
            )

        # -------------------------------------------------
        # PARCEL RESPONSE
        # -------------------------------------------------

        issue_text = ""

        if parcel["issue"]:

            issue_text = (
                f" Issue: **{parcel['issue']}**."
            )

        response = (
            f"Parcel **{tracking_id}** is **{parcel['status']}**. "
            f"Latest scan: **{parcel['last_scan']}**. "
            f"ETA/status: **{parcel['eta']}**."
            f"{issue_text}"
        )

        # =================================================
        # IMPORTANT:
        # ANY CUSTOMER QUESTION ABOUT AN EXCEPTION PARCEL
        # CREATES A HUMAN-REVIEW REQUEST.
        # =================================================

        if parcel["status"] == "Exception":

            return (
                response,
                True,
                tracking_id,
                "delivery exception"
            )

        # -------------------------------------------------
        # NORMAL PARCEL
        # -------------------------------------------------

        return (
            response,
            False,
            tracking_id,
            intent
        )

    # =====================================================
    # FAQ
    # =====================================================

    if intent in FAQ:

        return (
            FAQ[intent],
            False,
            tracking_id,
            intent
        )

    # =====================================================
    # DEFAULT
    # =====================================================

    return (
        "I can help with parcel tracking, delivery ETA, delays, "
        "missing parcels, refunds, address changes, and human "
        "support. Try **Where is PP1002?**",
        False,
        tracking_id,
        intent
    )


# =========================================================
# INTERNAL OPERATIONS
# =========================================================

def internal_answer(text):

    tracking_id = extract_tracking(text)

    # -----------------------------------------------------
    # INVESTIGATION WITH TRACKING ID
    # -----------------------------------------------------

    if tracking_id:

        parcel = PARCELS.get(tracking_id)

        if not parcel:

            return (
                f"No operational record found for **{tracking_id}**."
            )

        return (
            f"### 🔎 {tracking_id} Operational Summary\n\n"
            f"- **Customer:** {parcel['customer']}\n"
            f"- **Status:** {parcel['status']}\n"
            f"- **Destination:** {parcel['destination']}\n"
            f"- **Latest scan:** {parcel['last_scan']}\n"
            f"- **ETA:** {parcel['eta']}\n"
            f"- **Issue:** {parcel['issue'] or 'None'}\n\n"
            f"**Internal review:** This parcel can be investigated "
            f"by authorised operations staff."
        )

    # -----------------------------------------------------
    # EXCEPTION LIST
    # -----------------------------------------------------

    if "exception" in text.lower():

        exception_list = []

        for parcel_id, parcel in PARCELS.items():

            if parcel["status"] == "Exception":

                exception_list.append(
                    f"- **{parcel_id}** — "
                    f"{parcel['customer']}: "
                    f"{parcel['issue']}"
                )

        if exception_list:

            return (
                "### ⚠️ Current Operational Exceptions\n\n"
                + "\n".join(exception_list)
            )

        return "No operational exceptions found."

    # -----------------------------------------------------
    # GENERAL INTERNAL RESPONSE
    # -----------------------------------------------------

    return (
        "Internal Operations can investigate parcels by tracking ID.\n\n"
        "Example:\n\n"
        "**Investigate PP1004**"
    )


# =========================================================
# ESCALATION HELPERS
# =========================================================

def normalize_tracking_id(tracking_id):

    if tracking_id:
        return tracking_id

    return "N/A"


def open_escalation_exists(tracking_id, reason):

    target_tracking_id = normalize_tracking_id(
        tracking_id
    )

    for item in st.session_state.escalations:

        if (
            item["tracking_id"] == target_tracking_id
            and item["reason"] == reason
            and item["status"] == "Open"
        ):
            return True

    return False


def pending_escalation_exists(tracking_id, reason):

    target_tracking_id = normalize_tracking_id(
        tracking_id
    )

    for item in st.session_state.pending_escalations:

        if (
            item["tracking_id"] == target_tracking_id
            and item["reason"] == reason
        ):
            return True

    return False


# =========================================================
# SESSION STATE
# =========================================================

if "messages" not in st.session_state:

    st.session_state.messages = []


if "escalations" not in st.session_state:

    st.session_state.escalations = []


if "pending_escalations" not in st.session_state:

    st.session_state.pending_escalations = []


# =========================================================
# RESET DEMO
# =========================================================

if st.sidebar.button(
    "🧹 Reset Demo Session",
    use_container_width=True
):

    st.session_state.messages = []

    st.session_state.escalations = []

    st.session_state.pending_escalations = []

    st.rerun()


# =========================================================
# HEADER
# =========================================================

st.title("📦 ParcelPilot AI Support")

st.caption(
    "Working prototype — customer support + authorised operations assistant"
)


# =========================================================
# SIDEBAR
# =========================================================

mode = st.sidebar.radio(
    "Assistant mode",
    [
        "Customer Support",
        "Internal Operations"
    ]
)


st.sidebar.markdown(
    "### Demo tracking IDs"
)


st.sidebar.code(
    "PP1001\n"
    "PP1002\n"
    "PP1003\n"
    "PP1004"
)


if mode == "Internal Operations":

    st.sidebar.warning(
        "Production: protect this mode with SSO/RBAC."
    )


# =========================================================
# DISPLAY CHAT HISTORY
# =========================================================

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )


# =========================================================
# CHAT INPUT
# =========================================================

prompt = st.chat_input(
    "Ask about a parcel, delivery, delay, or support request..."
)


# =========================================================
# PROCESS USER MESSAGE
# =========================================================

if prompt:

    # -----------------------------------------------------
    # SAVE USER MESSAGE
    # -----------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt
        }
    )

    with st.chat_message("user"):

        st.markdown(prompt)

    # =====================================================
    # CUSTOMER SUPPORT
    # =====================================================

    if mode == "Customer Support":

        (
            answer,
            needs_escalation,
            tracking_id,
            intent
        ) = customer_answer(prompt)

    # =====================================================
    # INTERNAL OPERATIONS
    # =====================================================

    else:

        answer = internal_answer(prompt)

        needs_escalation = False

        tracking_id = extract_tracking(prompt)

        intent = detect_intent(prompt)

    # =====================================================
    # ESCALATION HANDLING
    # =====================================================

    if needs_escalation:

        target_tracking_id = normalize_tracking_id(
            tracking_id
        )

        # -------------------------------------------------
        # CHECK EXISTING OPEN ESCALATION
        # -------------------------------------------------

        if open_escalation_exists(
            tracking_id,
            intent
        ):

            answer = (
                answer
                + "\n\n"
                + "⚠️ An open escalation already exists for "
                + f"**{target_tracking_id}** "
                + f"with reason **{intent}**. "
                + "No duplicate escalation was created."
            )

        # -------------------------------------------------
        # CHECK EXISTING PENDING REQUEST
        # -------------------------------------------------

        elif pending_escalation_exists(
            tracking_id,
            intent
        ):

            answer = (
                answer
                + "\n\n"
                + "ℹ️ This request is already waiting for "
                + "human review. No duplicate request was created."
            )

        # -------------------------------------------------
        # CREATE PENDING REQUEST
        # -------------------------------------------------

        else:

            pending_number = (
                len(
                    st.session_state.pending_escalations
                ) + 1
            )

            pending_id = (
                f"PENDING-{pending_number:04d}"
            )

            pending_escalation = {

                "pending_id": pending_id,

                "tracking_id": target_tracking_id,

                "reason": intent,

                "message": prompt,

                "created_at": (
                    datetime.now().strftime(
                        "%Y-%m-%d %H:%M"
                    )
                )
            }

            st.session_state.pending_escalations.append(
                pending_escalation
            )

    # =====================================================
    # DISPLAY ASSISTANT RESPONSE
    # =====================================================

    with st.chat_message("assistant"):

        st.markdown(answer)

    # =====================================================
    # SAVE ASSISTANT RESPONSE
    # =====================================================

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    )


# =========================================================
# PENDING ESCALATIONS
# =========================================================

if st.session_state.pending_escalations:

    st.divider()

    st.subheader(
        "⚠️ Requests waiting for human review"
    )

    for pending in st.session_state.pending_escalations:

        with st.container(border=True):

            st.write(
                f"**Tracking ID:** "
                f"{pending['tracking_id']}"
            )

            st.write(
                f"**Reason:** "
                f"{pending['reason']}"
            )

            st.write(
                f"**Customer request:** "
                f"{pending['message']}"
            )

            st.write(
                f"**Created:** "
                f"{pending['created_at']}"
            )

            button_key = (
                f"create_"
                f"{pending['pending_id']}"
            )

            if st.button(
                "🚨 Create escalation",
                key=button_key,
                type="primary"
            ):

                # -----------------------------------------
                # FINAL DUPLICATE CHECK
                # -----------------------------------------

                duplicate = open_escalation_exists(
                    pending["tracking_id"],
                    pending["reason"]
                )

                if duplicate:

                    st.warning(
                        "⚠️ This escalation already exists. "
                        "A duplicate was not created."
                    )

                    # Remove duplicate pending request

                    st.session_state.pending_escalations = [
                        item
                        for item in st.session_state.pending_escalations
                        if item["pending_id"]
                        != pending["pending_id"]
                    ]

                    st.rerun()

                else:

                    # -------------------------------------
                    # CREATE ESCALATION
                    # -------------------------------------

                    escalation_number = (
                        len(
                            st.session_state.escalations
                        ) + 1
                    )

                    escalation = {

                        "id": (
                            f"ESC-{escalation_number:04d}"
                        ),

                        "tracking_id": (
                            pending["tracking_id"]
                        ),

                        "reason": (
                            pending["reason"]
                        ),

                        "message": (
                            pending["message"]
                        ),

                        "created_at": (
                            pending["created_at"]
                        ),

                        "status": "Open"
                    }

                    st.session_state.escalations.append(
                        escalation
                    )

                    # -------------------------------------
                    # REMOVE PENDING REQUEST
                    # -------------------------------------

                    st.session_state.pending_escalations = [
                        item
                        for item in st.session_state.pending_escalations
                        if item["pending_id"]
                        != pending["pending_id"]
                    ]

                    st.success(
                        f"✅ Escalation "
                        f"{escalation['id']} "
                        f"created successfully."
                    )

                    st.rerun()


# =========================================================
# OPEN ESCALATIONS
# =========================================================

st.divider()

st.subheader(
    "🚨 Open escalations"
)


if st.session_state.escalations:

    for escalation in st.session_state.escalations:

        with st.container(border=True):

            col1, col2 = st.columns(
                [4, 1]
            )

            with col1:

                st.markdown(
                    f"### {escalation['id']}"
                )

                st.write(
                    f"**Tracking ID:** "
                    f"{escalation['tracking_id']}"
                )

                st.write(
                    f"**Reason:** "
                    f"{escalation['reason']}"
                )

                st.write(
                    f"**Customer message:** "
                    f"{escalation['message']}"
                )

                st.write(
                    f"**Created:** "
                    f"{escalation['created_at']}"
                )

            with col2:

                st.metric(
                    "Status",
                    escalation["status"]
                )


else:

    st.info(
        "No escalations in this demo session."
    )


# =========================================================
# PRODUCTION DESIGN
# =========================================================

with st.expander(
    "🏗️ Production design"
):

    st.markdown(
        """
### Architecture

**Chat UI → API → Authentication/RBAC → LLM Orchestration →
RAG Knowledge Base + Secure Shipment Tools → Human Handoff →
Audit/Monitoring**

### Security behavior

- Never invent shipment status.
- Verify identity before exposing customer data.
- Do not directly change addresses from unverified chat.
- Do not directly issue refunds from unverified chat.
- Escalate payment-related requests.
- Escalate identity/security-sensitive requests.
- Escalate operational exceptions.
- Protect Internal Operations mode with SSO/RBAC.
- Prevent duplicate open escalations.
        """
    )


# =========================================================
# FOOTER
# =========================================================

st.caption(
    "Demo data only. Replace mock records with authorised "
    "ParcelPilot APIs before production."
)

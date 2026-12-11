import re
from urllib.parse import urlparse

import streamlit as st
import streamlit.components.v1 as components
from supabase import create_client


st.set_page_config(page_title="Shortener Link", page_icon="🔗", layout="wide")

SLUG_PATTERN = re.compile(r"^[A-Za-z0-9_-]{3,40}$")


@st.cache_resource
def get_database():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_SERVICE_ROLE_KEY"]
    )


def valid_url(url):
    try:
        parsed = urlparse(url.strip())
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False


def get_base_url():
    return st.secrets["SHORTENER_BASE_URL"].rstrip("/")


def get_link(slug):
    result = (
        db.table("linkdrop_links")
        .select("*")
        .eq("slug", slug)
        .eq("is_active", True)
        .limit(1)
        .execute()
    )
    return result.data[0] if result.data else None


def redirect_to(url):
    st.markdown("### Redirecting...")
    st.link_button("Continue to destination", url, type="primary")

    components.html(
        f"""
        <script>
            window.top.location.replace({url!r});
        </script>
        """,
        height=0
    )
    st.stop()


# Database connection
try:
    db = get_database()
    BASE_URL = get_base_url()
except Exception as error:
    st.error(f"Database configuration error: {error}")
    st.stop()


# Public redirect handler
if "go" in st.query_params:
    slug = str(st.query_params["go"]).strip()
    link = get_link(slug)

    if not link:
        st.error("Short link not found or disabled.")
        st.stop()

    try:
        db.table("linkdrop_links").update(
            {"clicks": int(link.get("clicks", 0)) + 1}
        ).eq("id", link["id"]).execute()
    except Exception:
        pass

    redirect_to(link["target_url"])


# Dashboard
st.title("Shortener Link")
st.caption("Create and manage your own short URLs")
st.caption(
    "Your link will look like this: "
    "https://shortener-link-url.streamlit.app/?go=your-alias"
)

with st.sidebar:
    st.title("About Linkdrop")
    st.markdown(
        """
        Linkdrop is a simple URL shortener that turns long URLs
        into short, customizable links.

        Create custom aliases, track link clicks, and manage
        your links from a single dashboard.    
        
        Built with Streamlit and Supabase.
        """
    )


create_tab, manage_tab = st.tabs(["Create Link", "Manage Links"])


# Create link
with create_tab:
    st.subheader("Create a new short link")

    with st.form("create_form"):
        destination = st.text_input(
            "Destination URL",
            placeholder="https://example.com/very-long-url"
        )

        custom_slug = st.text_input(
            "Custom alias",
            placeholder="my-custom-link"
        )

        submitted = st.form_submit_button(
            "Create Short Link",
            type="primary",
            use_container_width=True
        )

    if submitted:
        destination = destination.strip()
        custom_slug = custom_slug.strip()

        if not valid_url(destination):
            st.error("Please enter a valid HTTP or HTTPS URL.")

        elif custom_slug and not SLUG_PATTERN.fullmatch(custom_slug):
            st.error(
                "Alias must contain 3–40 characters: "
                "letters, numbers, hyphens, or underscores."
            )

        else:
            payload = {
                "target_url": destination,
                "is_active": True
            }

            if custom_slug:
                payload["slug"] = custom_slug

            try:
                result = db.table("linkdrop_links").insert(payload).execute()
                created = result.data[0]

                short_url = f"{BASE_URL}/?go={created['slug']}"

                st.success("Short link created successfully!")
                st.text_input("Your Short URL", value=short_url)

            except Exception as error:
                error_message = str(error).lower()

                if any(word in error_message for word in (
                    "duplicate", "unique", "23505"
                )):
                    st.error("This alias is already taken.")
                else:
                    st.error(f"Could not create link: {error}")


# Manage links
with manage_tab:
    st.subheader("Manage your links")

    search = st.text_input(
        "Search links",
        placeholder="Search alias or destination URL"
    )

    status = st.selectbox(
        "Filter status",
        ["All", "Active", "Disabled"]
    )

    try:
        response = (
            db.table("linkdrop_links")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        links = response.data or []

        if status == "Active":
            links = [x for x in links if x["is_active"]]

        elif status == "Disabled":
            links = [x for x in links if not x["is_active"]]

        if search:
            term = search.lower()
            links = [
                x for x in links
                if term in x["slug"].lower()
                or term in x["target_url"].lower()
            ]

        if not links:
            st.info("No links found.")

        for link in links:
            short_url = f"{BASE_URL}/?go={link['slug']}"

            with st.container(border=True):
                col1, col2 = st.columns([4, 1])

                with col1:
                    st.markdown(f"**{link['slug']}**")
                    st.code(short_url)
                    st.caption(link["target_url"])
                    st.caption(
                        f"{link['clicks']} clicks · "
                        f"{'Active' if link['is_active'] else 'Disabled'}"
                    )

                with col2:
                    if link["is_active"]:
                        if st.button("Disable", key=f"disable_{link['id']}"):
                            db.table("linkdrop_links").update(
                                {"is_active": False}
                            ).eq("id", link["id"]).execute()
                            st.rerun()
                    else:
                        if st.button("Enable", key=f"enable_{link['id']}"):
                            db.table("linkdrop_links").update(
                                {"is_active": True}
                            ).eq("id", link["id"]).execute()
                            st.rerun()

                    if st.button("Delete", key=f"delete_{link['id']}"):
                        db.table("linkdrop_links").delete().eq(
                            "id", link["id"]
                        ).execute()
                        st.rerun()

    except Exception as error:
        st.error(f"Could not retrieve links: {error}")


st.divider()
st.caption("Linkdrop · Built with Streamlit and Supabase")


import gradio as gr
import os
from supabase import create_client

# Tavinado — One marketplace. Endless possibilities.

CATEGORIES = [
    "All Categories",
    "Food & Agriculture",
    "Everyday Goods",
    "Construction & Equipment",
    "Logistics & Transport",
    "Skilled Services",
    "Property & Rentals",
    "Jobs & Business Opportunities",
]
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_PUBLISHABLE_KEY")

supabase = None

if SUPABASE_URL and SUPABASE_KEY:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


def load_listings():
    if supabase is None:
        return LISTINGS

    try:
        response = (
            supabase.table("products")
            .select("*")
            .eq("is_available", True)
            .execute()
        )

        products = response.data or []

        return [
            {
    "name": item.get("name", ""),
    "category": item.get("category", ""),
    "price": item.get("price"),
    "currency": item.get("currency", "NGN"),
    "location": ", ".join(
                    part for part in [
                        item.get("city", ""),
                        item.get("country", ""),
                    ] if part
                ),
                "description": item.get("description", ""),
            }
            for item in products
        ]
    except Exception as error:
        print(f"Supabase listing error: {error}")
        return LISTINGS
LISTINGS = [
    {
        "name": "Building Materials",
        "category": "Construction & Equipment",
        "location": "Osogbo, Osun State",
        "description": "Explore building materials and construction supplies.",
    },
    {
        "name": "Agricultural Produce",
        "category": "Food & Agriculture",
        "location": "Ado-Ekiti, Ekiti State",
        "description": "Discover farm produce and agricultural products.",
    },
    {
        "name": "Equipment Hire",
        "category": "Construction & Equipment",
        "location": "Osogbo, Osun State",
        "description": "Find equipment for your next project.",
    },
    {
        "name": "Transport Services",
        "category": "Logistics & Transport",
        "location": "Osogbo, Osun State",
        "description": "Explore local transport and delivery services.",
    },
]


def show_listings(category, location, search):
    results = []    
    current_listings = load_listings()    

    for item in current_listings:
        if category != "All Categories" and item["category"] != category:
            continue

        if location != "All Locations" and location not in item["location"]:
            continue

        text = " ".join(item.values()).lower()
        if search.strip() and search.strip().lower() not in text:
            continue
        price = item.get("price")
        currency = item.get("currency", "NGN")

        if price is not None:
            price_text = f"**Price:** {currency} {price:,.2f}  \n"
        else:
            price_text = "**Price:** Contact seller  \n"

        results.append(
            f"### {item['name']}\n"
            f"**Category:** {item['category']}  \n"
            f"**Location:** {item['location']}  \n"
            f"{price_text}"
            f"{item['description']}"
        )

    if not results:
        return "No listings found. Try another search or filter."

    return "\n\n---\n\n".join(results)

    with gr.Blocks() as demo:
    gr.HTML("""
    <div style="
        background: linear-gradient(135deg, #123D2B, #216044);
        padding: 28px 16px;
        border-radius: 20px;
        text-align: center;
        color: #F8F5E9;
        margin-bottom: 20px;
        box-shadow: 0 8px 24px rgba(18, 61, 43, 0.18);
    ">
        <div style="
            font-size: 11px;
            letter-spacing: 4px;
            color: #E4C779;
            margin-bottom: 12px;
        ">✦ YOUR WORLD OF OPPORTUNITIES ✦</div>

        <div style="
            font-family: Georgia, serif;
            font-size: clamp(32px, 8vw, 52px);
            font-weight: 900;
            letter-spacing: 2px;
            line-height: 1.2;
        ">
            <span style="color: #E4C779;">T</span>AVINADO
        </div>

        <div style="
            width: 90px;
            height: 3px;
            background: #E4C779;
            margin: 14px auto;
            border-radius: 10px;
        "></div>

        <div style="font-size: 13px; letter-spacing: 1px;">
            ONE MARKETPLACE. ENDLESS POSSIBILITIES.
        </div>

        <div style="font-size: 13px; color: #D2E4D7; margin-top: 9px;">
            Discover products, services, equipment and opportunities.
        </div>
    </div>
    """)
       
        with gr.Row():
        category = gr.Dropdown(
            choices=CATEGORIES,
            value="All Categories",
            label="Choose a category",
        )
        location = gr.Dropdown(
            choices=[
                "All Locations",
                "Osogbo",
                "Ado-Ekiti",
            ],
            value="All Locations",
            label="Choose a location",
        )

    search = gr.Textbox(
        label="Search marketplace",
        placeholder="Try building materials, agriculture, transport...",
    )

    search_button = gr.Button("Find Listings", variant="primary")
    listings = gr.Markdown()

    search_button.click(
        show_listings,
        inputs=[category, location, search],
        outputs=listings,
    )
    category.change(
        show_listings,
        inputs=[category, location, search],
        outputs=listings,
    )
    location.change(
        show_listings,
        inputs=[category, location, search],
        outputs=listings,
    )

    gr.Markdown(
        """
        ---
        **Tavinado** · Connecting buyers, sellers, and businesses.
        *Initial demonstration listings only.*
        """
    )


if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860)),
        theme=gr.themes.Soft(),
    )

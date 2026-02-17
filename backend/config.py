"""Application configuration."""

QUALITATIVE_CRITERIA = [
    {
        "id": "retail_love",
        "name": "Retail love",
        "note": "Popular stock with retail investors",
        "example": "Palantir",
    },
    {
        "id": "customer_love",
        "name": "Customer love & loyalty",
        "note": "Do customers express love for the product?",
        "example": "Celsius",
    },
    {
        "id": "real_world_experience",
        "name": "Real world experience",
        "note": "Have you experienced the product/company in the real world?",
        "example": "Sofi",
    },
    {
        "id": "moat_scarcity",
        "name": "Moat / scarcity",
        "note": "The value prop is scarce and difficult to replicate",
        "example": "Apple",
    },
    {
        "id": "leadership",
        "name": "Leadership",
        "note": "Brilliant, passionate, crazy leadership",
        "example": "Tesla",
    },
    {
        "id": "optionality",
        "name": "Optionality / spawner potential",
        "note": "Ability to add new products/services to multiply market size",
        "example": "Amazon",
    },
    {
        "id": "lack_of_consensus",
        "name": "Lack of consensus",
        "note": "Lots of people who don't understand the company",
        "example": "Palantir",
    },
    {
        "id": "false_narrative",
        "name": "False narrative",
        "note": "A negative narrative that is unproven by data",
        "example": "Google",
    },
    {
        "id": "wave_to_surf",
        "name": "Wave to surf",
        "note": "Secular trend that benefits the company",
        "example": "Robinhood",
    },
    {
        "id": "key_partnerships",
        "name": "Key partnerships",
        "note": "Validation that A players want to team up",
        "example": "Palantir",
    },
]

QUANTITATIVE_CRITERIA = [
    {
        "id": "revenue_growth",
        "name": "Revenue Growth",
        "unit": "%",
        "higher_is_better": True,
        "threshold": 10,
    },
    {
        "id": "fcf_per_share_growth",
        "name": "FCF per share growth",
        "unit": "%",
        "higher_is_better": True,
        "threshold": 10,
    },
    {
        "id": "eps_growth",
        "name": "EPS Growth",
        "unit": "%",
        "higher_is_better": True,
        "threshold": 10,
    },
    {
        "id": "peg_ratio",
        "name": "PEG Ratio",
        "unit": "x",
        "higher_is_better": False,
        "threshold": 1.5,
    },
    {
        "id": "price_to_cashflow",
        "name": "Price / Cash flow",
        "unit": "x",
        "higher_is_better": False,
        "threshold": 20,
    },
    {
        "id": "customer_user_growth",
        "name": "Customer / user growth",
        "unit": "%",
        "higher_is_better": True,
        "threshold": 10,
    },
    {
        "id": "insider_ownership",
        "name": "Insider Ownership %",
        "unit": "%",
        "higher_is_better": True,
        "threshold": 5,
    },
    {
        "id": "institutional_ownership",
        "name": "Institutional ownership %",
        "unit": "%",
        "higher_is_better": False,
        "note": "Low institutional ownership = wall street doesn't get it yet",
        "threshold": 60,
    },
]
